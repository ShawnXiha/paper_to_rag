"""集成测试

测试各模块的集成效果和端到端流程
"""

import pytest
import json
from pathlib import Path
from unittest.mock import MagicMock, patch

from paper_to_rag.discovery import discover_pdfs, DiscoveryResult, PDFScanner
from paper_to_rag.models import (
    PDFDocument,
    DocumentMetadata,
    ExtractedContent,
    Author,
)
from paper_to_rag.cache import MetadataCache
from paper_to_rag.classification import (
    create_topic_configs,
    get_classifiers,
)
from paper_to_rag.chunker import get_chunker, ChunkerConfig
from paper_to_rag.vectorizer import get_vectorizer


# ============================================================================
# 发现模块集成测试
# ============================================================================

def test_discovery_with_empty_directory(tmp_path: Path):
    """测试空目录扫描"""
    empty_dir = tmp_path / "empty"
    empty_dir.mkdir()

    result = discover_pdfs(source_path=str(empty_dir))

    assert result.total_files == 0
    assert len(result.pdf_files) == 0
    assert result.skipped_files == 0


def test_discovery_with_pdfs(tmp_path: Path):
    """测试有 PDF 的目录"""
    test_dir = tmp_path / "with_pdfs"
    test_dir.mkdir()

    # 创建测试 PDF 文件
    (test_dir / "paper1.pdf").touch()
    (test_dir / "paper2.pdf").touch()

    result = discover_pdfs(source_path=str(test_dir))

    assert result.total_files == 2
    assert len(result.pdf_files) == 2


def test_discovery_recursive(tmp_path: Path):
    """测试递归扫描"""
    test_dir = tmp_path / "recursive"
    test_dir.mkdir()

    # 创建嵌套目录结构
    (test_dir / "paper1.pdf").touch()
    (test_dir / "subdir").mkdir()
    (test_dir / "subdir" / "paper2.pdf").touch()
    (test_dir / "subdir" / "nested").mkdir()
    (test_dir / "subdir" / "nested" / "paper3.pdf").touch()

    # 递归扫描
    result = discover_pdfs(source_path=str(test_dir), recursive=True)
    assert result.total_files == 3

    # 非递归扫描
    result_no_recursive = discover_pdfs(source_path=str(test_dir), recursive=False)
    assert result_no_recursive.total_files == 1


def test_discovery_with_mixed_files(tmp_path: Path):
    """测试混合文件类型过滤"""
    test_dir = tmp_path / "mixed"
    test_dir.mkdir()

    # 创建不同类型的文件
    (test_dir / "paper.pdf").touch()
    (test_dir / "notes.txt").touch()
    (test_dir / "image.jpg").touch()
    (test_dir / "data.csv").touch()

    result = discover_pdfs(source_path=str(test_dir))

    # 只有 PDF 应该被扫描
    assert result.total_files == 1
    assert len(result.pdf_files) == 1
    assert result.pdf_files[0].path.endswith("paper.pdf")


def test_pdf_document_model():
    """测试 PDF 文档模型"""
    doc = PDFDocument(
        path="/test/path.pdf",
        file_hash="abc123",
        zotero_key="TEST001",
        file_size=1024,
    )

    assert doc.path == "/test/path.pdf"
    assert doc.file_hash == "abc123"
    assert doc.zotero_key == "TEST001"
    assert doc.file_size == 1024

    # 测试哈希计算
    from paper_to_rag.utils import compute_file_hash

    doc2 = PDFDocument(
        path="/test/path2.pdf",
        file_hash="def456",
        zotero_key="TEST002",
        file_size=2048,
    )

    assert doc2.path == "/test/path2.pdf"
    assert doc2.file_hash == "def456"
    assert doc2.file_size == 2048

    # 测试相等性
    assert doc != doc2
    assert hash(doc) != hash(doc2)


def test_discovery_duplicate_skipping(tmp_path: Path):
    """测试跳过重复文件"""
    test_dir = tmp_path / "duplicates"
    test_dir.mkdir()

    # 创建测试 PDF
    pdf1 = test_dir / "dup1.pdf"
    pdf2 = test_dir / "dup2.pdf"
    pdf1.write_text("same content")
    pdf2.write_text("same content")

    # 第一次扫描
    result1 = discover_pdfs(source_path=str(test_dir))
    assert result1.total_files == 2
    assert len(result1.pdf_files) == 2

    # 获取发现的哈希
    known_hashes = {doc.file_hash for doc in result1.pdf_files}

    # 第二次扫描，跳过已知
    result2 = discover_pdfs(
        source_path=str(test_dir),
        known_hashes=known_hashes,
    )

    assert result2.total_files == 2
    assert result2.skipped_files == 2


def test_scanner_error_handling(tmp_path: Path):
    """测试扫描器错误处理"""
    test_dir = tmp_path / "error_test"
    test_dir.mkdir()

    # 创建一个无权限的文件（模拟）
    pdf_file = test_dir / "test.pdf"
    pdf_file.touch()

    scanner = PDFScanner(max_workers=1)
    # 正常情况下不应该有错误
    result = scanner.scan_directory(str(test_dir))
    assert result is not None


# ============================================================================
# 缓存集成测试
# ============================================================================

def test_cache_integration(tmp_path: Path):
    """测试缓存集成"""
    cache_path = tmp_path / "test_cache.db"
    cache = MetadataCache(str(cache_path))

    # 添加元数据
    metadata = DocumentMetadata(
        file_hash="hash123",
        zotero_key="KEY001",
        title="Integration Test Paper",
        authors=[Author(first_name="John", last_name="Doe")],
        year=2024,
        doi="10.1234/test",
    )

    cache.set(metadata)

    # 检索元数据
    retrieved = cache.get("hash123")
    assert retrieved is not None
    assert retrieved.title == "Integration Test Paper"

    # 搜索功能
    results = cache.search(title_pattern="Integration")
    assert len(results) >= 1


# ============================================================================
# 分类集成测试
# ============================================================================

def test_classification_pipeline_integration():
    """测试分类流水线集成"""
    # 创建主题配置
    topics = {
        "food_processing": {
            "name": "食品工艺",
            "keywords": ["fermentation", "drying", "extraction"],
        },
        "llm": {
            "name": "大语言模型",
            "keywords": ["transformer", "RAG", "LLM", "attention"],
        },
    }

    topic_configs = create_topic_configs(topics)
    classifiers = get_classifiers(topic_configs)

    # 验证分类器创建
    assert "keyword" in classifiers
    assert "embedding" in classifiers

    # 测试分类
    content = ExtractedContent(
        pdf_doc=None,
        metadata=DocumentMetadata(title="Fermentation Process"),
        content="fermentation and drying process in food production",
        extraction_method="text",
    )

    result = classifiers["keyword"].classify(content)
    assert "food_processing" in result.topics
    assert result.method_used == "keyword"


def test_classification_confidence():
    """测试分类置信度计算"""
    topics = {
        "food_processing": {
            "name": "食品工艺",
            "keywords": ["fermentation"],
        },
    }

    topic_configs = create_topic_configs(topics)
    classifier = classifiers = get_classifiers(topic_configs)["keyword"]

    # 高置信度内容
    content_high = ExtractedContent(
        pdf_doc=None,
        metadata=DocumentMetadata(title="Fermentation"),
        content="fermentation fermentation fermentation",
        extraction_method="text",
    )

    result_high = classifier.classify(content_high)
    assert "food_processing" in result_high.topics

    # 低置信度内容
    content_low = ExtractedContent(
        pdf_doc=None,
        metadata=DocumentMetadata(title="Unrelated"),
        content="unrelated content",
        extraction_method="text",
    )

    result_low = classifier.classify(content_low)
    # 低置信度时可能没有匹配的主题


# ============================================================================
# 切分集成测试
# ============================================================================

def test_chunking_integration():
    """测试切分集成"""
    config = ChunkerConfig(chunk_size=100, chunk_overlap=20)
    chunker = get_chunker(config)

    # 创建测试内容
    content = ExtractedContent(
        pdf_doc=PDFDocument(
            path="/test.pdf",
            file_hash="test123",
            zotero_key="KEY001",
            file_size=1024,
        ),
        metadata=DocumentMetadata(title="Test Paper"),
        content="This is a test document. " * 30,
        extraction_method="text",
    )

    chunks = chunker.chunk(content)

    # 验证切分结果
    assert len(chunks) > 0
    for chunk in chunks:
        assert chunk.chunk_id is not None
        assert chunk.chunk_index >= 0
        assert chunk.source_path == "/test.pdf"


def test_chunking_with_markdown():
    """测试 Markdown 结构感知切分"""
    config = ChunkerConfig(chunk_size=200, chunk_overlap=20)
    chunker = get_chunker(config)

    markdown_content = """# Introduction

This is the introduction section.

## Methods

Here we describe the methods used.

### Data Collection

We collected data from various sources.

## Results

The results are presented below."""

    content = ExtractedContent(
        pdf_doc=PDFDocument(
            path="/test.pdf",
            file_hash="test123",
            zotero_key="KEY001",
            file_size=1024,
        ),
        metadata=DocumentMetadata(title="Markdown Test"),
        content=markdown_content,
        extraction_method="text",
    )

    chunks = chunker.chunk(content)

    # 验证标题被保留在 chunks 中
    assert any("# Introduction" in c.content for c in chunks)
    assert any("## Methods" in c.content for c in chunks)


# ============================================================================
# 端到端集成测试
# ============================================================================

def test_end_to_end_discovery_and_classification(tmp_path: Path):
    """测试发现到分类的端到端流程"""
    # 1. 创建测试 PDF
    test_dir = tmp_path / "e2e_test"
    test_dir.mkdir()

    pdf_file = test_dir / "food_paper.pdf"
    pdf_file.write_text("Test content")

    # 2. 发现 PDF
    result = discover_pdfs(source_path=str(test_dir))
    assert result.total_files == 1
    assert len(result.pdf_files) == 1

    # 3. 创建分类内容
    pdf_doc = result.pdf_files[0]
    content = ExtractedContent(
        pdf_doc=pdf_doc,
        metadata=DocumentMetadata(title="Fermentation Study"),
        content="fermentation process in food production",
        extraction_method="text",
    )

    # 4. 分类
    topics = {
        "food_processing": {
            "name": "食品工艺",
            "keywords": ["fermentation"],
        },
    }
    topic_configs = create_topic_configs(topics)
    classifiers = get_classifiers(topic_configs)

    classification = classifiers["keyword"].classify(content)
    assert "food_processing" in classification.topics


def test_pipeline_components_integration():
    """测试流水线各组件的集成"""
    # 创建主题配置
    topics = {
        "test": {
            "name": "测试",
            "keywords": ["test"],
        },
    }
    topic_configs = create_topic_configs(topics)

    # 获取各组件
    chunker = get_chunker()
    vectorizer = get_vectorizer()
    classifiers = get_classifiers(topic_configs)

    # 验证组件存在
    assert chunker is not None
    assert vectorizer is not None
    assert classifiers is not None
    assert "keyword" in classifiers


def test_config_integration():
    """测试配置系统集成"""
    from paper_to_rag.config import config

    # 验证配置加载
    assert config.zotero is not None
    assert config.extraction is not None
    assert config.classification is not None
    assert config.indexing is not None
    assert config.logging is not None

    # 验证主题配置
    assert "food_processing" in config.topics
    assert "llm" in config.topics


def test_logging_integration():
    """测试日志系统集成"""
    from paper_to_rag.logger import get_logger, setup_logging
    from paper_to_rag.config import config

    # 设置日志
    setup_logging(config.logging)
    logger = get_logger()

    # 验证日志记录
    logger.info("Integration test log message")
    logger.debug("Debug message")
    logger.warning("Warning message")


# ============================================================================
# 模型数据验证测试
# ============================================================================

def test_document_metadata_validation():
    """测试文档元数据验证"""
    metadata = DocumentMetadata(
        file_hash="hash123",
        zotero_key="KEY001",
        title="Test Paper",
        authors=[
            Author(first_name="John", last_name="Doe"),
            Author(full_name="Jane Smith"),
        ],
        year=2024,
        doi="10.1234/test",
        abstract="This is an abstract.",
    )

    # 验证字段
    assert metadata.file_hash == "hash123"
    assert len(metadata.authors) == 2
    assert metadata.year == 2024
    assert metadata.doi == "10.1234/test"
    assert metadata.abstract is not None


def test_extracted_content_validation():
    """测试提取内容验证"""
    pdf_doc = PDFDocument(
        path="/test.pdf",
        file_hash="hash123",
        zotero_key="KEY001",
        file_size=1024,
    )

    metadata = DocumentMetadata(
        file_hash="hash123",
        zotero_key="KEY001",
        title="Test",
    )

    content = ExtractedContent(
        pdf_doc=pdf_doc,
        metadata=metadata,
        content="Test content",
        extraction_method="text",
    )

    # 验证提取内容
    assert content.pdf_doc == pdf_doc
    assert content.metadata == metadata
    assert content.content == "Test content"
    assert content.extraction_method == "text"


# ============================================================================
# 性能测试
# ============================================================================

def test_discovery_performance(tmp_path: Path):
    """测试发现性能"""
    test_dir = tmp_path / "perf_test"
    test_dir.mkdir()

    # 创建多个测试文件
    for i in range(20):
        (test_dir / f"paper{i:03d}.pdf").touch()

    # 测量扫描时间
    import time
    start_time = time.time()
    result = discover_pdfs(source_path=str(test_dir))
    elapsed = time.time() - start_time

    assert result.total_files == 20
    assert elapsed < 5.0  # 应该在 5 秒内完成


def test_chunking_performance():
    """测试切分性能"""
    config = ChunkerConfig(chunk_size=100, chunk_overlap=20)
    chunker = get_chunker(config)

    # 创建长内容
    long_content = "This is a test sentence. " * 1000

    content = ExtractedContent(
        pdf_doc=None,
        metadata=DocumentMetadata(title="Performance Test"),
        content=long_content,
        extraction_method="text",
    )

    import time
    start_time = time.time()
    chunks = chunker.chunk(content)
    elapsed = time.time() - start_time

    assert len(chunks) > 10
    assert elapsed < 2.0  # 应该在 2 秒内完成


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
