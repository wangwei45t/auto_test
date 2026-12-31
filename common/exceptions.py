class AutoTestBaseError(Exception):
    """框架自定义异常基类"""
    pass


class DeviceConnectError(AutoTestBaseError):
    """设备连接失败"""
    pass


class CommandExecuteError(AutoTestBaseError):
    """命令下发执行异常，设备返回报错"""
    pass


class ParseError(AutoTestBaseError):
    """回显解析失败"""
    pass


class ConfigApplyError(AutoTestBaseError):
    """配置下发失败"""
    pass
