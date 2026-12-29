from netmiko import ConnectHandler
from common.logger import logger
from connection.base_device import BaseDevice


class NetmikoDevice(BaseDevice):
    def __init__(self, device_info: dict):
        self.dev_info = device_info
        self.conn = None

    def connect(self):
        try:
            # 过滤掉 vendor，netmiko 不需要
            conn_args = {k: v for k, v in self.dev_info.items() if k != "vendor"}
            self.conn = ConnectHandler(**conn_args)
            logger.info(f"设备 {self.dev_info['host']} 连接成功")
        except Exception as e:
            logger.error(f"设备 {self.dev_info['host']} 连接失败：{e}")
            raise


    def send_cmd(self, cmd: str):
        if not self.conn:
            raise ConnectionError("还没有建立设备连接")
        logger.info(f"执行命令：{cmd}")
        output = self.conn.send_command(cmd)
        return output

    def send_config(self, config_list: list):
        if not self.conn:
            raise ConnectionError("还没有建立设备连接")
        logger.info(f"下发配置列表：{config_list}")
        output = self.conn.send_config_set(config_list)
        return output

    def close(self):
        if self.conn:
            self.conn.disconnect()
            logger.info(f"设备 {self.dev_info['host']} 连接已关闭")
