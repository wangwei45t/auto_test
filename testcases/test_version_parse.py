import pytest
from common.parser import OutputParser

@pytest.mark.smoke
def test_display_version_parse(sw):
    output = sw.send_cmd("display version")
    parsed = OutputParser.parse_version(output)

    assert parsed.get("version"), "版本号解析为空"
    assert parsed.get("device"), "设备型号解析为空"
