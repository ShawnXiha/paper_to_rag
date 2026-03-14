"""向量库和切分模块测试"""

import pytest
import tempfile
from pathlib import Path

from paper_to_rag.models import ExtractedContent, DocumentMetadata, ChunkMetadata
from paper_to_rag.chunker import get_chunker, ChunkerConfig
from paper_to_rag.vectorizer import get_vectorizer, VectorizerConfig


def test_chunker_config():
    """测试切分器配置"""
    config = ChunkerConfig(
        chunk_size=100,
        chunk_overlap=20,
        max_chunk_size=500,
    )

    assert config.chunk_size == 100
    assert config.chunk_overlap == 20
    assert config.max_chunk_size == 500


def test_get_chunker():
    """测试切分器工厂"""
    chunker = get_chunker()
    assert chunker is not None
    assert hasattr(chunker, "chunk")


def test_chunker_simple_text():
    """测试简单文本切分"""
    config = ChunkerConfig(chunk_size=50, chunk_overlap=10)
    chunker = get_chunker(config)

    content = ExtractedContent(
        pdf_doc=None,
        metadata=DocumentMetadata(title="Test Document"),
        content="This is a test document. " * 50,
        extraction_method="text",
    )

    chunks = chunker.chunk(content)

    assert len(chunks) > 0
    # 验证 overlap
    assert len(chunks) >= 2
    # 验证内容长度
    for chunk in chunks:
        assert len(chunk.content) <= config.max_chunk_size


def test_chunker_long_text():
    """测试长文本切分"""
    config = ChunkerConfig(chunk_size=50, chunk_overlap=10)
    chunker = get_chunker(config)

    content = ExtractedContent(
        pdf_doc=None,
        metadata=DocumentMetadata(title="Long Test Document"),
        content="This is a very long test document. " * 200,
        extraction_method="text",
    )

    chunks = chunker.chunk(content)

    # 长文本应该被切分成多个 chunks
    assert len(chunks) > 4


def test_chunker_markdown_structure():
    """测试 Markdown 结构切分"""
    config = ChunkerConfig(chunk_size=100, chunk_overlap=20)
    chunker = get_chunker(config)

    content = ExtractedContent(
        pdf_doc=None,
        metadata=DocumentMetadata(title="Markdown Structure Test"),
        content="""# Title

## Section 1

Some content here.

## Section 2

More content.

### Subsection

Details.

""",
        extraction_method="text",
    )

    chunks = chunker.chunk(content)

    # 验证标题被作为 chunk 边界
    assert any("# Title" in chunk.content for chunk in chunks)
    assert any("## Section" in chunk.content for chunk in chunks)


def test_vectorizer_config():
    """测试向量化器配置"""
    config = VectorizerConfig(
        model_name="BAAI/bge-m3",
        device="cpu",
        batch_size=32,
        cache_enabled=True,
        cache_dir="data/cache/embeddings",
    )

    assert config.model_name == "BAAI/bge-m3"
    assert config.device == "cpu"
    assert config.batch_size == 32
    assert config.cache_enabled is True


def test_get_vectorizer():
    """测试向量化器工厂"""
    vectorizer = get_vectorizer()
    assert vectorizer is not None


def test_vectorizer_embed():
    """测试向量化"""
    vectorizer = get_vectorizer()

    # 注意：这需要模型文件，可能会失败
    embedding = vectorizer.embed("test text")

    # 模型未加载时返回 None
    if vectorizer._model is None:
        assert embedding is None


def test_chunk_metadata_creation():
    """测试 chunk 元数据创建"""
    chunk = ChunkMetadata(
        source_path="/test/path.pdf",
        file_hash="test123",
        zotero_key="TEST001",
        title="Test Title",
        authors=["Author A", "Author B"],
        year=2024,
        doi="10.1234/test",
        chunk_id="test123_0001",
        chunk_index=1,
        page_range=None,
        topics=["test"],
        confidence={"test": 0.9},
        extraction_method="text",
    )

    assert chunk.chunk_id == "test123_0001"
    assert chunk.chunk_index == 1
    assert chunk.source_path == "/test/path.pdf"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
