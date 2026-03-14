"""
Paper to RAG - PDF 处理与多主题 RAG 知识库构建工具
"""

__version__ = "0.1.0"
__author__ = "Paper to RAG Team"

from paper_to_rag.config import Config
from paper_to_rag.cli import app
from paper_to_rag.models import (
    DocumentMetadata,
    PDFDocument,
    Author,
    ExtractedContent,
    ClassificationResult,
    ClassifiedDocument,
    TextChunk,
    ChunkMetadata,
    ProcessingState,
    TopicCentroid,
    DocumentStatus,
    ProcessingStatus,
)
from paper_to_rag.zotero import ZoteroReader, get_zotero_reader
from paper_to_rag.cache import MetadataCache, get_metadata_cache
from paper_to_rag.discovery import PDFScanner, discover_pdfs, DiscoveryResult
from paper_to_rag.extractor import (
    PDFExtractor,
    PyMuPDFExtractor,
    DoclingExtractor,
    MinerUExtractor,
    TextLayerDetector,
    get_extractor,
    get_text_detector,
)
from paper_to_rag.ocr import PaddleOCREngine, get_ocr_engine
from paper_to_rag.classification import (
    Classifier,
    KeywordClassifier,
    EmbeddingClassifier,
    ClassificationFusion,
    TopicConfig,
    create_topic_configs,
    get_classifiers,
)
from paper_to_rag.chunker import get_chunker
from paper_to_rag.vectorizer import get_vectorizer
from paper_to_rag.vector_store import get_vector_store
from paper_to_rag.pipeline import (
    PipelineEventType,
    PipelineEvent,
    PipelineResult,
    PipelineOrchestrator,
)

__all__ = [
    "Config",
    "app",
    # Models
    "DocumentMetadata",
    "PDFDocument",
    "Author",
    "ExtractedContent",
    "ClassificationResult",
    "ClassifiedDocument",
    "TextChunk",
    "ChunkMetadata",
    "ProcessingState",
    "TopicCentroid",
    "DocumentStatus",
    "ProcessingStatus",
    # Zotero
    "ZoteroReader",
    "get_zotero_reader",
    # Cache
    "MetadataCache",
    "get_metadata_cache",
    # Discovery
    "PDFScanner",
    "discover_pdfs",
    "DiscoveryResult",
    # Extractor
    "PDFExtractor",
    "PyMuPDFExtractor",
    "DoclingExtractor",
    "MinerUExtractor",
    "TextLayerDetector",
    "get_extractor",
    "get_text_detector",
    # OCR
    "PaddleOCREngine",
    "get_ocr_engine",
    # Classification
    "Classifier",
    "KeywordClassifier",
    "EmbeddingClassifier",
    "ClassificationFusion",
    "TopicConfig",
    "create_topic_configs",
    "get_classifiers",
    # Chunker
    "get_chunker",
    # Vectorizer
    "get_vectorizer",
    # Vector Store
    "get_vector_store",
    # Pipeline
    "PipelineEventType",
    "PipelineEvent",
    "PipelineResult",
    "PipelineOrchestrator",
]
