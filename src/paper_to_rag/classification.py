"""
分类模块

实现多标签分类：关键词匹配、Embedding 相似度、LLM 零样分类
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Set, Optional
from dataclasses import dataclass
import re

from paper_to_rag.models import (
    DocumentMetadata,
    ClassificationResult,
    ClassifiedDocument,
    ExtractedContent,
)
from paper_to_rag.logger import get_logger

logger = get_logger(__name__)


class Classifier(ABC):
    """
    分类器抽象接口
    """

    @abstractmethod
    def classify(
        self, content: ExtractedContent
    ) -> ClassificationResult:
        """
        分类文档

        Args:
            content: 提取的内容

        Returns:
            ClassificationResult: 分类结果
        """
        pass

    @abstractmethod
    def get_name(self) -> str:
        """
        获取分类器名称

        Returns:
            str: 分类器名称
        """
        pass


@dataclass
class TopicConfig:
    """
    主题配置
    """
    topic: str  # 主题 ID
    name: str  # 主题名称
    keywords: List[str]  # 关键词列表
    centroid: Optional[List[float]] = None  # 主题中心向量

    def matches_keywords(
        self, text: str, case_sensitive: bool = False
    ) -> bool:
        """
        检查文本是否匹配主题关键词

        Args:
            text: 要检查的文本
            case_sensitive: 是否区分大小写

        Returns:
            bool: 是否匹配
        """
        search_text = text if case_sensitive else text.lower()

        for keyword in self.keywords:
            kw = keyword if case_sensitive else keyword.lower()
            if kw in search_text:
                return True

        return False


class KeywordClassifier(Classifier):
    """
    关键词分类器

    基于关键词规则匹配进行分类
    """

    def __init__(self, topic_configs: Dict[str, TopicConfig]):
        """
        初始化关键词分类器

        Args:
            topic_configs: 主题配置字典
        """
        self.topic_configs = topic_configs

    def classify(
        self, content: ExtractedContent
    ) -> ClassificationResult:
        """基于关键词分类"""
        # 使用标题、摘要、关键词进行匹配
        text_to_match = " ".join(
            filter(
                None,
                [
                    content.metadata.title,
                    content.metadata.abstract,
                    " ".join(content.metadata.keywords),
                ],
            )
        )

        matched_topics: Set[str] = set()
        topic_confidences: Dict[str, float] = {}

        for topic_id, config in self.topic_configs.items():
            if config.matches_keywords(text_to_match):
                matched_topics.add(topic_id)
                # 关键词匹配给满分 1.0
                topic_confidences[topic_id] = 1.0

        # 如果没有匹配任何主题，归为 other
        if not matched_topics:
            matched_topics.add("other")
            topic_confidences["other"] = 0.5

        return ClassificationResult(
            topics=list(matched_topics),
            confidence=topic_confidences,
            method_used="keyword",
        )

    def get_name(self) -> str:
        """获取分类器名称"""
        return "keyword"


class EmbeddingClassifier(Classifier):
    """
    Embedding 分类器

    基于文本向量与主题中心向量的相似度进行分类
    """

    def __init__(
        self,
        topic_configs: Dict[str, TopicConfig],
        embedding_model_name: str = "BAAI/bge-m3",
        device: str = "cpu",
    ):
        """
        初始化 Embedding 分类器

        Args:
            topic_configs: 主题配置字典
            embedding_model_name: HuggingFace 模型名称
            device: 设备类型（"cpu" 或 "cuda"）
        """
        self.topic_configs = topic_configs
        self.embedding_model_name = embedding_model_name
        self.device = device
        self._model = None
        self._load_model()

    def _load_model(self) -> None:
        """加载 embedding 模型"""
        try:
            from sentence_transformers import SentenceTransformer
            self._model = SentenceTransformer(
                self.embedding_model_name,
                device=self.device,
            )
            logger.info(f"Embedding 模型已加载: {self.embedding_model_name}")
        except ImportError:
            logger.error("sentence-transformers 未安装")
            self._model = None

    def _get_embedding(self, text: str) -> Optional[List[float]]:
        """
        获取文本的嵌入向量

        Args:
            text: 输入文本

        Returns:
            Optional[List[float]]: 嵌入向量
        """
        if self._model is None:
            return None

        try:
            embedding = self._model.encode(text, normalize_embeddings=True)
            return embedding.tolist()
        except Exception as e:
            logger.error(f"Embedding 计算失败: {e}")
            return None

    def _compute_similarity(
        self, vec1: List[float], vec2: List[float]
    ) -> float:
        """
        计算余弦相似度

        Args:
            vec1: 向量 1
            vec2: 向量 2

        Returns:
            float: 余弦相似度 [0, 1]
        """
        try:
            from sentence_transformers import util
            return util.cos_sim(vec1, vec2)
        except ImportError:
            logger.error("sentence-transformers util 不可用")
            return 0.0

    def classify(
        self, content: ExtractedContent
    ) -> ClassificationResult:
        """基于 Embedding 相似度分类"""
        # 获取文档嵌入
        doc_embedding = self._get_embedding(content.content)
        if doc_embedding is None:
            logger.warning("无法获取文档嵌入，跳过分类")
            return ClassificationResult(
                topics=["uncertain"],
                confidence={"uncertain": 0.0},
                method_used="embedding",
            )

        topic_scores: Dict[str, float] = {}

        # 计算与各主题中心的相似度
        for topic_id, config in self.topic_configs.items():
            if config.centroid:
                similarity = self._compute_similarity(doc_embedding, config.centroid)
                topic_scores[topic_id] = similarity

        # 如果没有中心向量，使用关键词
        if not topic_scores:
            for topic_id, config in self.topic_configs.items():
                if config.matches_keywords(content.content):
                    topic_scores[topic_id] = 0.5

        # 归一化为概率分布（softmax）
        import math
        exp_scores = [math.exp(s) for s in topic_scores.values()]
        sum_exp = sum(exp_scores)
        topic_probs = {
            topic: exp_s / sum_exp if sum_exp > 0 else 0.0
            for topic, exp_s in zip(topic_scores.keys(), exp_scores)
        }

        # 选择置信度 > 阈值的主题
        threshold = 0.3  # 可配置
        selected_topics = [
            topic
            for topic, prob in topic_probs.items()
            if prob > threshold
        ]

        # 如果没有超过阈值的选择全部
        if not selected_topics:
            selected_topics = list(topic_probs.keys())

        return ClassificationResult(
            topics=selected_topics,
            confidence=topic_probs,
            method_used="embedding",
        )

    def get_name(self) -> str:
        """获取分类器名称"""
        return "embedding"


class ClassificationFusion:
    """
    分类结果融合器

    融合多个分类器的结果，产生最终分类
    """

    def __init__(
        self,
        classifiers: List[Classifier],
        weights: Dict[str, float] = None,
        confidence_threshold: float = 0.7,
    ):
        """
        初始化融合器

        Args:
            classifiers: 分类器列表
            weights: 各分类器权重（如 {"keyword": 0.4, "embedding": 0.4}）
            confidence_threshold: 置信度阈值
        """
        self.classifiers = classifiers
        self.weights = weights or {"keyword": 0.5, "embedding": 0.5}
        self.confidence_threshold = confidence_threshold

    def fuse(
        self, content: ExtractedContent
    ) -> ClassificationResult:
        """
        融合多个分类结果

        Args:
            content: 提取的内容

        Returns:
            ClassificationResult: 融合后的分类结果
        """
        # 获取各分类器结果
        results = {}
        for classifier in self.classifiers:
            result = classifier.classify(content)
            results[classifier.get_name()] = result

        # 融合置信度
        final_confidence: Dict[str, float] = {}

        # 获取所有主题集合
        all_topics: Set[str] = set()
        for result in results.values():
            all_topics.update(result.topics)

        for topic in all_topics:
            # 加权平均
            weighted_score = 0.0
            for method, weight in self.weights.items():
                if method in results:
                    topic_conf = results[method].confidence.get(topic, 0.0)
                    weighted_score += topic_conf * weight

            final_confidence[topic] = weighted_score

        # 选择置信度最高的主题
        max_confidence = max(final_confidence.values())
        selected_topics = [
            topic
            for topic, conf in final_confidence.items()
            if conf >= self.confidence_threshold
            or conf == max_confidence
        ]

        # 去重
        selected_topics = list(set(selected_topics))

        return ClassificationResult(
            topics=selected_topics,
            confidence=final_confidence,
            method_used="fusion",
        )


def get_classifiers(
    topic_configs: Dict[str, TopicConfig],
) -> Dict[str, Classifier]:
    """
    获取分类器实例

    Args:
        topic_configs: 主题配置字典

    Returns:
        Dict[str, Classifier]: 分类器字典
    """
    return {
        "keyword": KeywordClassifier(topic_configs),
        "embedding": EmbeddingClassifier(topic_configs),
    }


def create_topic_configs(topics: dict) -> Dict[str, TopicConfig]:
    """
    从配置字典创建主题配置对象

    Args:
        topics: 主题配置字典

    Returns:
        Dict[str, TopicConfig]: 主题配置
    """
    configs = {}
    for topic_id, config in topics.items():
        configs[topic_id] = TopicConfig(
            topic=topic_id,
            name=config["name"],
            keywords=config["keywords"],
            centroid=None,  # 后续需要加载中心向量
        )

    return configs
