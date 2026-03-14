"""
流水线编排模块

实现完整 PDF 处理流水线，整合所有模块
"""

from typing import List, Optional, Dict
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from concurrent.futures import ThreadPoolExecutor, as_completed
import time

from paper_to_rag.models import (
    PDFDocument,
    ExtractedContent,
    ClassifiedDocument,
    ProcessingState,
    DocumentStatus,
    ProcessingStatus,
)
from paper_to_rag.discovery import discover_pdfs, DiscoveryResult
from paper_to_rag.extractor import get_extractor
from paper_to_rag.classification import (
    get_classifiers,
    ClassificationFusion,
    create_topic_configs,
)
from paper_to_rag.chunker import get_chunker, ChunkerConfig
from paper_to_rag.vectorizer import get_vectorizer, VectorizerConfig
from paper_to_rag.vector_store import get_vector_store
from paper_to_rag.zotero import get_zotero_reader
from paper_to_rag.cache import get_metadata_cache
from paper_to_rag.config import config
from paper_to_rag.logger import get_logger

logger = get_logger(__name__)


class PipelineEventType(str, Enum):
    """流水线事件类型"""
    START = "start"
    DISCOVERY = "discovery"
    METADATA = "metadata"
    EXTRACTION = "extraction"
    CLASSIFICATION = "classification"
    CHUNKING = "chunking"
    VECTORIZATION = "vectorization"
    INDEXING = "indexing"
    COMPLETE = "complete"
    ERROR = "error"


@dataclass
class PipelineEvent:
    """流水线事件"""
    timestamp: datetime
    event_type: PipelineEventType
    file_hash: str
    stage: str
    status: ProcessingStatus
    message: str
    metadata: Dict = field(default_factory=dict)


@dataclass
class PipelineResult:
    """流水线执行结果"""
    total_files: int
    successful: int
    failed: int
    skipped: int
    duration: float
    events: List[PipelineEvent] = field(default_factory=list)


class PipelineOrchestrator:
    """
    流水线编排器

    负责协调各个模块，管理任务队列和状态
    """

    def __init__(
        self,
        max_workers: int = 4,
        chunk_size: int = 512,
        chunk_overlap: int = 50,
    ):
        """
        初始化流水线编排器

        Args:
            max_workers: 最大工作线程数
            chunk_size: chunk 大小
            chunk_overlap: chunk 重叠
        """
        self.max_workers = max_workers
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

        # 初始化各模块
        self.metadata_reader = get_zotero_reader(
            database_path=config.zotero.database_path,
            cache_enabled=True,
        )
        self.metadata_cache = get_metadata_cache()

        # 初始化分类器
        topic_configs = create_topic_configs(config.topics)
        classifiers = get_classifiers(topic_configs)
        self.classifier = ClassificationFusion(
            classifiers=classifiers,
            weights=config.classification.weights,
            confidence_threshold=config.classification.confidence_threshold,
        )

        # 初始化切分器和向量化器
        self.chunker = get_chunker(
            ChunkerConfig(
                chunk_size=self.chunk_size,
                chunk_overlap=self.chunk_overlap,
            )
        )
        self.vectorizer = get_vectorizer(
            VectorizerConfig(
                batch_size=config.indexing.batch_size,
                cache_enabled=True,
            )
        )

        # 初始化向量库
        self.vector_store = get_vector_store(
            store_type=config.indexing.vector_store,
            url=config.indexing.vector_db_path,
        )

        # 状态数据库
        self._init_state_db()

        logger.info("流水线编排器初始化完成")

    def _init_state_db(self) -> None:
        """初始化状态数据库"""
        try:
            import sqlite3
            self._state_db_path = Path("data/processing_state.db").expanduser()
            self._state_db_path.parent.mkdir(parents=True, exist_ok=True)

            conn = sqlite3.connect(self._state_db_path)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS processing_state (
                    file_hash TEXT PRIMARY KEY,
                    stage TEXT,
                    status TEXT,
                    started_at TEXT,
                    completed_at TEXT,
                    error_message TEXT,
                    retry_count INTEGER DEFAULT 0
                )
                """)
            conn.commit()
            conn.close()

            logger.info(f"状态数据库已创建: {self._state_db_path}")

        except Exception as e:
            logger.error(f"初始化状态数据库失败: {e}")
            raise

    def _save_state(
        self,
        file_hash: str,
        stage: str,
        status: ProcessingStatus,
        started_at: Optional[datetime] = None,
        completed_at: Optional[datetime] = None,
        error_message: Optional[str] = None,
    ) -> None:
        """保存处理状态"""
        try:
            import sqlite3

            now = datetime.now()
            if started_at is None:
                started_at = now
            if completed_at is None:
                completed_at = now

            conn = sqlite3.connect(self._state_db_path)
            conn.execute(
                """
                INSERT OR REPLACE INTO processing_state
                (file_hash, stage, status, started_at, completed_at, error_message)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    file_hash,
                    stage,
                    status.value,
                    started_at.isoformat() if started_at else None,
                    completed_at.isoformat() if completed_at else None,
                    error_message,
                ),
            )
            conn.commit()
            conn.close()

        except Exception as e:
            logger.error(f"保存状态失败: {e}")

    def _load_state(self, file_hash: str) -> Optional[Dict]:
        """加载处理状态"""
        try:
            import sqlite3

            conn = sqlite3.connect(self._state_db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.execute(
                "SELECT * FROM processing_state WHERE file_hash = ?",
                (file_hash,),
            )
            row = cursor.fetchone()
            conn.close()

            if row:
                return dict(row)
            return None

        except Exception as e:
            logger.error(f"加载状态失败: {e}")
            return None

    def _add_event(
        self, event: PipelineEvent
    ) -> None:
        """添加流水线事件"""
        # TODO: 实现事件日志
        pass

    def run(
        self,
        source_path: str,
        topics: Optional[List[str]] = None,
        dry_run: bool = False,
        skip_existing: bool = True,
    ) -> PipelineResult:
        """
        运行完整流水线

        Args:
            source_path: Zotero 存储路径
            topics: 指定处理的主题（None 表示全部）
            dry_run: 模拟运行，不实际处理
            skip_existing: 是否跳过已处理的文件

        Returns:
            PipelineResult: 执行结果
        """
        start_time = time.time()
        events = []

        events.append(
            PipelineEvent(
                timestamp=datetime.now(),
                event_type=PipelineEventType.START,
                file_hash="pipeline",
                stage="pipeline",
                status=ProcessingStatus.IN_PROGRESS,
                message="流水线启动",
            )
        )

        # 1. 发现 PDF
        logger.info(f"阶段 1: 发现 PDF 文件: {source_path}")

        known_hashes = None
        if skip_existing:
            # 加载已完成文件的哈希
            known_hashes = self._load_completed_hashes()

        discovery_result: DiscoveryResult = discover_pdfs(
            source_path=source_path,
            max_workers=self.max_workers,
            skip_existing=skip_existing,
            known_hashes=known_hashes,
        )

        # 获取新发现的哈希
        if known_hashes:
            self._set_new_hashes(discovery_result.pdf_files)

        events.append(
            PipelineEvent(
                timestamp=datetime.now(),
                event_type=PipelineEventType.DISCOVERY,
                file_hash="discovery",
                stage="discovery",
                status=ProcessingStatus.SUCCESS,
                message=f"发现 {discovery_result.total_files} 个 PDF",
            )
        )

        if dry_run:
            return self._create_dryrun_result(discovery_result, events)

        if not discovery_result.pdf_files:
            logger.warning("未发现任何 PDF 文件")
            return PipelineResult(
                total_files=0,
                successful=0,
                failed=0,
                skipped=0,
                duration=time.time() - start_time,
                events=events,
            )

        # 2. 处理 PDF
        logger.info(f"阶段 2-5: 处理 {len(discovery_result.pdf_files)} 个 PDF")

        successful = []
        failed = []

        def process_pdf(pdf_doc: PDFDocument) -> ClassifiedDocument:
            """处理单个 PDF"""
            file_hash = pdf_doc.file_hash

            # 读取 Zotero 元数据
            metadata = self.metadata_reader.read_metadata_by_key(pdf_doc.zotero_key)
            if metadata is None:
                metadata = self.metadata_reader.read_metadata_by_path(
                    pdf_doc.path,
                    file_hash,
                )

            # 提取内容
            extractor = get_extractor(config.extraction.pdf_tool)
            content = extractor.extract(Path(pdf_doc.path))
            if content is None:
                self._save_state(
                    file_hash=file_hash,
                    stage="extraction",
                    status=ProcessingStatus.FAILED,
                    error_message="提取失败",
                )
                failed.append(pdf_doc)
                return None

            # 分类
            classified = self.classifier.fuse(content)
            self._save_state(
                file_hash=file_hash,
                stage="classification",
                status=ProcessingStatus.SUCCESS,
            )

            return ClassifiedDocument(
                extracted=content,
                classification=classified,
                classified_at=datetime.now(),
            )

        # 并行处理
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            futures = {
                executor.submit(process_pdf, doc)
                for doc in discovery_result.pdf_files
            }

            for future in as_completed(futures):
                result = future.result()
                if result:
                    successful.append(result)

        # 3. 切分和向量化
        logger.info("阶段 6-7: 切分和向量化")

        chunker = get_chunker(
            ChunkerConfig(
                chunk_size=self.chunk_size,
                chunk_overlap=self.chunk_overlap,
            )
        )
        vectorizer = get_vectorizer()

        all_chunks = []
        for doc in successful:
            chunks = chunker.chunk(doc.extracted)
            # 向量化 chunks
            vectorized_chunks = vectorizer.embed_chunks(chunks)
            all_chunks.extend(vectorized_chunks)

        events.append(
            PipelineEvent(
                timestamp=datetime.now(),
                event_type=PipelineEventType.CHUNKING,
                file_hash="chunking",
                stage="chunking",
                status=ProcessingStatus.SUCCESS,
                message=f"生成 {len(all_chunks)} 个 chunks",
            )
        )

        # 4. 索引构建
        logger.info(f"阶段 8: 构建向量索引")

        # 按主题分组 chunks
        topics = topics or list(config.topics.keys())

        indexed_count = 0
        for topic in topics:
            # 过滤该主题的 chunks
            topic_chunks = [
                chunk
                for chunk in all_chunks
                if topic in chunk.get("topics", [])
            ]

            if not topic_chunks:
                continue

            # 创建 collection
            collection_name = topic
            self.vector_store.create_collection(
                name=collection_name,
                vector_size=1024,  # bge-m3 维度
            )

            # 插入数据
            if self.vector_store.insert(collection_name, topic_chunks):
                indexed_count += len(topic_chunks)
                events.append(
                    PipelineEvent(
                        timestamp=datetime.now(),
                        event_type=PipelineEventType.INDEXING,
                        file_hash=topic,
                        stage="indexing",
                        status=ProcessingStatus.SUCCESS,
                        message=f"索引 {len(topic_chunks)} 个 chunks 到 {topic}",
                    )
                )

        events.append(
            PipelineEvent(
                timestamp=datetime.now(),
                event_type=PipelineEventType.COMPLETE,
                file_hash="pipeline",
                stage="pipeline",
                status=ProcessingStatus.SUCCESS,
                message=f"流水线完成: 成功 {len(successful)}, 失败 {len(failed)}, 跳过 {discovery_result.skipped_files}",
            )
        )

        duration = time.time() - start_time

        return PipelineResult(
            total_files=len(successful) + len(failed),
            successful=len(successful),
            failed=len(failed),
            skipped=discovery_result.skipped_files,
            duration=duration,
            events=events,
        )

    def _create_dryrun_result(
        self, discovery_result: DiscoveryResult, events: List[PipelineEvent]
    ) -> PipelineResult:
        """创建模拟运行结果"""
        return PipelineResult(
            total_files=discovery_result.total_files,
            successful=0,
            failed=0,
            skipped=0,
            duration=0,
            events=events,
        )

    def _load_completed_hashes(self) -> Optional[Set[str]]:
        """加载已完成文件的哈希"""
        try:
            import sqlite3

            conn = sqlite3.connect(self._state_db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.execute(
                "SELECT DISTINCT file_hash FROM processing_state WHERE status = 'success'",
            )
            hashes = {row["file_hash"] for row in cursor.fetchall()}
            conn.close()

            return hashes if hashes else None

        except Exception as e:
            logger.error(f"加载已完成哈希失败: {e}")
            return None

    def _set_new_hashes(self, pdf_docs: List[PDFDocument]) -> None:
        """设置新发现的哈希"""
        try:
            import sqlite3

            conn = sqlite3.connect(self._state_db_path)
            for doc in pdf_docs:
                conn.execute(
                    """
                    INSERT OR REPLACE INTO processing_state
                    (file_hash, stage, status, started_at, completed_at, error_message)
                    VALUES ('new', 'discovery', 'pending', ?, NULL, NULL)
                    """,
                    (doc.file_hash, datetime.now().isoformat()),
                )
            conn.commit()
            conn.close()

        except Exception as e:
            logger.error(f"设置新哈希失败: {e}")
