import socket
import time
from common.logger import logger
from connection.base_device import BaseDevice


class TcpConsoleDevice(BaseDevice):
    def __init__(self, device_info: dict):
        self.dev_info = device_info
        self.host = device_info["host"]
        self.port = int(device_info["port"])
        self.prompt = device_info.get("prompt", "<H3C>")
        self.sock = None

    def connect(self):
        try:
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.sock.settimeout(3)
            self.sock.connect((self.host, self.port))
            # 先读掉登录横幅
            self._read_until_prompt()
            # 额外发一次回车，刷新提示符
            self.sock.sendall(b"\r\n")
            self._read_until_prompt()
            logger.info(f"TCP Console {self.host}:{self.port} 连接成功")
        except Exception as e:
            logger.error(f"TCP Console 连接失败：{e}")
            raise


    def _read_until_prompt(self):
        buf = b""
        while True:
            try:
                data = self.sock.recv(2048)
            except socket.timeout:
                break
            if not data:
                break
            buf += data
            if self.prompt.encode() in buf:
                break
        return buf.decode("utf-8", errors="ignore")

    def send_cmd(self, cmd: str):
        if not self.sock:
            raise ConnectionError("TCP Console 未连接")
        logger.info(f"TCP 下发命令：{cmd}")
        self.sock.sendall((cmd + "\r\n").encode())
        buf = b""
        start = time.time()
        prompt_bytes = self.prompt.encode()
        while True:
            # 总超时 10 秒，防止死循环
            if time.time() - start > 10:
                logger.warning("读取命令输出超时")
                break
            data = self.sock.recv(2048)
            if not data:
                break
            buf += data
            # 遇到 --More-- 发送空格翻页
            if b"---- More ----" in buf:
                self.sock.sendall(b" ")
                continue
            # 读到提示符，代表命令执行完毕
            if prompt_bytes in buf:
                break
        out = buf.decode("utf-8", errors="ignore")
        return out


    def send_config(self, config_list: list):
        if not self.sock:
            raise ConnectionError("TCP Console 未连接")
        outputs = []
        self.send_cmd("system-view")
        for cfg in config_list:
            outputs.append(self.send_cmd(cfg))
        self.send_cmd("return")
        return "\n".join(outputs)

    def close(self):
        if self.sock:
            self.sock.close()
            logger.info(f"TCP Console {self.host}:{self.port} 已关闭")
