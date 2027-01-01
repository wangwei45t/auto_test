import pytest
from common.yaml_reader import read_yaml
from connection.tcp_console_conn import TcpConsoleDevice
from common.exceptions import DeviceConnectError

def pytest_addoption(parser):
    parser.addoption("--topo", action="store", default=None, help="拓扑yaml文件路径")


@pytest.fixture(scope="function")
def sw():
    dev_cfg = read_yaml("config/devices.yaml")["hcl_sw1"]
    dev = TcpConsoleDevice(
        host=dev_cfg["host"],
        port=dev_cfg["port"]
    )
    try:
        dev.connect()
        yield dev
    except DeviceConnectError as e:
        pytest.fail(f"设备连接失败：{e}")
    finally:
        dev.close()
