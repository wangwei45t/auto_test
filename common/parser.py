import re
from common.logger import logger


class OutputParser:
    @staticmethod
    def parse_version(raw_text: str) -> dict:
        """解析 H3C Comware display version"""
        result = {}
        ver_pattern = re.compile(r"Version\s*:\s*([\w.\-]+)")
        dev_pattern = re.compile(r"H3C\s+([\w\-]+)")

        ver_match = ver_pattern.search(raw_text)
        dev_match = dev_pattern.search(raw_text)

        if ver_match:
            result["version"] = ver_match.group(1)
        if dev_match:
            result["device"] = dev_match.group(1)

        logger.info(f"解析结果：{result}")
        return result

    @staticmethod
    def parse_interface_brief(raw_text: str) -> list:
        """
        解析 H3C Comware display interface brief
        同时兼容 route mode、bridge mode 两张表格
        """
        logger.info("开始解析 interface brief")
        result = []
        lines = raw_text.splitlines()
        in_table = False

        for line in lines:
            line = line.strip()
            if not line:
                continue
            # 跳过说明行、表头注释
            if (line.startswith("Brief information")
                    or line.startswith("Link:")
                    or line.startswith("Protocol:")
                    or line.startswith("Speed:")
                    or line.startswith("Duplex:")
                    or line.startswith("Type:")):
                continue
            # 遇到 Interface 表头，开启读取
            if line.startswith("Interface"):
                in_table = True
                continue
            # 设备提示符停止
            if line.startswith("<H3C>") or line.startswith("[H3C"):
                in_table = False
                continue

            if in_table:
                parts = re.split(r"\s+", line)
                if len(parts) < 3:
                    continue
                name = parts[0]
                link = parts[1]
                proto = parts[2]

                item = {
                    "interface": name,
                    "link": link,
                    "protocol": proto,
                }
                # bridge 表：speed、duplex、type、pvid
                if len(parts) >= 6:
                    item["speed"] = parts[3]
                    item["duplex"] = parts[4]
                    item["type"] = parts[5]
                if len(parts) >= 7:
                    item["pvid"] = parts[6]
                # 路由表：primary ip
                if len(parts) >= 4 and parts[3] != "--":
                    item["primary_ip"] = parts[3]

                result.append(item)

        logger.info(f"解析 interface brief 完成，共 {len(result)} 条接口")
        return result

    @staticmethod
    def parse_vlan_info(raw_text: str) -> dict:
        """解析 H3C Comware display vlan xxx"""
        result = {
            "vlan_id": None,
            "vlan_type": None,
            "route_interface": None,
            "description": None,
            "name": None,
            "tagged_ports": [],
            "untagged_ports": []
        }
        patterns = {
            "vlan_id": re.compile(r"VLAN ID\s*:\s*(\d+)"),
            "vlan_type": re.compile(r"VLAN type\s*:\s*(\w+)"),
            "route_interface": re.compile(r"Route interface\s*:\s*([^\n]+)"),
            "description": re.compile(r"Description\s*:\s*([^\n]+)"),
            "name": re.compile(r"Name\s*:\s*([^\n]+)"),
        }
        for k, pat in patterns.items():
            m = pat.search(raw_text)
            if m:
                result[k] = m.group(1).strip()

        def clean_port_name(s: str):
            # 剔除 (D) 这类标记
            s = re.sub(r"\([A-Za-z]+\)$", "", s).strip()
            return s

        # 提取 untagged 端口列表
        untagged_block = re.search(r"Untagged ports:\s*\n(.*?)(\n\s*Tagged|$)", raw_text, re.S)
        if untagged_block:
            lines = untagged_block.group(1).strip().splitlines()
            for line in lines:
                line = line.strip()
                if (line
                        and line.lower() != "none"
                        and not line.startswith("<H3C>")
                        and not line.startswith("[H3C]")):
                    result["untagged_ports"].append(clean_port_name(line))

        # 提取 tagged 端口列表
        tagged_block = re.search(r"Tagged ports:\s*\n(.*?)(\n\s*Untagged|$)", raw_text, re.S)
        if tagged_block:
            lines = tagged_block.group(1).strip().splitlines()
            for line in lines:
                line = line.strip()
                if (line
                        and line.lower() != "none"
                        and not line.startswith("<H3C>")
                        and not line.startswith("[H3C]")):
                    result["tagged_ports"].append(clean_port_name(line))

        logger.info(f"vlan解析结果：{result}")
        return result
