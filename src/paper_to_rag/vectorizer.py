"""
向量化器模块

使用 embedding 模型将文本转换为向量
"""

from typing import List, Optional, Dict
from dataclasses import dataclass
from pathlib import Path
import hashlib
import pickle

from paper_to_rag.models import ChunkMetadata
from paper_to_rag.logger import get_logger

logger = get_logger(__name__)


@dataclass
class VectorizerConfig:
    """向量化器配置"""
    model_name: str = "BAAI/bge-m3"
    device: str = "cpu"  # "cpu" 或 "cuda"
    batch_size: int = 32
    cache_enabled: bool = True
    cache_dir: str = "data/cache/embeddings"
    normalize: bool = True


class EmbeddingVectorizer:
    """
    Embedding 向量化器

    使用 sentence-transformers 的 bge-m3 模型
    """

    def __init__(self, config: VectorizerConfig = None):
        """
        初始化向量化器

        Args:
            config: 向量化器配置
        """
        self.config = config or VectorizerConfig()
        self._model = None
        self._load_model()
        self._ensure_cache_dir()

    def _load_model(self) -> None:
        """加载 embedding 模型"""
        try:
            from sentence_transformers import SentenceTransformer
            self._model = SentenceTransformer(
                self.config.model_name,
                device=self.config.device,
            )
            logger.info(f"Embedding 模型已加载: {self.config.model_name}")
        except ImportError:
            logger.error("sentence-transformers 未安装")
            self._model = None

    def _ensure_cache_dir(self) -> None:
        """确保缓存目录存在"""
        cache_dir = Path(self.config.cache_dir).expanduser()
        cache_dir.mkdir(parents=True, exist_ok=True)

    def _get_cache_key(self, text: str) -> str:
        """
        获取缓存键

        Args:
            text: 输入文本

        Returns:
            str: MD5 哈希
        """
        return hashlib.md5(text.encode()).hexdigest()

    def _get_cache_file(self, cache_key: str) -> Path:
        """
        获取缓存文件路径

        Args:
            cache_key: 缓存键

        Returns:
            Path: 缓存文件路径
        """
        cache_dir = Path(self.config.cache_dir).expanduser()
        return cache_dir / f"{cache_key}.pkl"

    def embed(
        self, text: str, use_cache: bool = True
    ) -> Optional[List[float]]:
        """
        获取文本的嵌入向量

        Args:
            text: 输入文本
            use_cache: 是否使用缓存

        Returns:
            Optional[List[float]]: 嵌入向量
        """
        if self._model is None:
            logger.error("Embedding 模型未加载")
            return None

        # 检查缓存
        cache_key = self._get_cache_key(text)
        if use_cache and self.config.cache_enabled:
            cache_file = self._get_cache_file(cache_key)
            if cache_file.exists():
                with open(cache_file, "rb") as f:
                    embedding = pickle.load(f)
                logger.debug(f"使用缓存: {cache_key}")
                return embedding

        try:
            # 计算 embedding
            embedding = self._model.encode(
                text,
                normalize_embeddings=self.config.normalize,
                show_progress_bar=False,
                batch_size=self.config.batch_size,
            )

            # 保存缓存
            if use_cache and self.config.cache_enabled:
                cache_file = self._get_cache_file(cache_key)
                with open(cache_file, "wb") as f:
                    pickle.dump(embedding, f)

            logger.debug(f"文本长度: {len(text)}, Embedding 维度: {len(embedding)}")
            return embedding.tolist()
        except Exception as e:
            logger.error(f"Embedding 计算失败: {e}")
            return None

    def embed_batch(
        self, texts: List[str], use_cache: bool = True
    ) -> List[List[float]]:
        """
        批量获取嵌入向量

        Args:
            texts: 输入文本列表
            use_cache: 是否使用缓存

        Returns:
            List[List[float]]: 嵌入向量列表
        """
        if self._model is None:
            return [[] for _ in texts]

        embeddings = []
        for text in texts:
            embedding = self.embed(text, use_cache=use_cache)
            if embedding:
                embeddings.append(embedding)
            else:
                embeddings.append([])

        return embeddings

    def embed_chunks(
        self, chunks: List[ChunkMetadata], use_cache: bool = True
    ) -> List[ChunkMetadata]:
        """
        向量化多个 chunk

        Args:
            chunks: chunk 元数据列表
            use_cache: 是否使用缓存

        Returns:
            List[ChunkMetadata]: 添加向量后的 chunk 列表
        """
        # 提取文本内容
        texts = [chunk["content"] for chunk in chunks]

        # 批量计算 embedding
        embeddings = self.embed_batch(texts, use_cache=use_cache)

        # 将 embedding 添加到 chunk 元数据
        vectorized_chunks = []
        for chunk, embedding in zip(chunks, embeddings):
            if embedding:
                vectorized_chunks.append(
                    {
                        **chunk,
                        "vector": embedding,
                    }
                )
            else:
                logger.warning(f"Chunk {chunk.get('chunk_id')} 向量化失败，跳过")

        logger.info(f"向量化完成: {len(vectorized_chunks)}/{len(chunks)} 成功")
        return vectorized_chunks

    def clear_cache(self, older_than_days: Optional[int] = None) -> int:
        """
        清空缓存

        Args:
            older_than_days: 清空 N 天前的缓存

        Returns:
            int: 清空的文件数
        """
        try:
            cache_dir = Path(self.config.cache_dir).expanduser()
            import time

            if older_than_days:
                cutoff_time = time.time() - (older_than_days * 86400)
                deleted = 0
                for cache_file in cache_dir.glob("*.pkl"):
                    if cache_file.stat().st_mtime < cutoff_time:
                        cache_file.unlink()
                        deleted += 1
                logger.info(f"清空了 {deleted} 个缓存文件")
                return deleted
            else:
                # 全部清空
                deleted = 0
                for cache_file in cache_dir.glob("*.pkl"):
                    cache_file.unlink()
                    deleted += 1
                logger.info(f"清空了 {deleted} 个缓存文件")
                return deleted
        except Exception as e:
            logger.error(f"清空缓存失败: {e}")
            return 0

    def get_cache_stats(self) -> Dict[str, any]:
        """
        获取缓存统计信息

        Returns:
            Dict[str, any]: 统计信息
        """
        cache_dir = Path(self.config.cache_dir).expanduser()
        if not cache_dir.exists():
            return {"error": "缓存目录不存在"}

        import os
        files = list(cache_dir.glob("*.pkl"))
        total_size = sum(f.stat().st_size for f in files)

        return {
            "enabled": self.config.cache_enabled,
            "cache_dir": str(cache_dir),
            "cache_count": len(files),
            "total_size_mb": total_size / 1024 / 1024,
        }


def get_vectorizer(config: VectorizerConfig = None) -> EmbeddingVectorizer:
    """
    获取向量化器实例

    Args:
        config: 向量化器配置

    Returns:
        EmbeddingVectorizer: 向量化器实例
    """
    return EmbeddingVectorizer(config=config)
