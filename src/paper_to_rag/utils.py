"""
工具函数模块
"""

import hashlib
from pathlib import Path
from typing import Any


def compute_file_hash(file_path: Path) -> str:
    """
    计算文件的 SHA-256 哈希值

    Args:
        file_path: 文件路径

    Returns:
        str: SHA-256 哈希值（十六进制）
    """
    sha256_hash = hashlib.sha256()
    with open(file_path, "rb") as f:
        for byte_block in iter(lambda: f.read(4096), b""):
            if not byte_block:
                break
            sha256_hash.update(byte_block)
    return sha256_hash.hexdigest()


def ensure_dir(path: Path | str) -> Path:
    """
    确保目录存在

    Args:
        path: 目录路径

    Returns:
        Path: 目录路径
    """
    dir_path = Path(path)
    dir_path.mkdir(parents=True, exist_ok=True)
    return dir_path


def safe_filename(filename: str) -> str:
    """
    生成安全的文件名

    Args:
        filename: 原始文件名

    Returns:
        str: 安全的文件名
    """
    # 替换不安全字符
    unsafe_chars = '<>:"/\\|?*'
    for char in unsafe_chars:
        filename = filename.replace(char, "_")
    return filename
