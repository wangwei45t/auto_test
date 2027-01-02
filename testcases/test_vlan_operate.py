import pytest
import time
from common.parser import OutputParser
from common.exceptions import ConfigApplyError

TEST_VLAN_ID = 100
TEST_VLAN_NAME = "TEST_VLAN100"
TEST_IF = "GigabitEthernet1/0/1"

TEST_VLAN_ID_TAG = 200
TEST_VLAN_NAME_TAG = "TEST_VLAN200_TAG"
TEST_IF_TAG = "GigabitEthernet1/0/2"

TEST_VLAN_DESC_ID = 300
TEST_DESC = "THIS_IS_VLAN300_DESC"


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


@pytest.mark.feature
def test_vlan_add_tagged_interface(sw):
    case_start = time.perf_counter()
    success = False
    try:
        t0 = time.perf_counter()
        # 前置清理
        try:
            sw.enter_system_view()
            sw.send_config([f"undo vlan {TEST_VLAN_ID_TAG}"])
            sw.quit_to_user_view()
        except ConfigApplyError:
            pass
        print(f"[CASE TIME] tagged 前置清理耗时: {time.perf_counter() - t0:.3f} s")

        t0 = time.perf_counter()
        sw.enter_system_view()
        sw.send_config([
            f"vlan {TEST_VLAN_ID_TAG}",
            f"name {TEST_VLAN_NAME_TAG}",
        ])
        sw.quit_to_user_view()
        print(f"[CASE TIME] 创建 vlan200 耗时: {time.perf_counter() - t0:.3f} s")

        t0 = time.perf_counter()
        sw.enter_system_view()
        sw.send_config([
            f"interface {TEST_IF_TAG}",
            f"port link-type trunk",
            f"port trunk permit vlan {TEST_VLAN_ID_TAG}",
        ])
        sw.quit_to_user_view()
        print(f"[CASE TIME] 接口配置 trunk + permit vlan 耗时: {time.perf_counter() - t0:.3f} s")

        t0 = time.perf_counter()
        raw = sw.send_cmd(f"display vlan {TEST_VLAN_ID_TAG}")
        print(f"[CASE TIME] display vlan 耗时: {time.perf_counter() - t0:.3f} s")

        t0 = time.perf_counter()
        vlan_data = OutputParser.parse_vlan_info(raw)
        print(f"[CASE TIME] 解析耗时: {time.perf_counter() - t0:.6f} s")

        t0 = time.perf_counter()
        assert vlan_data["vlan_id"] == str(TEST_VLAN_ID_TAG), "vlan id 不一致"
        assert vlan_data["name"] == TEST_VLAN_NAME_TAG, "vlan name 校验失败"
        assert TEST_IF_TAG in vlan_data["tagged_ports"], "接口未加入 tagged 列表"
        print(f"[CASE TIME] 断言校验耗时: {time.perf_counter() - t0:.6f} s")

        success = True
    finally:
        if success:
            t0 = time.perf_counter()
            try:
                sw.enter_system_view()
                sw.send_config([
                    f"interface {TEST_IF_TAG}",
                    f"undo port trunk permit vlan {TEST_VLAN_ID_TAG}",
                    f"undo port link-type",
                ])
                sw.send_config([f"undo vlan {TEST_VLAN_ID_TAG}"])
                sw.quit_to_user_view()
            except ConfigApplyError:
                pass
            print(f"[CASE TIME] finally 清理 vlan200 耗时: {time.perf_counter() - t0:.3f} s")
    print(f"\n[CASE TIME] ====== test_vlan_add_tagged_interface 总耗时: {time.perf_counter() - case_start:.3f} s ======\n")


@pytest.mark.feature
def test_vlan_modify_description(sw):
    case_start = time.perf_counter()
    success = False
    try:
        t0 = time.perf_counter()
        try:
            sw.enter_system_view()
            sw.send_config([f"undo vlan {TEST_VLAN_DESC_ID}"])
            sw.quit_to_user_view()
        except ConfigApplyError:
            pass
        print(f"[CASE TIME] desc 前置清理耗时: {time.perf_counter() - t0:.3f} s")

        t0 = time.perf_counter()
        sw.enter_system_view()
        sw.send_config([
            f"vlan {TEST_VLAN_DESC_ID}",
            f"description {TEST_DESC}",
        ])
        sw.quit_to_user_view()
        print(f"[CASE TIME] 创建+配置描述耗时: {time.perf_counter() - t0:.3f} s")

        t0 = time.perf_counter()
        raw = sw.send_cmd(f"display vlan {TEST_VLAN_DESC_ID}")
        print(f"[CASE TIME] display vlan 耗时: {time.perf_counter() - t0:.3f} s")

        vlan_data = OutputParser.parse_vlan_info(raw)
        assert vlan_data["vlan_id"] == str(TEST_VLAN_DESC_ID)
        assert vlan_data["description"] == TEST_DESC, "vlan description 不匹配"

        success = True
    finally:
        if success:
            t0 = time.perf_counter()
            try:
                sw.enter_system_view()
                sw.send_config([f"undo vlan {TEST_VLAN_DESC_ID}"])
                sw.quit_to_user_view()
            except ConfigApplyError:
                pass
            print(f"[CASE TIME] finally 清理 vlan300 耗时: {time.perf_counter() - t0:.3f} s")
    print(f"\n[CASE TIME] ====== test_vlan_modify_description 总耗时: {time.perf_counter() - case_start:.3f} s ======\n")


@pytest.mark.feature
def test_vlan1_cannot_be_deleted(sw):
    case_start = time.perf_counter()
    with pytest.raises(ConfigApplyError):
        sw.send_config(["undo vlan 1"])
    print(f"\n[CASE TIME] ====== test_vlan1_cannot_be_deleted 总耗时: {time.perf_counter() - case_start:.3f} s ======\n")


@pytest.mark.smoke
def test_bad_config_should_raise(sw):
    t0 = time.perf_counter()
    with pytest.raises(ConfigApplyError):
        sw.send_config(["syy"])
    print(f"[CASE TIME] test_bad_config_should_raise 总耗时: {time.perf_counter() - t0:.3f} s")

