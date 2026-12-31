import time
import socket
from common.yaml_reader import read_yaml
from common.exceptions import DeviceConnectError, CommandExecuteError, ConfigApplyError
from connection.base_device import BaseDevice

GLOBAL_CFG = read_yaml("config/global.yaml")


class TcpConsoleDevice(BaseDevice):
    def __init__(self, host: str, port: int, prompt: str = "<H3C>"):
        self.host = host
        self.port = port
        self.prompt = prompt
        self.sock = None
        self.connect_timeout = GLOBAL_CFG["connect_timeout"]
        self.cmd_timeout = GLOBAL_CFG["cmd_timeout"]
        self.page_wait = GLOBAL_CFG["page_wait"]

    def connect(self):
        try:
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.sock.settimeout(self.connect_timeout)
            self.sock.connect((self.host, self.port))
            # 连上之后先吃掉 banner，等待提示符
            self._read_until_prompt()
        except Exception as e:
            raise DeviceConnectError(f"连接 {self.host}:{self.port} 失败：{e}")

    def _read_until_prompt(self):
        buf = b""
        prompt_bytes = self.prompt.encode()
        start = time.time()
        while time.time() - start < self.cmd_timeout:
            try:
                data = self.sock.recv(2048)
            except socket.timeout:
                raise CommandExecuteError("读取回显超时")
            if not data:
                raise CommandExecuteError("连接断开，无数据返回")
            buf += data
            print("DEBUG:", buf.decode("utf-8", errors="ignore"))
            # 遇到翻页提示符
            if b"---- More ----" in buf:
                self.sock.send(b" ")
                time.sleep(self.page_wait)
                continue
            if prompt_bytes in buf:
                return buf.decode("utf-8", errors="ignore")
        raise CommandExecuteError("等待提示符超时")

    def send_cmd(self, cmd: str) -> str:
        if self.sock is None:
            raise CommandExecuteError("未建立设备连接")
        self.sock.sendall((cmd + "\r\n").encode())
        return self._read_until_prompt()

    def send_config(self, config_list: list) -> str:
        """
        批量下发配置
        :param config_list: 配置行列表，例如 ["vlan 100", "port GE1/0/1 access vlan 100"]
        """
        if self.sock is None:
            raise ConfigApplyError("未建立设备连接")
        # 进入系统视图
        self.sock.sendall(b"system-view\r\n")
        self._read_until_prompt()
        full_output = ""
        for line in config_list:
            self.sock.sendall((line + "\r\n").encode())
            out = self._read_until_prompt()
            full_output += out
            # H3C 以 % 标记命令错误
            if "%" in out:
                raise ConfigApplyError(f"配置命令错误，命令：{line}，回显：{out}")
        # 退出系统视图
        self.sock.sendall(b"quit\r\n")
        self._read_until_prompt()
        return full_output

    def close(self):
        if self.sock:
            self.sock.close()
            self.sock = None
