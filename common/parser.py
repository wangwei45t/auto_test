# common/parser.py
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
        """解析 H3C Comware display interface brief"""
        logger.info("开始解析 interface brief")
        data = []
        lines = raw_text.strip().splitlines()
        # 覆盖 HCL 实际出现的接口前缀
        prefix_list = (
            "InLoop0",
            "MGE",
            "NULL0",
            "REG0",
            "FGE",
            "GE",
            "XGE",
        )
        for line in lines:
            line_strip = line.strip()
            if line_strip.startswith(prefix_list):
                data.append(line_strip)
        return data
