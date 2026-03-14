# Paper to RAG - API 参考

本文档提供 Paper to RAG 的 API 参考。

---

## 目录

- [配置模块](#配置模块-configpy)
- [数据模型](#数据模型-modelspy)
- [PDF 发现](#pdf 发现-discoverypy)
- [PDF 提取](#pdf 提取-extractorpy)
- [OCR 引擎](#ocr-引擎-ocrpy)
- [分类模块](#分类模块-classificationpy)
- [文本切分](#文本切分-chunkerpy)
- [向量化](#向量化-vectorizerpy)
- [向量库](#向量库-vector_storepy)
- [Zotero 集成](#zotero-集成-zoteropy)
- [元数据缓存](#元数据缓存-cachepy)
- [流水线编排](#流水线编排-pipelinepy)
- [CLI 命令](#cli-命令 clipy)

---

## 配置模块 (config.py)

### Config

配置管理类，从 YAML 文件加载配置。

```python
from paper_to_rag.config import Config, config

# 加载配置
config = Config.load()

# 访问配置项
zotero_path = config.zotero.storage_path
pdf_tool = config.extraction.pdf_tool
```

**属性**:

| 属性 | 类型 | 说明 |
|------|------|------|
| `zotero` | `ZoteroConfig` | Zotero 相关配置 |
| `extraction` | `ExtractionConfig` | PDF 提取配置 |
| `classification` | `ClassificationConfig` | 分类配置 |
| `indexing` | `IndexingConfig` | 索引配置 |
| `processing` | `ProcessingConfig` | 处理配置 |
| `logging` | `LoggingConfig` | 日志配置 |
| `topics` | `Dict[str, Dict]` | 主题配置 |

**方法**:

- `load(path: str = None) -> Config`: 从指定路径加载配置

---

## 数据模型 (models.py)

### PDFDocument

表示一个 PDF 文件。

```python
from paper_to_rag.models import PDFDocument

doc = PDFDocument(
    path="/path/to/file.pdf",
    file_hash="abc123",
    zotero_key="KEY001",
    file_size=1024,
)
```

**属性**:

| 属性 | 类型 | 说明 |
|------|------|------|
| `path` | `str` | 文件路径 |
| `file_hash` | `str` | 文件 SHA-256 哈希 |
| `zotero_key` | `str` | Zotero 键 |
| `file_size` | `int` | 文件大小（字节） |

### DocumentMetadata

表示文档元数据。

```python
from paper_to_rag.models import DocumentMetadata, Author

metadata = DocumentMetadata(
    file_hash="abc123",
    zotero_key="KEY001",
    title="Paper Title",
    authors=[Author(first_name="John", last_name="Doe")],
    year=2024,
    doi="10.1234/example",
)
```

**属性**:

| 属性 | 类型 | 说明 |
|------|------|------|
| `file_hash` | `str` | 文件哈希 |
| `zotero_key` | `str` | Zotero 键 |
| `title` | `str` | 标题 |
| `authors` | `List[Author]` | 作者列表 |
| `year` | `int` | 年份 |
| `doi` | `str` | DOI |
| `abstract` | `str` | 摘要 |
| `tags` | `List[str]` | 标签 |

### ExtractedContent

表示提取的内容。

```python
from paper_to_rag.models import ExtractedContent

content = ExtractedContent(
    pdf_doc=pdf_document,
    metadata=document_metadata,
    content="Extracted text content",
    extraction_method="text",
)
```

**属性**:

| 属性 | 类型 | 说明 |
|------|------|------|
| `pdf_doc` | `PDFDocument` | PDF 文档 |
| `metadata` | `DocumentMetadata` | 元数据 |
| `content` | `str` | 提取的内容 |
| `extraction_method` | `str` | 提取方法 (text/ocr) |

### ClassificationResult

表示分类结果。

```python
from paper_to_rag.models import ClassificationResult

result = ClassificationResult(
    topics=["food_processing"],
    confidence={"food_processing": 0.9},
    method_used="keyword",
)
```

**属性**:

| 属性 | 类型 | 说明 |
|------|------|------|
| `topics` | `List[str]` | 匹配的主题列表 |
| `confidence` | `Dict[str, float]` | 各主题的置信度 |
| `method_used` | `str` | 使用的分类方法 |

### TextChunk

表示文本块。

```python
from paper_to_rag.models import TextChunk

chunk = TextChunk(
    chunk_id="abc123_0001",
    chunk_index=0,
    content="Chunk content",
    metadata=chunk_metadata,
)
```

**属性**:

| 属性 | 类型 | 说明 |
|------|------|------|
| `chunk_id` | `str` | 块 ID |
| `chunk_index` | `int` | 块索引 |
| `content` | `str` | 块内容 |
| `metadata` | `ChunkMetadata` | 块元数据 |

---

## PDF 发现 (discovery.py)

### discover_pdfs

发现指定目录中的 PDF 文件。

```python
from paper_to_rag.discovery import discover_pdfs, DiscoveryResult

result = discover_pdfs(
    source_path="/path/to/pdfs",
    max_workers=4,
    recursive=True,
    known_hashes=set(),
)

print(f"发现 {result.total_files} 个 PDF")
```

**参数**:

| 参数 | 类型 | 说明 |
|------|------|------|
| `source_path` | `str` | 源路径 |
| `max_workers` | `int` | 最大工作线程数 |
| `recursive` | `bool` | 是否递归扫描 |
| `known_hashes` | `Set[str]` | 已知的哈希集合 |

**返回**: `DiscoveryResult`

**属性**:

| 属性 | 类型 | 说明 |
|------|------|------|
| `total_files` | `int` | 总文件数 |
| `pdf_files` | `List[PDFDocument]` | PDF 文件列表 |
| `skipped_files` | `int` | 跳过的文件数 |
| `duplicate_files` | `int` | 重复文件数 |
| `failed_files` | `int` | 失败的文件数 |
| `scan_duration` | `float` | 扫描耗时（秒） |

---

## PDF 提取 (extractor.py)

### get_extractor

获取 PDF 提取器实例。

```python
from paper_to_rag.extractor import get_extractor, PDFExtractor

extractor = get_extractor("pymupdf")
if extractor:
    content = extractor.extract(Path("/path/to/file.pdf"))
```

**参数**:

| 参数 | 类型 | 说明 |
|------|------|------|
| `tool_name` | `str` | 工具名称 (pymupdf/docling/mineru) |

**返回**: `Optional[PDFExtractor]`

### PDFExtractor

PDF 提取器基类。

```python
from paper_to_rag.extractor import PDFExtractor, ExtractedContent

class CustomExtractor(PDFExtractor):
    def get_name(self) -> str:
        return "custom"

    def extract(self, file_path: Path) -> Optional[ExtractedContent]:
        # 实现提取逻辑
        pass

    def has_text_layer(self, file_path: Path) -> bool:
        # 检测文本层
        pass
```

**方法**:

| 方法 | 返回类型 | 说明 |
|------|---------|------|
| `get_name()` | `str` | 返回提取器名称 |
| `extract(file_path)` | `Optional[ExtractedContent]` | 提取 PDF 内容 |
| `has_text_layer(file_path)` | `bool` | 检测是否有文本层 |

---

## OCR 引擎 (ocr.py)

### get_ocr_engine

获取 OCR 引擎实例。

```python
from paper_to_rag.ocr import get_ocr_engine

ocr = get_ocr_engine("paddleocr")
if ocr:
    text = ocr.ocr_image("/path/to/image.png")
```

**参数**:

| 参数 | 类型 | 说明 |
|------|------|------|
| `engine_name` | `str` | 引擎名称 (paddleocr) |

**返回**: `OCREngine`

---

## 分类模块 (classification.py)

### get_classifiers

获取分类器实例。

```python
from paper_to_rag.classification import get_classifiers, create_topic_configs

topic_configs = create_topic_configs(config.topics)
classifiers = get_classifiers(topic_configs)

keyword_classifier = classifiers["keyword"]
result = keyword_classifier.classify(content)
```

**参数**:

| 参数 | 类型 | 说明 |
|------|------|------|
| `topic_configs` | `Dict[str, TopicConfig]` | 主题配置 |

**返回**: `Dict[str, Classifier]`

### Classifier

分类器基类。

```python
from paper_to_rag.classification import Classifier, ClassificationResult

class CustomClassifier(Classifier):
    def get_name(self) -> str:
        return "custom"

    def classify(self, content: ExtractedContent) -> ClassificationResult:
        # 实现分类逻辑
        pass
```

**方法**:

| 方法 | 返回类型 | 说明 |
|------|---------|------|
| `get_name()` | `str` | 返回分类器名称 |
| `classify(content)` | `ClassificationResult` | 分类内容 |

---

## 文本切分 (chunker.py)

### get_chunker

获取文本切分器实例。

```python
from paper_to_rag.chunker import get_chunker, ChunkerConfig

config = ChunkerConfig(chunk_size=500, chunk_overlap=50)
chunker = get_chunker(config)

chunks = chunker.chunk(content)
```

**参数**:

| 参数 | 类型 | 说明 |
|------|------|------|
| `config` | `Optional[ChunkerConfig]` | 切分配置 |

**返回**: `Chunker`

### ChunkerConfig

切分器配置。

```python
from paper_to_rag.chunker import ChunkerConfig

config = ChunkerConfig(
    chunk_size=500,
    chunk_overlap=50,
    max_chunk_size=1000,
)
```

---

## 向量化 (vectorizer.py)

### get_vectorizer

获取向量化器实例。

```python
from paper_to_rag.vectorizer import get_vectorizer

vectorizer = get_vectorizer(batch_size=32)
embedding = vectorizer.embed("sample text")
```

**参数**:

| 参数 | 类型 | 说明 |
|------|------|------|
| `batch_size` | `int` | 批处理大小 |
| `model_name` | `str` | 模型名称 |
| `device` | `str` | 设备 (cpu/cuda) |

**返回**: `EmbeddingVectorizer`

### EmbeddingVectorizer

向量化器类。

**方法**:

| 方法 | 返回类型 | 说明 |
|------|---------|------|
| `embed(text)` | `Optional[np.ndarray]` | 向量化文本 |
| `embed_batch(texts)` | `List[np.ndarray]` | 批量向量化 |

---

## 向量库 (vector_store.py)

### get_vector_store

获取向量库实例。

```python
from paper_to_rag.vector_store import get_vector_store

store = get_vector_store(store_type="qdrant")
store.add_embeddings(chunk_id, embedding, metadata)
results = store.search(query_embedding, limit=5)
```

**参数**:

| 参数 | 类型 | 说明 |
|------|------|------|
| `store_type` | `str` | 向量库类型 (qdrant) |

**返回**: `VectorStore`

### VectorStore

向量库基类。

**方法**:

| 方法 | 返回类型 | 说明 |
|------|---------|------|
| `add_collection(topic)` | `bool` | 添加集合 |
| `add_embeddings(chunk_id, embedding, metadata)` | `bool` | 添加嵌入 |
| `search(query_embedding, limit)` | `List[SearchResult]` | 搜索相似内容 |
| `delete_collection(topic)` | `bool` | 删除集合 |

---

## Zotero 集成 (zotero.py)

### get_zotero_reader

获取 Zotero 读取器实例。

```python
from paper_to_rag.zotero import get_zotero_reader

reader = get_zotero_reader(
    database_path="~/Zotero/zotero.sqlite",
    cache_enabled=True,
)

metadata = reader.get_metadata(file_hash="abc123")
```

**参数**:

| 参数 | 类型 | 说明 |
|------|------|------|
| `database_path` | `str` | 数据库路径 |
| `cache_enabled` | `bool` | 是否启用缓存 |

**返回**: `ZoteroReader`

### ZoteroReader

Zotero 读取器类。

**方法**:

| 方法 | 返回类型 | 说明 |
|------|---------|------|
| `get_metadata(file_hash)` | `Optional[DocumentMetadata]` | 获取元数据 |
| `get_all_metadata()` | `List[DocumentMetadata]` | 获取所有元数据 |

---

## 元数据缓存 (cache.py)

### get_metadata_cache

获取元数据缓存实例。

```python
from paper_to_rag.cache import get_metadata_cache

cache = get_metadata_cache(cache_path="data/cache/metadata.db")
cache.set(metadata)
retrieved = cache.get("abc123")
```

**参数**:

| 参数 | 类型 | 说明 |
|------|------|------|
| `cache_path` | `str` | 缓存文件路径 |

**返回**: `MetadataCache`

### MetadataCache

元数据缓存类。

**方法**:

| 方法 | 返回类型 | 说明 |
|------|---------|------|
| `set(metadata, overwrite=False)` | `bool` | 设置元数据 |
| `get(file_hash)` | `Optional[DocumentMetadata]` | 获取元数据 |
| `search(**kwargs)` | `List[DocumentMetadata]` | 搜索元数据 |
| `clear()` | `int` | 清空缓存 |
| `get_stats()` | `Dict` | 获取统计信息 |

---

## 流水线编排 (pipeline.py)

### PipelineOrchestrator

流水线编排器类。

```python
from paper_to_rag.pipeline import PipelineOrchestrator

pipeline = PipelineOrchestrator(
    max_workers=4,
    chunk_size=500,
    chunk_overlap=50,
    batch_size=32,
)

result = pipeline.run(
    source_path="~/Zotero/storage",
    topics=["food_processing"],
    dry_run=False,
)
```

**参数**:

| 参数 | 类型 | 说明 |
|------|------|------|
| `max_workers` | `int` | 最大工作线程数 |
| `chunk_size` | `int` | 切分大小 |
| `chunk_overlap` | `int` | 切分重叠 |
| `batch_size` | `int` | 批处理大小 |

**方法**:

| 方法 | 返回类型 | 说明 |
|------|---------|------|
| `run(source_path, topics, dry_run, ...)` | `PipelineResult` | 运行流水线 |

**PipelineResult 属性**:

| 属性 | 类型 | 说明 |
|------|------|------|
| `total_files` | `int` | 总文件数 |
| `successful` | `int` | 成功数 |
| `failed` | `int` | 失败数 |
| `skipped` | `int` | 跳过数 |
| `duration` | `float` | 耗时（秒） |

---

## CLI 命令 (cli.py)

### 命令列表

| 命令 | 功能 |
|------|------|
| `scan` | 扫描 PDF 文件 |
| `extract` | 提取 PDF 文本 |
| `classify` | 分类文档 |
| `index` | 构建向量索引 |
| `run` | 运行完整流水线 |
| `review` | 查看待复核文档 |
| `rebuild` | 重建主题索引 |
| `search` | 搜索向量库 |

### 使用示例

```python
from paper_to_rag.cli import app

# 运行 CLI
if __name__ == "__main__":
    app()
```

命令行使用：

```bash
# 扫描
paper-to-rag scan ~/Zotero/storage

# 运行流水线
paper-to-rag run ~/Zotero/storage --topics food_processing

# 搜索
paper-to-rag search "fermentation process" --limit 10
```

---

## 工具函数 (utils.py)

### compute_file_hash

计算文件 SHA-256 哈希。

```python
from paper_to_rag.utils import compute_file_hash

file_hash = compute_file_hash(Path("/path/to/file.pdf"))
```

### ensure_dir

确保目录存在。

```python
from paper_to_rag.utils import ensure_dir

ensure_dir(Path("/path/to/new/dir"))
```

### safe_filename

生成安全的文件名。

```python
from paper_to_rag.utils import safe_filename

safe = safe_filename("file<>:\"/\\|?*.pdf")
# 返回: "file_______.pdf"
```

---

## 日志模块 (logger.py)

### setup_logging

设置日志。

```python
from paper_to_rag.logger import setup_logging

setup_logging(
    level="INFO",
    format="rich",
    file="data/logs/app.log",
)
```

### get_logger

获取日志记录器。

```python
from paper_to_rag.logger import get_logger

logger = get_logger(__name__)
logger.info("Info message")
logger.debug("Debug message")
logger.error("Error message")
```

---

**最后更新**: 2026-03-14
