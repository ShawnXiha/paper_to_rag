"""工具函数测试"""

import pytest
from pathlib import Path

from paper_to_rag.utils import compute_file_hash, ensure_dir, safe_filename


def test_compute_file_hash(tmp_path: Path):
    """测试文件哈希计算"""
    # 创建测试文件
    test_file = tmp_path / "test.txt"
    test_file.write_text("test content")

    # 计算哈希
    hash1 = compute_file_hash(test_file)
    hash2 = compute_file_hash(test_file)

    # 验证一致性
    assert hash1 == hash2
    assert len(hash1) == 64  # SHA-256 长度
    assert all(c in "0123456789abcdef" for c in hash1)


def test_ensure_dir(tmp_path: Path):
    """测试目录创建"""
    # 创建不存在的目录
    new_dir = tmp_path / "new_dir"
    assert not new_dir.exists()

    result = ensure_dir(new_dir)
    assert result == new_dir
    assert result.exists()

    # 创建已存在的目录
    result = ensure_dir(new_dir)
    assert result == new_dir


def test_safe_filename():
    """测试安全文件名生成"""
    # 测试不安全字符替换
    unsafe = "test<>:\"/\\|?*.txt"
    safe = safe_filename(unsafe)
    assert "<" not in safe
    assert ">" not in safe
    assert ":" not in safe
    assert "/" not in safe
    assert "\\" not in safe
    assert "|" not in safe
    assert "?" not in safe
    assert "*" not in safe
    assert safe == "test_______.txt"


def test_config_loading():
    """测试配置加载"""
    from paper_to_rag.config import Config

    # 测试默认配置加载
    config = Config.load()
    assert config.zotero is not None
    assert config.extraction is not None
    assert config.classification is not None
    assert config.indexing is not None


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
