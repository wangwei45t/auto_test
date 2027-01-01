import pytest
from common.parser import OutputParser

@pytest.mark.smoke
def test_display_interface_brief(sw):
    output = sw.send_cmd("display interface brief")
    res = OutputParser.parse_interface_brief(output)
    assert len(res) > 0, "没有解析到接口信息"
