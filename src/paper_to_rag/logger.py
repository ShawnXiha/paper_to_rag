"""
日志模块
"""

from pathlib import Path
from typing import Optional

from loguru import logger
from rich.console import Console

from paper_to_rag.config import LoggingConfig

console = Console()


def setup_logging(config: LoggingConfig) -> None:
    """
    配置日志

    Args:
        config: 日志配置
    """
    # 移除默认处理器
    logger.remove()

    # 控制台输出（使用 rich）
    logger.add(
        lambda msg: console.print(msg),
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <level>{message}</level>",
        level=config.level,
        colorize=True,
    )

    # 文件输出
    log_file = Path(config.file)
    log_file.parent.mkdir(parents=True, exist_ok=True)

    logger.add(
        log_file,
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
        level=config.level,
        rotation=config.rotation,
        retention=config.retention,
        encoding="utf-8",
    )


def get_logger(name: str):
    """
    获取命名日志记录器

    Args:
        name: 日志记录器名称

    Returns:
        Logger: 日志记录器
    """
    return logger.bind(name=name)
