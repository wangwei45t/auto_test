import yaml
from common.logger import logger

def read_yaml(file_path: str):
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)
        logger.info(f"读取yaml文件成功：{file_path}")
        return data
    except Exception as e:
        logger.error(f"读取yaml失败 {file_path}, err: {e}")
        raise
