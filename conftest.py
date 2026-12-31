import pytest
from common.yaml_reader import read_yaml
from connection.netmiko_conn import NetmikoDevice
from common.exceptions import DeviceConnectError

def pytest_addoption(parser):
    parser.addoption("--topo", action="store", default=None, help="拓扑yaml文件路径")


@pytest.fixture(scope="session")
def sw():
    dev_cfg = read_yaml("config/devices.yaml")["hcl_sw1"]
    dev = NetmikoDevice(
        host=dev_cfg["host"],
        port=dev_cfg["port"],
        username=dev_cfg["username"],
        password=dev_cfg["password"],
        device_type=dev_cfg.get("device_type", "h3c")
    )
    try:
        dev.connect()
        yield dev
    except DeviceConnectError as e:
        pytest.fail(f"设备连接失败：{e}")
    finally:
        dev.close()
