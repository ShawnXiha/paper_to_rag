"""
数据模型模块
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional, Dict, Any
from enum import Enum


class DocumentStatus(str, Enum):
    """文档处理状态"""
    DISCOVERY = "discovery"
    EXTRACTION = "extraction"
    CLASSIFICATION = "classification"
    INDEXING = "indexing"
    DONE = "done"
    FAILED = "failed"


class ProcessingStatus(str, Enum):
    """处理状态"""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    SUCCESS = "success"
    FAILED = "failed"


@dataclass
class PDFDocument:
    """PDF 文档标识"""

    path: str
    file_hash: str
    zotero_key: Optional[str] = None
    file_size: Optional[int] = None

    def __hash__(self):
        return hash((self.path, self.file_hash))


@dataclass
class Author:
    """作者信息"""

    first_name: Optional[str] = None
    last_name: Optional[str] = None
    full_name: Optional[str] = None

    @property
    def display_name(self) -> str:
        """获取显示名称"""
        if self.full_name:
            return self.full_name
        if self.first_name and self.last_name:
            return f"{self.last_name}, {self.first_name}"
        return self.last_name or self.first_name or "Unknown"


@dataclass
class DocumentMetadata:
    """文档元数据"""

    # 标识
    zotero_key: Optional[str] = None
    file_hash: Optional[str] = None

    # 基本信息
    title: Optional[str] = None
    authors: List[Author] = field(default_factory=list)
    year: Optional[int] = None
    publication_title: Optional[str] = None  # 期刊/会议名称

    # 标识符
    doi: Optional[str] = None
    isbn: Optional[str] = None
    issn: Optional[str] = None
    url: Optional[str] = None

    # 摘要和关键词
    abstract: Optional[str] = None
    keywords: List[str] = field(default_factory=list)

    # 类型
    item_type: Optional[str] = None  # journalArticle, conferencePaper, etc.

    # 日期
    date: Optional[datetime] = None
    date_added: Optional[datetime] = None
    date_modified: Optional[datetime] = None

    # 页数
    pages: Optional[str] = None
    num_pages: Optional[int] = None

    # 附加信息
    extra: Dict[str, Any] = field(default_factory=dict)

    def merge_with(self, other: "DocumentMetadata") -> "DocumentMetadata":
        """合并两个元数据"""
        def _merge_field(primary, secondary):
            return primary if primary else secondary

        return DocumentMetadata(
            zotero_key=_merge_field(self.zotero_key, other.zotero_key),
            file_hash=_merge_field(self.file_hash, other.file_hash),
            title=_merge_field(self.title, other.title),
            authors=self.authors if self.authors else other.authors,
            year=_merge_field(self.year, other.year),
            publication_title=_merge_field(self.publication_title, other.publication_title),
            doi=_merge_field(self.doi, other.doi),
            abstract=_merge_field(self.abstract, other.abstract),
            keywords=self.keywords if self.keywords else other.keywords,
            item_type=_merge_field(self.item_type, other.item_type),
            date=_merge_field(self.date, other.date),
            pages=_merge_field(self.pages, other.pages),
            extra={**self.extra, **other.extra},
        )


@dataclass
class ExtractedContent:
    """提取的内容"""

    pdf_doc: PDFDocument
    metadata: DocumentMetadata
    content: str  # Markdown 格式
    extraction_method: str = "text"  # 'text' 或 'ocr'
    extracted_at: datetime = field(default_factory=datetime.now)
    quality_score: Optional[float] = None  # 提取质量评分

    @property
    def word_count(self) -> int:
        """字数统计"""
        return len(self.content.split())


@dataclass
class ClassificationResult:
    """分类结果"""

    topics: List[str] = field(default_factory=list)
    confidence: Dict[str, float] = field(default_factory=dict)
    method_used: str = "unknown"  # 'keyword', 'embedding', 'llm', 'fusion'

    @property
    def primary_topic(self) -> Optional[str]:
        """主要主题（置信度最高）"""
        if not self.confidence:
            return None
        return max(self.confidence, key=self.confidence.get)

    @property
    def confidence_score(self) -> float:
        """最高置信度"""
        return max(self.confidence.values()) if self.confidence else 0.0


@dataclass
class ClassifiedDocument:
    """已分类文档"""

    extracted: ExtractedContent
    classification: ClassificationResult
    classified_at: datetime = field(default_factory=datetime.now)


@dataclass
class TextChunk:
    """文本分块"""

    chunk_id: str
    content: str
    metadata: Dict[str, Any]
    chunk_index: int
    page_range: Optional[tuple] = None

    def __post_init__(self):
        if not self.chunk_id:
            self.chunk_id = f"{self.metadata.get('file_hash', 'unknown')}_{self.chunk_index:04d}"


@dataclass
class ChunkMetadata:
    """分块元数据（合并到 payload）"""

    # 来源标识
    source_path: str
    file_hash: str
    zotero_key: Optional[str]

    # 文档元数据
    title: str
    authors: List[str]
    year: Optional[int]
    doi: Optional[str]

    # Chunk 信息
    chunk_id: str
    chunk_index: int
    page_range: Optional[tuple]

    # 分类信息
    topics: List[str]
    confidence: Dict[str, float]

    # 处理信息
    extraction_method: str
    extracted_at: datetime

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典（用于向量存储）"""
        return {
            "source_path": self.source_path,
            "file_hash": self.file_hash,
            "zotero_key": self.zotero_key,
            "title": self.title,
            "authors": self.authors,
            "year": self.year,
            "doi": self.doi,
            "chunk_id": self.chunk_id,
            "chunk_index": self.chunk_index,
            "page_range": self.page_range,
            "topics": self.topics,
            "confidence": self.confidence,
            "extraction_method": self.extraction_method,
            "extracted_at": self.extracted_at.isoformat(),
        }


@dataclass
class ProcessingState:
    """处理状态记录"""

    file_hash: str  # 主键
    source_path: str
    zotero_key: Optional[str]
    current_stage: str  # 'discovery', 'extraction', 'classification', 'indexing', 'done', 'failed'
    status: str  # 'pending', 'in_progress', 'success', 'failed'
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    error_message: Optional[str] = None
    retry_count: int = 0


@dataclass
class TopicCentroid:
    """主题中心向量"""

    topic: str
    topic_name: str
    centroid: List[float]
    keyword_count: int
    created_at: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "topic": self.topic,
            "topic_name": self.topic_name,
            "centroid": self.centroid,
            "keyword_count": self.keyword_count,
            "created_at": self.created_at.isoformat(),
        }
