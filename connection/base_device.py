from abc import ABC, abstractmethod
from common.exceptions import DeviceConnectError


class BaseDevice(ABC):
    """设备抽象基类，所有连接方式必须实现这4个方法"""

    @abstractmethod
    def connect(self):
        """建立连接，失败抛出 DeviceConnectError"""
        pass

    @abstractmethod
    def send_cmd(self, cmd: str) -> str:
        """下发查询命令，返回回显；失败抛 CommandExecuteError"""
        pass

    @abstractmethod
    def send_config(self, config_list: list) -> str:
        """批量下发配置列表，返回回显；失败抛 ConfigApplyError"""
        pass

    @abstractmethod
    def close(self):
        """关闭连接"""
        pass
