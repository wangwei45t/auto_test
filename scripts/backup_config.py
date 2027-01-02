import sys
import os
from pathlib import Path
# 把项目根目录加入 python path
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, BASE_DIR)

import time
from connection.tcp_console_conn import TcpConsoleDevice
from common.yaml_reader import read_yaml
from common.logger import logger
from common.exceptions import DeviceConnectError, CommandExecuteError


def main():
    dev_cfg = read_yaml("config/devices.yaml")
    backup_dir = Path("logs/backup")
    backup_dir.mkdir(parents=True, exist_ok=True)

    # 可选：接收参数，指定单台设备
    target_dev = sys.argv[1] if len(sys.argv) > 1 else None
    if target_dev:
        if target_dev not in dev_cfg:
            logger.error(f"设备 {target_dev} 不存在于 devices.yaml")
            print(f"❌ 设备 {target_dev} 不存在！")
            return
        dev_list = {target_dev: dev_cfg[target_dev]}
    else:
        dev_list = dev_cfg

    success_count = 0
    fail_count = 0

    for dev_name, item in dev_list.items():
        host = item.get("host")
        port = item.get("port")
        if not host or not port:
            msg = f"设备 {dev_name} 配置缺失 host / port，跳过"
            logger.warning(msg)
            print(f"⚠️ {msg}")
            fail_count += 1
            continue

        print(f"\n===== 开始备份 {dev_name} {host}:{port} =====")
        dev = TcpConsoleDevice(host, port)
        try:
            dev.connect()
            out = dev.send_cmd("display current-configuration")
            ts = time.strftime("%Y%m%d_%H%M%S")
            fname = f"{dev_name}_{ts}.cfg"
            path = backup_dir / fname
            path.write_text(out, encoding="utf-8")
            logger.info(f"设备 {dev_name} 配置备份成功，文件：{path}")
            print(f"✅ 配置已保存：{path}")
            success_count += 1
        except DeviceConnectError as e:
            logger.error(f"设备 {dev_name} 连接失败：{e}")
            print(f"❌ 连接失败 {dev_name}: {e}")
            fail_count += 1
        except CommandExecuteError as e:
            logger.error(f"设备 {dev_name} 执行 display current-configuration 失败：{e}")
            print(f"❌ 命令执行失败 {dev_name}: {e}")
            fail_count += 1
        except Exception as e:
            logger.exception(f"设备 {dev_name} 备份发生未知异常")
            print(f"❌ 备份失败 {dev_name}: {e}")
            fail_count += 1
        finally:
            dev.close()

    print(f"\n===== 备份汇总：成功 {success_count} 台，失败 {fail_count} 台 =====")
    logger.info(f"批量备份结束：成功 {success_count}，失败 {fail_count}")


if __name__ == "__main__":
    main()
