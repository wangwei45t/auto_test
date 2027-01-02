import pytest
import time
from common.parser import OutputParser
from common.exceptions import ConfigApplyError

TEST_VLAN_ID = 100
TEST_VLAN_NAME = "TEST_VLAN100"
TEST_IF = "GigabitEthernet1/0/1"


@pytest.mark.feature
def test_vlan_add_untagged_interface(sw):
    case_start = time.perf_counter()
    success = False
    try:
        t0 = time.perf_counter()
        # 前置清理
        try:
            sw.enter_system_view()
            sw.send_config([f"undo vlan {TEST_VLAN_ID}"])
            sw.quit_to_user_view()
        except ConfigApplyError:
            pass
        print(f"[CASE TIME] 前置清理 undo vlan 耗时: {time.perf_counter() - t0:.3f} s")

        t0 = time.perf_counter()
        # 1. 创建 vlan + 命名
        sw.enter_system_view()
        sw.send_config([
            f"vlan {TEST_VLAN_ID}",
            f"name {TEST_VLAN_NAME}",
        ])
        sw.quit_to_user_view()
        print(f"[CASE TIME] 创建vlan+name 耗时: {time.perf_counter() - t0:.3f} s")

        t0 = time.perf_counter()
        # 2. 接口配置 access 加入 vlan
        sw.enter_system_view()
        sw.send_config([
            f"interface {TEST_IF}",
            f"port access vlan {TEST_VLAN_ID}",
        ])
        sw.quit_to_user_view()
        print(f"[CASE TIME] 接口 port access 配置耗时: {time.perf_counter() - t0:.3f} s")

        t0 = time.perf_counter()
        raw = sw.send_cmd(f"display vlan {TEST_VLAN_ID}")
        print(f"[CASE TIME] display vlan 命令耗时: {time.perf_counter() - t0:.3f} s")

        t0 = time.perf_counter()
        vlan_data = OutputParser.parse_vlan_info(raw)
        print(f"[CASE TIME] 解析耗时: {time.perf_counter() - t0:.6f} s")

        t0 = time.perf_counter()
        assert vlan_data["vlan_id"] == str(TEST_VLAN_ID), "vlan id 不一致"
        assert vlan_data["name"] == TEST_VLAN_NAME, "vlan name 校验失败"
        assert TEST_IF in vlan_data["untagged_ports"], "接口未加入 untagged 列表"
        #assert "GigabitEthernet1/0/99" in vlan_data["untagged_ports"]

        print(f"[CASE TIME] 断言校验耗时: {time.perf_counter() - t0:.6f} s")

        success = True
    finally:
        if success:
            t0 = time.perf_counter()
            try:
                sw.enter_system_view()
                sw.send_config([f"undo vlan {TEST_VLAN_ID}"])
                sw.quit_to_user_view()
            except ConfigApplyError:
                pass
            print(f"[CASE TIME] finally 清理 undo vlan 耗时: {time.perf_counter() - t0:.3f} s")

    print(f"\n[CASE TIME] ====== 用例总耗时: {time.perf_counter() - case_start:.3f} s ======\n")


@pytest.mark.smoke
def test_bad_config_should_raise(sw):
    t0 = time.perf_counter()
    with pytest.raises(ConfigApplyError):
        sw.send_config(["syy"])
    print(f"[CASE TIME] test_bad_config_should_raise 总耗时: {time.perf_counter() - t0:.3f} s")
