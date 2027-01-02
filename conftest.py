import pytest
import time
from pathlib import Path
from common.yaml_reader import read_yaml
from connection.tcp_console_conn import TcpConsoleDevice
from common.exceptions import DeviceConnectError
from common.logger import logger

GLOBAL_CFG = read_yaml("config/global.yaml")
SAVE_RAW = GLOBAL_CFG.get("save_raw_log_on_fail", False)

# 全局保存设备对象和名称
_global_sw = None
_global_dev_name = None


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


def backup_on_failure(dev_name, dev, case_name):
    """失败时备份配置 + 原始交互日志"""
    backup_dir = Path("logs/fail_backup")
    backup_dir.mkdir(parents=True, exist_ok=True)
    ts = time.strftime("%Y%m%d_%H%M%S")

    try:
        # 保存 current-configuration
        cfg = dev.send_cmd("display current-configuration")
        cfg_file = backup_dir / f"{dev_name}_{case_name}_{ts}.cfg"
        cfg_file.write_text(cfg, encoding="utf-8")
        logger.info(f"用例失败，配置备份保存至：{cfg_file}")
        print(f"\n!!! 用例失败，已保存配置：{cfg_file}")

        # 保存原始交互日志
        if SAVE_RAW:
            raw_text = dev.get_raw_log()
            raw_file = backup_dir / f"{dev_name}_{case_name}_{ts}_raw.log"
            raw_file.write_text(raw_text, encoding="utf-8")
            logger.info(f"用例失败，原始交互日志保存至：{raw_file}")
            print(f"!!! 用例失败，原始日志保存：{raw_file}")

    except Exception as e:
        logger.exception("失败现场备份保存异常")
        print(f"\n!!! 失败备份出错：{e}")


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()

    if rep.when == "call" and rep.failed:
        if _global_sw and _global_dev_name:
            backup_on_failure(_global_dev_name, _global_sw, item.name)


@pytest.fixture(scope="session")
def sw(request):
    global _global_sw, _global_dev_name
    topo_path = request.config.getoption("--topo")
    dev_name = request.config.getoption("--dev")
    dev_cfg = read_yaml(topo_path)[dev_name]

    dev = TcpConsoleDevice(
        host=dev_cfg["host"],
        port=dev_cfg["port"],
    )
    try:
        dev.connect()
        _global_sw = dev
        _global_dev_name = dev_name
        yield dev
    except DeviceConnectError as e:
        pytest.fail(f"设备 [{dev_name}] 连接失败：{e}")
    finally:
        dev.close()


@pytest.fixture(scope="function", autouse=True)
def reset_raw_buffer(sw):
    # 每条用例执行前清空单用例缓存，保证raw.log只包含当前用例交互
    sw.clear_raw_log()
