from common.yaml_reader import read_yaml
from connection.netmiko_conn import NetmikoDevice

devs = read_yaml("config/devices.yaml")
dev = NetmikoDevice(devs["hcl_sw1"])

dev.connect()
print(dev.send_cmd("display version"))
print(dev.send_cmd("display vlan"))
dev.close()
