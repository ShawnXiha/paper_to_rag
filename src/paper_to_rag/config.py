"""
配置管理模块
"""

import os
from pathlib import Path
from typing import Dict, List, Any

import yaml
from dotenv import load_dotenv
from pydantic import BaseModel, Field, validator


# 加载环境变量
load_dotenv()


class ZoteroConfig(BaseModel):
    """Zotero 配置"""

    storage_path: str = Field(default="~/Zotero/storage")
    database_path: str = Field(default="~/Zotero/zotero.sqlite")
    metadata_source: str = Field(default="sqlite")

    @validator("storage_path", "database_path", pre=True)
    def expand_path(cls, v):
        return os.path.expanduser(v)


class ExtractionConfig(BaseModel):
    """提取配置"""

    pdf_tool: str = Field(default="mineru")
    ocr_tool: str = Field(default="paddleocr")
    ocr_enabled: bool = Field(default=True)
    ocr_cache_dir: str = Field(default="data/cache/ocr")
    output_dir: str = Field(default="data/processed")

    @validator("ocr_cache_dir", "output_dir", pre=True)
    def expand_path(cls, v):
        return os.path.expanduser(v)


class ClassificationConfig(BaseModel):
    """分类配置"""

    methods: List[str] = Field(default=["keyword", "embedding"])
    confidence_threshold: float = Field(default=0.7, ge=0.0, le=1.0)
    weights: Dict[str, float] = Field(
        default={"keyword": 0.4, "embedding": 0.4, "llm": 0.2}
    )


class TopicConfig(BaseModel):
    """主题配置"""

    name: str
    keywords: List[str] = Field(default_factory=list)
    centroid_path: str

    @validator("centroid_path", pre=True)
    def expand_path(cls, v):
        return os.path.expanduser(v)


class IndexingConfig(BaseModel):
    """索引配置"""

    vector_store: str = Field(default="qdrant")
    embedding_model: str = Field(default="bge-m3")
    reranker_model: str = Field(default="bge-reranker-v2-m3")
    vector_db_path: str = Field(default="data/indexes/qdrant")
    chunk_size: int = Field(default=512, gt=0)
    chunk_overlap: int = Field(default=50, ge=0)
    batch_size: int = Field(default=10, gt=0)

    @validator("vector_db_path", pre=True)
    def expand_path(cls, v):
        return os.path.expanduser(v)


class ProcessingConfig(BaseModel):
    """处理配置"""

    max_workers: int = Field(default=4, gt=0)
    max_retries: int = Field(default=3, gt=0)
    skip_existing: bool = Field(default=True)
    force_reprocess: bool = Field(default=False)


class LoggingConfig(BaseModel):
    """日志配置"""

    level: str = Field(default="INFO")
    file: str = Field(default="logs/paper-to-rag.log")
    rotation: str = Field(default="10 MB")
    retention: str = Field(default="7 days")


class Config(BaseModel):
    """主配置"""

    zotero: ZoteroConfig = Field(default_factory=ZoteroConfig)
    extraction: ExtractionConfig = Field(default_factory=ExtractionConfig)
    classification: ClassificationConfig = Field(default_factory=ClassificationConfig)
    topics: Dict[str, TopicConfig] = Field(default_factory=dict)
    indexing: IndexingConfig = Field(default_factory=IndexingConfig)
    processing: ProcessingConfig = Field(default_factory=ProcessingConfig)
    logging: LoggingConfig = Field(default_factory=LoggingConfig)

    @classmethod
    def load(cls, config_path: str | Path | None = None) -> "Config":
        """
        从 YAML 文件加载配置

        Args:
            config_path: 配置文件路径，默认为 configs/config.yaml

        Returns:
            Config: 配置对象
        """
        if config_path is None:
            config_path = Path("configs/config.yaml")
        else:
            config_path = Path(config_path)

        if config_path.exists():
            with open(config_path, "r", encoding="utf-8") as f:
                data = yaml.safe_load(f)
                return cls(**data)
        else:
            # 使用默认配置
            return cls()

    def create_directories(self) -> None:
        """创建必要的目录"""
        paths = [
            Path(self.extraction.ocr_cache_dir),
            Path(self.extraction.output_dir),
            Path(self.indexing.vector_db_path),
            Path(self.logging.file).parent,
        ]

        for topic in self.topics.values():
            paths.append(Path(topic.centroid_path).parent)

        for path in paths:
            path.mkdir(parents=True, exist_ok=True)


# 全局配置实例
config = Config.load()
