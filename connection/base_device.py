from abc import ABC, abstractmethod

class BaseDevice(ABC):
    @abstractmethod
    def connect(self):
        """建立设备连接"""
        pass

    @abstractmethod
    def send_cmd(self, cmd: str):
        """下发查询类命令，返回回显"""
        pass

    @abstractmethod
    def send_config(self, config_list: list):
        """批量下发配置，传入配置列表"""
        pass

    @abstractmethod
    def close(self):
        """关闭连接"""
        pass
