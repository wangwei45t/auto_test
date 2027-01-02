import time
import socket
import re
from common.yaml_reader import read_yaml
from common.exceptions import DeviceConnectError, CommandExecuteError, ConfigApplyError
from connection.base_device import BaseDevice

GLOBAL_CFG = read_yaml("config/global.yaml")


class TcpConsoleDevice(BaseDevice):
    def __init__(self, host: str, port: int):
        self.host = host
        self.port = port
        self.prompt_re = re.compile(rb"<H3C>|\[H3C[^\]]*\]")
        self.sock = None
        self.connect_timeout = GLOBAL_CFG["connect_timeout"]
        self.cmd_timeout = GLOBAL_CFG["cmd_timeout"]
        self.page_wait = GLOBAL_CFG["page_wait"]
        self.socket_read_timeout = 0.3
        self.post_prompt_empty_count = 3  # 连续几次空读，判定输出结束

    def connect(self):
        t0 = time.perf_counter()
        try:
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.sock.settimeout(self.connect_timeout)
            self.sock.connect((self.host, self.port))
            self.sock.settimeout(self.socket_read_timeout)
            self.sock.sendall(b"\r\n")
            self._read_until_prompt_re()
        except Exception as e:
            raise DeviceConnectError(f"连接 {self.host}:{self.port} 失败：{e}")
        t1 = time.perf_counter()
        print(f"[TIME] connect() 总耗时: {t1 - t0:.3f} s")

    def _read_until_prompt_re(self):
        buf = b""
        start = time.time()
        empty_round = 0
        found_prompt = False

        while time.time() - start < self.cmd_timeout:
            try:
                data = self.sock.recv(2048)
            except socket.timeout:
                # 单次 recv 超时，算一轮空
                empty_round += 1
                if found_prompt and empty_round >= self.post_prompt_empty_count:
                    return buf.decode("utf-8", errors="ignore")
                continue
            if not data:
                raise CommandExecuteError("连接断开")

            empty_round = 0
            buf += data
            print("DEBUG RAW:", buf.decode("utf-8", errors="ignore"))

            if b"Press ENTER to get started" in buf:
                self.sock.sendall(b"\r\n")
                buf = b""
                found_prompt = False
                continue

            if b"---- More ----" in buf:
                self.sock.sendall(b" ")
                time.sleep(self.page_wait)
                continue

            if not found_prompt:
                m = self.prompt_re.search(buf)
                if m:
                    found_prompt = True

        raise CommandExecuteError("等待提示符超时")

    def send_cmd(self, cmd: str) -> str:
        if self.sock is None:
            raise CommandExecuteError("未建立连接")
        t0 = time.perf_counter()
        self.sock.sendall((cmd + "\r\n").encode())
        ret = self._read_until_prompt_re()
        t1 = time.perf_counter()
        print(f"[TIME] send_cmd [{cmd}] 耗时: {t1 - t0:.3f} s")
        return ret

    def send_config(self, config_list: list) -> str:
        if self.sock is None:
            raise ConfigApplyError("未建立连接")
        t0_total = time.perf_counter()

        self.sock.sendall(b"\r\n")
        self._read_until_prompt_re()
        self.sock.sendall(b"system-view\r\n")
        self._read_until_prompt_re()

        full_output = ""
        error_re = re.compile(r"%.*", re.M)

        for line in config_list:
            t0_line = time.perf_counter()
            self.sock.sendall((line + "\r\n").encode())
            out = self._read_until_prompt_re()
            full_output += out
            t1_line = time.perf_counter()
            print(f"[TIME] config line [{line}] 耗时: {t1_line - t0_line:.3f} s")

            err_match = error_re.search(out)
            if err_match:
                raise ConfigApplyError(
                    f"配置命令执行失败，命令：[{line}]，设备报错：{err_match.group(0)}，完整回显：{out}"
                )

        self.sock.sendall(b"quit\r\n")
        ret = self._read_until_prompt_re()
        full_output += ret

        t1_total = time.perf_counter()
        print(f"[TIME] send_config 列表 {config_list} 整体耗时: {t1_total - t0_total:.3f} s")
        return full_output

    def close(self):
        if self.sock:
            try:
                self.sock.sendall(b"\r\n")
            except Exception:
                pass
            self.sock.close()
            self.sock = None
