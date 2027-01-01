from common.parser import OutputParser

def test_create_vlan_and_verify(sw):
    sw.send_config([
        "undo info-center enable",
        "vlan 100",
        "name TEST_VLAN100"
    ])

    raw = sw.send_cmd("display vlan 100")
    vlan_data = OutputParser.parse_vlan_info(raw)

    assert vlan_data["vlan_id"] == "100"
    assert vlan_data["name"] == "TEST_VLAN100"
    assert vlan_data["vlan_type"] == "Static"

    sw.send_config(["undo vlan 100"])
