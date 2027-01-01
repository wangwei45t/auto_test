import pytest
from common.yaml_reader import read_yaml
from connection.tcp_console_conn import TcpConsoleDevice
from common.exceptions import DeviceConnectError


def pytest_addoption(parser):
    parser.addoption(
        "--topo",
        action="store",
        default="config/devices.yaml",
        help="拓扑设备yaml路径，默认 config/devices.yaml"
    )
    parser.addoption(
        "--dev",
        action="store",
        default="hcl_sw1",
        help="选择设备名称，默认 hcl_sw1"
    )


@pytest.fixture(scope="session")
def sw(request):
    topo_path = request.config.getoption("--topo")
    dev_name = request.config.getoption("--dev")
    dev_cfg = read_yaml(topo_path)[dev_name]

    dev = TcpConsoleDevice(
        host=dev_cfg["host"],
        port=dev_cfg["port"],
    )
    try:
        dev.connect()
        yield dev
    except DeviceConnectError as e:
        pytest.fail(f"设备 [{dev_name}] 连接失败：{e}")
    finally:
        dev.close()
