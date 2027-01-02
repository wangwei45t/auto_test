import sys
import os
# 把项目根目录加入 python path
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, BASE_DIR)

import time
from connection.tcp_console_conn import TcpConsoleDevice
from common.yaml_reader import read_yaml


def main():
    dev_cfg = read_yaml("config/devices.yaml")
    backup_dir = "logs/backup"
    os.makedirs(backup_dir, exist_ok=True)

    for dev_name, item in dev_cfg.items():
        host = item["host"]
        port = item["port"]
        print(f"===== 开始备份 {dev_name} {host}:{port} =====")
        dev = TcpConsoleDevice(host, port)
        try:
            dev.connect()
            out = dev.send_cmd("display current-configuration")
            ts = time.strftime("%Y%m%d_%H%M%S")
            fname = f"{dev_name}_{ts}.cfg"
            path = os.path.join(backup_dir, fname)
            with open(path, "w", encoding="utf-8") as f:
                f.write(out)
            print(f"✅ 配置已保存：{path}")
        except Exception as e:
            print(f"❌ 备份失败 {dev_name}: {e}")
        finally:
            dev.close()


if __name__ == "__main__":
    main()
