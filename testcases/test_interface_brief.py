from common.parser import parse_interface_brief

def test_interface_brief(sw):
    output = sw.send_cmd("display interface brief")
    iface_dict = parse_interface_brief(output)
    print("解析结果：", iface_dict)

    # 校验解析出来不为空
    assert len(iface_dict) > 0
    # 校验存在回环口（HCL 固定有）
    assert "InLoop0" in iface_dict
    # 校验管理口存在，并且链路状态是 UP
    mge = iface_dict.get("MGE0/0/0")
    assert mge is not None
    assert mge["link"] == "UP"
