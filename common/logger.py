from loguru import logger
import os

LOG_DIR = "logs"
if not os.path.exists(LOG_DIR):
    os.makedirs(LOG_DIR)

log_file = os.path.join(LOG_DIR, "run.log")

logger.add(
    log_file,
    rotation="10 MB",
    retention="7 days",
    level="INFO",
    format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {message}",
    encoding="utf-8"
)

if __name__ == "__main__":
    logger.info("日志模块测试")
    logger.warning("警告测试")
    logger.error("错误测试")
