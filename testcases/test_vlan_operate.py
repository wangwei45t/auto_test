import pytest
from common.parser import OutputParser
from common.exceptions import ConfigApplyError

TEST_VLAN_ID = 100
TEST_VLAN_NAME = "TEST_VLAN100"
TEST_IF = "GigabitEthernet1/0/1"


@pytest.mark.feature
def test_vlan_add_untagged_interface(sw):
    try:
        # 1. 创建 vlan
        sw.send_config([
            f"vlan {TEST_VLAN_ID}",
            f"name {TEST_VLAN_NAME}",
            "quit"
        ])

        # 2. 进入接口，配置为 untagged
        sw.send_config([
            f"interface {TEST_IF}",
            f"port access vlan {TEST_VLAN_ID}",
            "quit"
        ])

        # 3. 查询 vlan 信息并解析
        raw = sw.send_cmd(f"display vlan {TEST_VLAN_ID}")
        vlan_data = OutputParser.parse_vlan_info(raw)

        # 断言
        assert vlan_data["vlan_id"] == str(TEST_VLAN_ID)
        assert vlan_data["name"] == TEST_VLAN_NAME
        assert TEST_IF in vlan_data["untagged_ports"]

    finally:
        # 兜底清理：无论用例成功还是失败，都把接口恢复、删除 vlan
        try:
            # 先把接口从 vlan 剥离（切回 access vlan 1）
            sw.send_config([
                f"interface {TEST_IF}",
                "undo port access vlan",
                "quit",
                f"undo vlan {TEST_VLAN_ID}"
            ])
        except Exception as e:
            # 清理阶段报错只打日志，不影响原有用例结果
            print(f"[兜底清理警告] 清理资源异常：{e}")


@pytest.mark.smoke
def test_bad_config_should_raise(sw):
    """下发错误配置命令，预期抛出 ConfigApplyError"""
    with pytest.raises(ConfigApplyError) as exc_info:
        sw.send_config(["syy"])
    print(f"捕获到预期报错：{exc_info.value}")
