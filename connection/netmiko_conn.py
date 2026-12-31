# 【调试临时代码：Telnet raw socket 方案，当前弃用，保留备查】
from netmiko import ConnectHandler
from common.exceptions import DeviceConnectError, CommandExecuteError, ConfigApplyError
from connection.base_device import BaseDevice
from common.yaml_reader import read_yaml

GLOBAL_CFG = read_yaml("config/global.yaml")


class NetmikoDevice(BaseDevice):
    def __init__(self, host, port, username, password, device_type="h3c"):
        self.host = host
        self.port = port
        self.username = username
        self.password = password
        self.device_type = device_type
        self.conn = None
        self.connect_timeout = GLOBAL_CFG["connect_timeout"]

    def connect(self):
        try:
            dev_info = {
                "device_type": self.device_type,
                "host": self.host,
                "port": self.port,
                "username": self.username,
                "password": self.password,
                "timeout": self.connect_timeout,
            }
            self.conn = ConnectHandler(**dev_info)
        except Exception as e:
            raise DeviceConnectError(f"设备连接失败：{e}")

    def send_cmd(self, cmd: str) -> str:
        if not self.conn:
            raise CommandExecuteError("未建立连接")
        try:
            return self.conn.send_command(cmd)
        except Exception as e:
            raise CommandExecuteError(f"命令执行异常：{e}")

    def send_config(self, config_list: list) -> str:
        if not self.conn:
            raise ConfigApplyError("未建立连接")
        try:
            return self.conn.send_config_set(config_list)
        except Exception as e:
            raise ConfigApplyError(f"配置下发异常：{e}")

    def close(self):
        if self.conn:
            self.conn.disconnect()
            self.conn = None
