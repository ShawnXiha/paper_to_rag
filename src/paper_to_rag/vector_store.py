"""
向量库适配器模块

支持多种向量数据库的统一接口
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Optional, Any
from dataclasses import dataclass

from paper_to_rag.models import (
    ChunkMetadata,
    TextChunk,
)
from paper_to_rag.logger import get_logger

logger = get_logger(__name__)


@dataclass
class SearchResult:
    """搜索结果"""
    chunk_id: str
    content: str
    metadata: Dict[str, Any]
    score: float


class VectorStore(ABC):
    """
    向量库抽象接口

    所有向量库应实现此接口
    """

    @abstractmethod
    def create_collection(
        self, name: str, vector_size: int, distance: str = "Cosine"
    ) -> bool:
        """
        创建集合

        Args:
            name: 集合名称
            vector_size: 向量维度
            distance: 距离度量 (Cosine, Euclid, Dot)

        Returns:
            bool: 是否成功
        """
        pass

    @abstractmethod
    def insert(
        self, collection: str, chunks: List[ChunkMetadata]
    ) -> bool:
        """
        批量插入数据

        Args:
            collection: 集合名称
            chunks: 分块元数据列表

        Returns:
            bool: 是否成功
        """
        pass

    @abstractmethod
    def search(
        self,
        collection: str,
        query_vector: List[float],
        limit: int = 10,
        filters: Optional[Dict[str, Any]] = None,
    ) -> List[SearchResult]:
        """
        搜索相似向量

        Args:
            collection: 集合名称
            query_vector: 查询向量
            limit: 返回结果数量
            filters: 元数据过滤条件

        Returns:
            List[SearchResult]: 搜索结果列表
        """
        pass

    @abstractmethod
    def delete_collection(self, collection: str) -> bool:
        """
        删除集合

        Args:
            collection: 集合名称

        Returns:
            bool: 是否成功
        """
        pass

    @abstractmethod
    def collection_exists(self, collection: str) -> bool:
        """
        检查集合是否存在

        Args:
            collection: 集合名称

        Returns:
            bool: 是否存在
        """
        pass

    @abstractmethod
    def get_collection_info(self, collection: str) -> Optional[Dict[str, Any]]:
        """
        获取集合信息

        Args:
            collection: 集合名称

        Returns:
            Optional[Dict[str, Any]]: 集合信息
        """
        pass

    @abstractmethod
    def get_name(self) -> str:
        """
        获取向量库名称

        Returns:
            str: 向量库名称
        """
        pass


class QdrantVectorStore(VectorStore):
    """
    Qdrant 向量库适配器
    """

    def __init__(
        self,
        url: str = "http://localhost:6333",
        timeout: int = 60,
    ):
        """
        初始化 Qdrant 向量库

        Args:
            url: Qdrant 服务 URL
            timeout: 请求超时（秒）
        """
        self.url = url
        self.timeout = timeout
        self._client = None
        self._connect()

    def _connect(self) -> None:
        """连接 Qdrant"""
        try:
            from qdrant_client import QdrantClient
            self._client = QdrantClient(url=self.url, timeout=self.timeout)
            logger.info(f"Qdrant 客户端已连接: {self.url}")
        except ImportError:
            logger.error("qdrant-client 未安装")
            self._client = None

    def create_collection(
        self, name: str, vector_size: int, distance: str = "Cosine"
    ) -> bool:
        """创建集合"""
        if self._client is None:
            logger.error("Qdrant 客户端未初始化")
            return False

        try:
            from qdrant_client.models import Distance, VectorParams, OptimizersConfig, ScalarType

            self._client.create_collection(
                collection_name=name,
                vectors_config=VectorParams(
                    size=vector_size,
                    distance=Distance.COSINE if distance == "Cosine" else Distance.EUCLID,
                ),
                optimizers_config=OptimizersConfig(
                    indexing=ScalarType(params="m", val=0.2),
                ),
            )
            logger.info(f"Qdrant 集合已创建: {name}")
            return True
        except Exception as e:
            logger.error(f"创建 Qdrant 集合失败: {e}")
            return False

    def insert(
        self, collection: str, chunks: List[ChunkMetadata]
    ) -> bool:
        """批量插入数据"""
        if self._client is None:
            return False

        try:
            from qdrant_client.models import PointStruct

            points = []
            for chunk in chunks:
                points.append(
                    PointStruct(
                        id=chunk.chunk_id,
                        vector=chunk.vector,
                        payload={
                            "source_path": chunk.source_path,
                            "file_hash": chunk.file_hash,
                            "zotero_key": chunk.zotero_key,
                            "title": chunk.title,
                            "authors": chunk.authors,
                            "year": chunk.year,
                            "doi": chunk.doi,
                            "chunk_id": chunk.chunk_id,
                            "chunk_index": chunk.chunk_index,
                            "page_range": chunk.page_range,
                            "topics": chunk.topics,
                            "confidence": chunk.confidence,
                            "extraction_method": chunk.extraction_method,
                        },
                    )
                )

            # 批量插入（每次最多 100 条）
            batch_size = 100
            for i in range(0, len(points), batch_size):
                batch = points[i : i + batch_size]
                operation_info = self._client.upsert(
                    collection_name=collection,
                    points=batch,
                )
                logger.debug(f"插入批次: {operation_info}")

            logger.info(f"Qdrant 插入完成: {collection}, {len(points)} 条数据")
            return True
        except Exception as e:
            logger.error(f"Qdrant 插入失败: {e}")
            return False

    def search(
        self,
        collection: str,
        query_vector: List[float],
        limit: int = 10,
        filters: Optional[Dict[str, Any]] = None,
    ) -> List[SearchResult]:
        """搜索相似向量"""
        if self._client is None:
            return []

        try:
            from qdrant_client.models import Filter, FieldCondition, MatchValue

            # 构建过滤条件
            qdrant_filters = None
            if filters:
                conditions = []
                for key, value in filters.items():
                    conditions.append(
                        FieldCondition(
                            key=key,
                            match=MatchValue(value=value),
                        )
                    )
                qdrant_filters = Filter(must=conditions)

            # 执行搜索
            search_result = self._client.search(
                collection_name=collection,
                query_vector=query_vector,
                limit=limit,
                query_filter=qdrant_filters,
            )

            results = []
            for hit in search_result:
                results.append(
                    SearchResult(
                        chunk_id=hit.id,
                        content=hit.payload.get("content", ""),
                        metadata=hit.payload,
                        score=hit.score,
                    )
                )

            return results
        except Exception as e:
            logger.error(f"Qdrant 搜索失败: {e}")
            return []

    def delete_collection(self, collection: str) -> bool:
        """删除集合"""
        if self._client is None:
            return False

        try:
            self._client.delete_collection(collection_name=collection)
            logger.info(f"Qdrant 集合已删除: {collection}")
            return True
        except Exception as e:
            logger.error(f"删除 Qdrant 集合失败: {e}")
            return False

    def collection_exists(self, collection: str) -> bool:
        """检查集合是否存在"""
        if self._client is None:
            return False

        try:
            collections = self._client.get_collections()
            for coll in collections.collections:
                if coll.name == collection:
                    return True
            return False
        except Exception as e:
            logger.error(f"检查集合存在失败: {e}")
            return False

    def get_collection_info(self, collection: str) -> Optional[Dict[str, Any]]:
        """获取集合信息"""
        if self._client is None:
            return None

        try:
            info = self._client.get_collection(collection_name=collection)
            return {
                "name": info.config.params.vectors.size,
                "points_count": info.points_count,
                "status": info.status,
            }
        except Exception as e:
            logger.error(f"获取集合信息失败: {e}")
            return None

    def get_name(self) -> str:
        """获取向量库名称"""
        return "qdrant"


def get_vector_store(
    store_type: str = "qdrant",
    **kwargs,
) -> Optional[VectorStore]:
    """
    获取向量库实例

    Args:
        store_type: 向量库类型 (qdrant, chroma, faiss)
        **kwargs: 向量库特定参数

    Returns:
        Optional[VectorStore]: 向量库实例
    """
    stores = {
        "qdrant": QdrantVectorStore,
    }

    store_class = stores.get(store_type)
    if store_class:
        return store_class(**kwargs)

    logger.warning(f"未知的向量库类型: {store_type}")
    return None
