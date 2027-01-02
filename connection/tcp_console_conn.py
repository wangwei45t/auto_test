import time
import socket
import re
import os
from common.yaml_reader import read_yaml
from common.exceptions import DeviceConnectError, CommandExecuteError, ConfigApplyError
from connection.base_device import BaseDevice

GLOBAL_CFG = read_yaml("config/global.yaml")


class TcpConsoleDevice(BaseDevice):
    def __init__(self, host: str, port: int):
        self.host = host
        self.port = port
        self.prompt_re = re.compile(rb"<H3C>|\[H3C[^\]]*\]")
        self.prompt_user_re = re.compile(rb"<H3C>")
        self.prompt_system_re = re.compile(rb"\[H3C[^\]]*\]")
        self.sock = None
        self.connect_timeout = GLOBAL_CFG["connect_timeout"]
        self.cmd_timeout = GLOBAL_CFG["cmd_timeout"]
        self.page_wait = GLOBAL_CFG["page_wait"]
        self.socket_read_timeout = 0.3
        self.post_prompt_empty_count = 3

        # 视图状态跟踪：user / system
        self.view_state = "user"

        # 会话原始日志（文件持久化）
        self.session_log_path = None
        self.session_log_fp = None

        # 单用例原始交互缓存（用于失败导出 raw.log）
        self.raw_output_buffer = []

    def _init_session_log(self):
        """初始化会话原始日志文件"""
        log_dir = "logs/session"
        os.makedirs(log_dir, exist_ok=True)
        ts = time.strftime("%Y%m%d_%H%M%S")
        fname = f"dev_{self.host}_{self.port}_{ts}.log"
        self.session_log_path = os.path.join(log_dir, fname)
        self.session_log_fp = open(self.session_log_path, "a", encoding="utf-8", errors="replace")
        self.session_log_fp.write(f"===== SESSION START {ts} {self.host}:{self.port} =====\n")

    def _write_log(self, content: str):
        if self.session_log_fp and not self.session_log_fp.closed:
            self.session_log_fp.write(content)
            self.session_log_fp.flush()

    def _update_view_state(self, raw: bytes):
        """根据返回内容更新视图状态"""
        if self.prompt_user_re.search(raw):
            self.view_state = "user"
        elif self.prompt_system_re.search(raw):
            self.view_state = "system"

    def get_raw_log(self) -> str:
        """获取当前用例缓存的全部交互"""
        return "\n\n".join(self.raw_output_buffer)

    def clear_raw_log(self):
        """清空用例缓存，每个用例开始前调用"""
        self.raw_output_buffer.clear()

    def connect(self):
        try:
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.sock.settimeout(self.connect_timeout)
            self.sock.connect((self.host, self.port))
            self.sock.settimeout(self.socket_read_timeout)
            self._init_session_log()
            self._write_log("=== CONNECT SUCCESS ===\n")
            # 连接后默认用户视图
            self.view_state = "user"
        except Exception as e:
            raise DeviceConnectError(f"连接失败: {e}") from e

    def _read_until_prompt(self):
        buf = b""
        start = time.time()
        empty_round = 0
        found_prompt = False

        while time.time() - start < self.cmd_timeout:
            try:
                data = self.sock.recv(2048)
            except socket.timeout:
                empty_round += 1
                if found_prompt and empty_round >= self.post_prompt_empty_count:
                    break
                continue
            if not data:
                raise CommandExecuteError("连接断开，无数据返回")

            empty_round = 0
            buf += data
            text = data.decode("utf-8", errors="replace")
            self._write_log(f"[RECV] {text}")

            if b"Press ENTER to get started" in buf:
                self.sock.send(b"\r\n")
                self._write_log("[SEND] <enter>\n")
                buf = b""
                found_prompt = False
                continue

            if b"---- More ----" in buf:
                self.sock.send(b" ")
                self._write_log("[SEND] <space for more>\n")
                time.sleep(self.page_wait)
                continue

            if not found_prompt:
                m = self.prompt_re.search(buf)
                if m:
                    found_prompt = True
                    self._update_view_state(buf)

        return buf.decode("utf-8", errors="replace")

    def send_cmd(self, cmd: str) -> str:
        if not self.sock:
            raise CommandExecuteError("设备未连接")
        send_bytes = (cmd + "\r\n").encode()
        self.sock.send(send_bytes)
        self._write_log(f"[SEND] {cmd}\n")
        out = self._read_until_prompt()
        self.raw_output_buffer.append(f"# CMD: {cmd}\n{out}")
        return out

    def enter_system_view(self):
        """自动进入系统视图，已经在里面就不重复发命令"""
        if self.view_state == "system":
            return
        self.send_cmd("system-view")

    def quit_to_user_view(self):
        """自动退回用户视图，已经在里面就不重复发命令"""
        if self.view_state == "user":
            return
        self.send_cmd("quit")

    def send_config(self, cmd_list: list[str]) -> str:
        """配置命令：要求提前在正确视图，本方法只批量下发，校验报错"""
        full_out = ""
        for cmd in cmd_list:
            if not self.sock:
                raise ConfigApplyError("设备未连接")
            send_bytes = (cmd + "\r\n").encode()
            self.sock.send(send_bytes)
            self._write_log(f"[SEND] {cmd}\n")
            out = self._read_until_prompt()
            full_out += out
            self.raw_output_buffer.append(f"# CONFIG: {cmd}\n{out}")
            # 匹配 H3C 命令识别错误
            if re.search(r"%\s*Unrecognized command found", out):
                raise ConfigApplyError(f"设备返回配置错误：{out}")
        return full_out

    def close(self):
        if self.sock:
            try:
                self.sock.close()
            except Exception:
                pass
            self.sock = None
        if self.session_log_fp and not self.session_log_fp.closed:
            self._write_log("===== SESSION END =====\n")
            self.session_log_fp.close()
