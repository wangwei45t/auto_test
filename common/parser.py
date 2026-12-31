import re

def normalize_interface_name(if_name: str) -> str:
    """
    标准化接口名称，兼容简写、全称
    示例：
    GE1/0/1      -> GigabitEthernet1/0/1
    10GE1/0/1    -> TenGigabitEthernet1/0/1
    25GE1/0/1    -> TwentyFiveGigEthernet1/0/1
    100GE1/0/1   -> HundredGigabitEthernet1/0/1
    InLoop0、NULL0 逻辑口原样保留
    """
    mapping = [
        (re.compile(r"^GE(\d.*)"), r"GigabitEthernet\1"),
        (re.compile(r"^10GE(\d.*)"), r"TenGigabitEthernet\1"),
        (re.compile(r"^25GE(\d.*)"), r"TwentyFiveGigEthernet\1"),
        (re.compile(r"^100GE(\d.*)"), r"HundredGigabitEthernet\1"),
        (re.compile(r"^FGE(\d.*)"), r"FortyGigabitEthernet\1"),
    ]
    s = if_name.strip()
    # 逻辑口直接返回
    if s.startswith(("InLoop", "NULL", "REG")):
        return s
    for pat, repl in mapping:
        if pat.match(s):
            return pat.sub(repl, s)
    # 已经是全称，直接返回
    return s


def parse_interface_brief(raw_text: str) -> dict:
    """
    解析 H3C display interface brief
    返回：{标准化接口名: {link, protocol, ip, desc}}
    """
    result = {}
    lines = raw_text.splitlines()
    route_mode = False
    bridge_mode = False

    for line in lines:
        line = line.strip()
        if not line or "---- More ----" in line:
            continue
        if "Brief information on interfaces in route mode" in line:
            route_mode = True
            bridge_mode = False
            continue
        if "Brief information on interfaces in bridge mode" in line:
            route_mode = False
            bridge_mode = True
            continue
        # 跳过表头说明行
        if line.startswith(("Link:", "Protocol:", "Speed:", "Duplex:", "Type:", "Interface")):
            continue

        parts = line.split()
        if len(parts) < 2:
            continue
        if_name = parts[0]
        if route_mode:
            link = parts[1]
            protocol = parts[2] if len(parts) >= 3 else ""
            ip = parts[3] if len(parts) >= 4 else ""
            desc = " ".join(parts[4:]) if len(parts) >= 5 else ""
        elif bridge_mode:
            link = parts[1]
            speed = parts[2] if len(parts) >= 3 else ""
            duplex = parts[3] if len(parts) >= 4 else ""
            itype = parts[4] if len(parts) >= 5 else ""
            pvid = parts[5] if len(parts) >= 6 else ""
            desc = " ".join(parts[6:]) if len(parts) >= 7 else ""
            protocol = ""
            ip = ""
        else:
            continue

        norm_name = normalize_interface_name(if_name)
        result[norm_name] = {
            "original": if_name,
            "link": link,
            "protocol": protocol,
            "ip": ip,
            "desc": desc
        }
    return result
