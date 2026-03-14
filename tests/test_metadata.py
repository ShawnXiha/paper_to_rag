"""元数据模块测试"""

import pytest
import sqlite3
import tempfile
from pathlib import Path

from paper_to_rag.models import DocumentMetadata, Author
from paper_to_rag.zotero import ZoteroReader
from paper_to_rag.cache import MetadataCache


def test_metadata_model():
    """测试元数据模型"""
    author = Author(first_name="John", last_name="Smith")
    assert author.display_name == "Smith, John"

    author = Author(full_name="Jane Doe")
    assert author.display_name == "Jane Doe"


def test_metadata_cache(tmp_path: Path):
    """测试元数据缓存"""
    cache_path = tmp_path / "test_cache.db"
    cache = MetadataCache(str(cache_path))

    # 创建测试元数据
    metadata = DocumentMetadata(
        file_hash="test123",
        zotero_key="TEST001",
        title="Test Paper",
        authors=[Author(first_name="John", last_name="Smith")],
        year=2024,
        doi="10.1234/test",
    )

    # 测试设置和获取
    assert cache.set(metadata)
    retrieved = cache.get("test123")
    assert retrieved is not None
    assert retrieved.title == "Test Paper"
    assert retrieved.zotero_key == "TEST001"

    # 测试覆盖
    metadata.title = "Updated Title"
    assert cache.set(metadata, overwrite=True)
    retrieved = cache.get("test123")
    assert retrieved.title == "Updated Title"


def test_metadata_cache_search(tmp_path: Path):
    """测试元数据缓存搜索"""
    cache_path = tmp_path / "test_search.db"
    cache = MetadataCache(str(cache_path))

    # 添加多个元数据
    for i in range(5):
        metadata = DocumentMetadata(
            file_hash=f"hash{i}",
            zotero_key=f"KEY{i:03d}",
            title=f"Paper {i}",
            year=2020 + i,
        )
        cache.set(metadata)

    # 搜索测试
    results = cache.search(title_pattern="Paper 2")
    assert len(results) == 1
    assert results[0].title == "Paper 2"

    results = cache.search(year=2022)
    assert len(results) >= 1


def test_metadata_cache_stats(tmp_path: Path):
    """测试缓存统计"""
    cache_path = tmp_path / "test_stats.db"
    cache = MetadataCache(str(cache_path))

    # 添加一些数据
    for i in range(3):
        metadata = DocumentMetadata(
            file_hash=f"hash{i}",
            zotero_key=f"KEY{i:03d}",
            title=f"Paper {i}",
        )
        cache.set(metadata)

    stats = cache.get_stats()
    assert "total_count" in stats
    assert stats["total_count"] == 3


def test_metadata_cache_clear(tmp_path: Path):
    """测试缓存清空"""
    cache_path = tmp_path / "test_clear.db"
    cache = MetadataCache(str(cache_path))

    # 添加一些数据
    for i in range(3):
        metadata = DocumentMetadata(
            file_hash=f"hash{i}",
            zotero_key=f"KEY{i:03d}",
            title=f"Paper {i}",
        )
        cache.set(metadata)

    # 清空缓存
    deleted = cache.clear()
    assert deleted == 3

    stats = cache.get_stats()
    assert stats["total_count"] == 0


def test_zotero_reader():
    """测试 Zotero 读取器基础功能"""
    # 注意：这个测试需要实际的 Zotero 数据库
    # 在 CI/CD 环境中可能跳过

    reader = ZoteroReader(
        database_path="dummy.db",
        cache_enabled=False
    )

    # 测试统计信息
    stats = reader.get_cache_stats()
    assert stats["enabled"] is False


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
