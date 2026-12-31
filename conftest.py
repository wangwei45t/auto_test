import pytest
from common.yaml_reader import read_yaml
from connection.tcp_console_conn import TcpConsoleDevice

@pytest.fixture(scope="module")
def sw():
    """
    交换机设备 fixture
    scope="module"：这个 py 文件里所有用例共用一条连接
    前置：连接设备
    后置：自动关闭
    """
    dev_info = read_yaml("config/devices.yaml")["hcl_sw1"]
    dev = TcpConsoleDevice(dev_info)
    dev.connect()
    yield dev
    dev.close()
