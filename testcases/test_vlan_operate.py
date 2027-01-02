import pytest
from common.parser import OutputParser
from common.exceptions import ConfigApplyError

TEST_VLAN_ID = 100
TEST_VLAN_NAME = "TEST_VLAN100"
TEST_IF = "GigabitEthernet1/0/1"


@pytest.mark.feature
def test_vlan_add_untagged_interface(sw):
    success = False
    try:
        # 前置清理：保证本次用例起始环境干净
        sw.send_config([f"undo vlan {TEST_VLAN_ID}"])

        # 1. 创建 vlan + 命名
        sw.send_config([
            f"vlan {TEST_VLAN_ID}",
            f"name {TEST_VLAN_NAME}",
            "quit"
        ])

        # 2. 接口配置 access 加入 vlan
        sw.send_config([
            f"interface {TEST_IF}",
            f"port access vlan {TEST_VLAN_ID}",
            "quit"
        ])

        # 3. 查询解析校验
        raw = sw.send_cmd(f"display vlan {TEST_VLAN_ID}")
        vlan_data = OutputParser.parse_vlan_info(raw)

        assert vlan_data["vlan_id"] == str(TEST_VLAN_ID), "vlan id 不一致"
        assert vlan_data["name"] == TEST_VLAN_NAME, "vlan name 校验失败"
        assert TEST_IF in vlan_data["untagged_ports"], "接口未加入 untagged 列表"
        #assert "GigabitEthernet1/0/99" in vlan_data["untagged_ports"], "接口未加入 untagged 列表"


        success = True
    finally:
        if success:
            # 只有用例全部通过才清理；失败则保留现场
            sw.send_config([f"undo vlan {TEST_VLAN_ID}"])


@pytest.mark.smoke
def test_bad_config_should_raise(sw):
    with pytest.raises(ConfigApplyError):
        sw.send_config(["syy"])
