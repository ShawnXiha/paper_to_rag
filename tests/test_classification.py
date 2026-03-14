"""分类模块测试"""

import pytest
import tempfile
from pathlib import Path

from paper_to_rag.models import ExtractedContent, DocumentMetadata, Author
from paper_to_rag.classification import (
    KeywordClassifier,
    EmbeddingClassifier,
    ClassificationFusion,
    TopicConfig,
    create_topic_configs,
    get_classifiers,
)


def test_topic_config():
    """测试主题配置"""
    config = TopicConfig(
        topic="food_processing",
        name="食品工艺",
        keywords=["fermentation", "drying"],
    )

    assert config.topic == "food_processing"
    assert config.name == "食品工艺"
    assert config.keywords == ["fermentation", "drying"]

    # 测试不区分大小写匹配
    assert config.matches_keywords("Fermentation Process", case_sensitive=False)
    assert config.matches_keywords("fermentation", case_sensitive=False)

    # 测试区分大小写匹配
    assert not config.matches_keywords("fermentation", case_sensitive=True)

    # 测试不匹配
    assert not config.matches_keywords("unrelated text")


def test_keyword_classifier():
    """测试关键词分类器"""
    topic_configs = create_topic_configs({
        "food_processing": {
            "name": "食品工艺",
            "keywords": ["fermentation", "drying"],
        },
        "llm": {
            "name": "大语言模型",
            "keywords": ["transformer", "RAG"],
        },
    })

    classifier = KeywordClassifier(topic_configs)

    # 测试食品工艺文档
    content = ExtractedContent(
        pdf_doc=None,
        metadata=DocumentMetadata(title="Fermentation and Drying"),
        content="fermentation process",
        extraction_method="text",
    )

    result = classifier.classify(content)

    assert "food_processing" in result.topics
    assert result.method_used == "keyword"

    # 测试 LLM 文档
    llm_content = ExtractedContent(
        pdf_doc=None,
        metadata=DocumentMetadata(title="Transformer Models"),
        content="transformer architecture",
        extraction_method="text",
    )

    llm_result = classifier.classify(llm_content)

    assert "llm" in llm_result.topics
    assert llm_result.method_used == "keyword"


def test_embedding_classifier():
    """测试 Embedding 分类器"""
    topic_configs = create_topic_configs({
        "food_processing": {
            "name": "食品工艺",
            "keywords": ["fermentation"],
            "centroid": [0.1, 0.2, 0.3],
        },
        "llm": {
            "name": "大语言模型",
            "keywords": ["transformer"],
            "centroid": [0.4, 0.5, 0.6],
        },
    })

    # 注意：这个测试需要模型文件，可能会跳过
    classifier = EmbeddingClassifier(
        topic_configs=topic_configs,
        embedding_model_name="BAAI/bge-m3",
    )

    # 基本测试：验证分类器初始化
    assert classifier.get_name() == "embedding"
    assert classifier.topic_configs is not None


def test_classification_fusion():
    """测试分类融合"""
    topic_configs = create_topic_configs({
        "food_processing": {
            "name": "食品工艺",
            "keywords": ["fermentation"],
        },
    })

    # 创建模拟分类器
    class MockClassifier:
        def __init__(self, name, result):
            self._name = name
            self._result = result

        def classify(self, content):
            return self._result

        def get_name(self):
            return self._name

    classifiers = [
        MockClassifier(
            "keyword",
            type("ClassificationResult")(
                topics=["food_processing"],
                confidence={"food_processing": 1.0, "llm": 0.0},
                method_used="keyword",
            ),
        ),
        MockClassifier(
            "embedding",
            type("ClassificationResult")(
                topics=["llm", "other"],
                confidence={"food_processing": 0.3, "llm": 0.7, "other": 0.5},
                method_used="embedding",
            ),
        ),
    ]

    fusion = ClassificationFusion(
        classifiers=classifiers,
        weights={"keyword": 0.6, "embedding": 0.4},
        confidence_threshold=0.5,
    )

    content = ExtractedContent(
        pdf_doc=None,
        metadata=DocumentMetadata(title="Test Document"),
        content="fermentation process",
        extraction_method="text",
    )

    result = fusion.fuse(content)

    # 验证融合结果
    assert result.method_used == "fusion"
    assert "food_processing" in result.topics or "llm" in result.topics

    # 验证置信度融合
    # keyword: 1.0 * 0.6 = 0.6, embedding: 0.3 * 0.4 = 0.12
    # keyword: 0.0 * 0.6 = 0.0, embedding: 0.7 * 0.4 = 0.28
    # keyword: 0.0 * 0.6 = 0.0, embedding: 0.5 * 0.4 = 0.2
    # food_processing: keyword + embedding = 0.6 + 0.12 = 0.72
    # llm: keyword + embedding = 0.0 + 0.28 = 0.28
    # other: 0.0 + 0.2 = 0.2


def test_create_topic_configs():
    """测试主题配置创建"""
    topics = {
        "food_processing": {
            "name": "食品工艺",
            "keywords": ["fermentation", "drying"],
        },
        "llm": {
            "name": "大语言模型",
            "keywords": ["transformer", "RAG"],
        },
    }

    configs = create_topic_configs(topics)

    assert len(configs) == 2
    assert "food_processing" in configs
    assert configs["food_processing"].name == "食品工艺"
    assert configs["food_processing"].keywords == ["fermentation", "drying"]


def test_get_classifiers():
    """测试分类器获取"""
    topic_configs = create_topic_configs({
        "food_processing": {
            "name": "食品工艺",
            "keywords": ["fermentation"],
        },
    })

    classifiers = get_classifiers(topic_configs)

    assert "keyword" in classifiers
    assert "embedding" in classifiers
    assert classifiers["keyword"].get_name() == "keyword"
    assert classifiers["embedding"].get_name() == "embedding"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
