import pytest

@pytest.mark.smoke
def test_sw_version(sw):
    output = sw.send_cmd("display version")
    assert "H3C Comware" in output
    assert "S6850" in output
