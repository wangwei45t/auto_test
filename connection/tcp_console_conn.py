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

    def connect(self):
        try:
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.sock.settimeout(self.connect_timeout)
            self.sock.connect((self.host, self.port))
            self.sock.sendall(b"\r\n")
            self._read_until_prompt_re()
        except Exception as e:
            raise DeviceConnectError(f"连接 {self.host}:{self.port} 失败：{e}")

    def _read_until_prompt_re(self, slow_read=False):
        buf = b""
        start = time.time()
        prompt_found = False
        while time.time() - start < self.cmd_timeout:
            try:
                data = self.sock.recv(2048)
            except socket.timeout:
                if prompt_found:
                    return buf.decode("utf-8", errors="ignore")
                raise CommandExecuteError("读取回显超时")
            if not data:
                raise CommandExecuteError("连接断开")
            buf += data
            print("DEBUG RAW:", buf.decode("utf-8", errors="ignore"))

            if b"Press ENTER to get started" in buf:
                self.sock.sendall(b"\r\n")
                buf = b""
                continue

            if b"---- More ----" in buf:
                self.sock.sendall(b" ")
                time.sleep(self.page_wait)
                continue

            if self.prompt_re.search(buf):
                prompt_found = True
                if slow_read:
                    time.sleep(0.15)
        raise CommandExecuteError("等待提示符超时")

    def send_cmd(self, cmd: str) -> str:
        if self.sock is None:
            raise CommandExecuteError("未建立连接")
        self.sock.sendall((cmd + "\r\n").encode())
        return self._read_until_prompt_re(slow_read=True)

    def send_config(self, config_list: list) -> str:
        if self.sock is None:
            raise ConfigApplyError("未建立连接")

        # 先敲回车拿到当前提示符
        self.sock.sendall(b"\r\n")
        ret = self._read_until_prompt_re()

        # 如果不是用户视图，quit 退回
        if not re.search(r"<H3C>", ret):
            self.sock.sendall(b"quit\r\n")
            ret = self._read_until_prompt_re()

        # 进入系统视图
        self.sock.sendall(b"system-view\r\n")
        self._read_until_prompt_re()

        full_output = ""
        # H3C 错误标记：% 开头
        error_re = re.compile(r"%.*", re.M)

        for line in config_list:
            self.sock.sendall((line + "\r\n").encode())
            out = self._read_until_prompt_re()
            full_output += out

            err_match = error_re.search(out)
            if err_match:
                raise ConfigApplyError(
                    f"配置命令执行失败，命令：[{line}]，设备报错：{err_match.group(0)}，完整回显：{out}"
                )

        # 全部配置下发完成，退回用户视图
        self.sock.sendall(b"quit\r\n")
        ret = self._read_until_prompt_re()
        full_output += ret
        return full_output

    def close(self):
        if self.sock:
            try:
                self.sock.sendall(b"\r\n")
            except Exception:
                pass
            self.sock.close()
            self.sock = None
