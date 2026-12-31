from common.yaml_reader import read_yaml
from connection.tcp_console_conn import TcpConsoleDevice

devs = read_yaml("config/devices.yaml")
dev = TcpConsoleDevice(devs["hcl_sw1"])

try:
    dev.connect()
    out = dev.send_cmd("display version")
    print(out)
finally:
    dev.close()
