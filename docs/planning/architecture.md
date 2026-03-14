# 系统架构设计 (Architecture)

## 1. 架构概览

```
┌─────────────────────────────────────────────────────────────────────┐
│                           CLI Interface                             │
│                         (typer/click)                               │
└────────────────────────────┬────────────────────────────────────────┘
                             │
              ┌──────────────┴──────────────┐
              │     Application Layer       │
              │  (流水线编排与状态管理)      │
              └──────────────┬──────────────┘
                             │
    ┌────────────────────────┼────────────────────────┐
    │                        │                        │
┌───▼────┐  ┌──────────┐  ┌──▼────┐  ┌──────────┐  ┌──▼────┐
│发现模块│  │元数据模块│  │提取模块│  │分类模块│  │索引模块│
└───┬────┘  └────┬─────┘  └──┬────┘  └────┬─────┘  └──┬────┘
    │            │            │            │            │
┌───▼────┐  ┌────▼─────┐  ┌──▼────┐  ┌────▼─────┐  ┌──▼────┐
│文件系统│  │Zotero DB │  │PDF/OCR│  │Embedding │  │向量库│
└────────┘  └──────────┘  └───────┘  │  LLM     │  └───────┘
                                  └──────────┘
```

---

## 2. 分层设计

### 2.1 表现层 (Presentation Layer)

**职责**：用户交互和命令路由

**组件**：
- CLI 命令解析器
- 进度显示组件
- 用户配置管理

**技术**：
- `typer` / `click` - CLI 框架
- `rich` - 终端美化与进度条

---

### 2.2 应用层 (Application Layer)

**职责**：流水线编排和业务逻辑

**组件**：
- Pipeline Orchestrator - 流水线编排器
- State Manager - 状态管理器
- Config Manager - 配置管理器

**核心接口**：
```python
class Pipeline:
    async def run(self, source: Path, topics: List[str]) -> PipelineResult:
        pass

    async def scan(self, source: Path) -> List[PDFDocument]:
        pass

    async def extract(self, documents: List[PDFDocument]) -> List[ExtractedDocument]:
        pass

    async def classify(self, documents: List[ExtractedDocument]) -> List[ClassifiedDocument]:
        pass

    async def index(self, documents: List[ClassifiedDocument]) -> IndexResult:
        pass
```

---

### 2.3 领域层 (Domain Layer)

**职责**：核心业务逻辑和数据模型

**组件**：
| 模块 | 职责 | 输入 | 输出 |
|------|------|------|------|
| Discovery | PDF 发现 | 目录路径 | PDF 文件列表 |
| Metadata | 元数据解析 | PDF 文件 | 元数据对象 |
| Extraction | 文本提取 | PDF 文件 | Markdown + JSON |
| Classification | 文档分类 | 提取内容 | 主题标签 + 置信度 |
| Indexing | 向量索引 | 分块文档 | 向量数据库 |

**核心数据模型**：
```python
@dataclass
class PDFDocument:
    path: Path
    file_hash: str
    zotero_key: Optional[str]

@dataclass
class DocumentMetadata:
    title: Optional[str]
    authors: List[str]
    year: Optional[int]
    doi: Optional[str]
    abstract: Optional[str]
    keywords: List[str]

@dataclass
class ExtractedDocument:
    pdf_doc: PDFDocument
    metadata: DocumentMetadata
    content: str  # Markdown 格式
    extraction_method: str  # 'text' 或 'ocr'

@dataclass
class ClassificationResult:
    topics: List[str]
    confidence: Dict[str, float]

@dataclass
class ClassifiedDocument:
    extracted: ExtractedDocument
    classification: ClassificationResult
```

---

### 2.4 基础设施层 (Infrastructure Layer)

**职责**：外部系统交互和底层服务

**组件**：
| 组件 | 职责 | 技术选型（待定） |
|------|------|-----------------|
| 文件系统 | 文件读写、哈希计算 | Python pathlib |
| Zotero 适配器 | 读取 Zotero 数据库 | sqlite3 / Better BibTeX |
| PDF 适配器 | 文本提取、版面解析 | 待调研 |
| OCR 适配器 | 图像文字识别 | 待调研 |
| 向量库适配器 | 向量存储与检索 | 待调研 |
| Embedding 服务 | 文本向量化 | 待调研 |
| LLM 服务 | Zero-shot 分类 | 可选 |

---

## 3. 模块依赖关系

```
                    ┌─────────────┐
                    │     CLI     │
                    └──────┬──────┘
                           │
                    ┌──────▼──────┐
                    │  Orchestrator│
                    └──────┬──────┘
                           │
        ┌──────────────────┼──────────────────┐
        │                  │                  │
   ┌────▼────┐       ┌────▼────┐       ┌────▼────┐
   │Discovery│──────►│Metadata │──────►│Extraction│
   └─────────┘       └─────────┘       └────┬────┘
                                             │
                                     ┌───────▼───────┐
                                     │Classification │
                                     └───────┬───────┘
                                             │
                                     ┌───────▼───────┐
                                     │   Indexing    │
                                     └───────┬───────┘
                                             │
                                   ┌─────────▼─────────┐
                                   │  Shared Utilities │
                                   │  (Config, Logger) │
                                   └───────────────────┘
```

---

## 4. 数据流

### 4.1 完整流水线数据流

```
┌─────────────┐
│  Scan PDF   │ ──► List<PDFDocument>
└─────────────┘
       │
       ▼
┌─────────────┐
│ Get Metadata│ ──► List<PDFDocument + Metadata>
└─────────────┘
       │
       ▼
┌─────────────┐
│ Detect Text │ ──► List<has_text: bool>
└─────────────┘
       │
       ├─ 有文本 ──┐
       │           ▼
       │   ┌─────────────┐
       │   │ Extract Text│ ──► Markdown + JSON
       │   └─────────────┘
       │
       └─ 无文本 ───┐
                    ▼
              ┌─────────────┐
              │   OCR       │ ──► Text + cache
              └─────────────┘
                    │
                    ▼
              ┌─────────────┐
              │ Extract Text│ ──► Markdown + JSON
              └─────────────┘
                    │
                    ▼
              ┌─────────────┐
              │ Classify    │ ──► Topics + Confidence
              └─────────────┘
                    │
                    ▼
              ┌─────────────┐
              │ Split Chunks│ ──► List<Chunk + Metadata>
              └─────────────┘
                    │
                    ▼
              ┌─────────────┐
              │ Vectorize   │ ──► Embeddings
              └─────────────┘
                    │
                    ▼
              ┌─────────────┐
              │ Write Index│ ──► RAG Knowledge Base
              └─────────────┘
```

---

## 5. 接口设计

### 5.1 插件化接口

为了支持多种工具的切换，定义统一接口：

```python
class PDFExtractor(ABC):
    @abstractmethod
    def extract(self, pdf_path: Path) -> ExtractedDocument:
        pass

    @abstractmethod
    def has_text_layer(self, pdf_path: Path) -> bool:
        pass

class OCREngine(ABC):
    @abstractmethod
    def ocr(self, pdf_path: Path) -> str:
        pass

class VectorStore(ABC):
    @abstractmethod
    def create_collection(self, name: str) -> None:
        pass

    @abstractmethod
    def insert(self, collection: str, chunks: List[Chunk]) -> None:
        pass

    @abstractmethod
    def search(self, collection: str, query: str) -> List[SearchResult]:
        pass

class Classifier(ABC):
    @abstractmethod
    def classify(self, document: ExtractedDocument) -> ClassificationResult:
        pass

class EmbeddingProvider(ABC):
    @abstractmethod
    def embed(self, text: str) -> List[float]:
        pass
```

---

## 6. 并发与性能

### 6.1 并发策略

- **文档级并发**：多个 PDF 并行处理
- **IO 密集型**：使用异步 IO
- **CPU 密集型**（OCR、Embedding）：使用多进程池

```python
async def process_batch(documents: List[PDFDocument]):
    # 并发处理多个文档
    tasks = [process_single(doc) for doc in documents]
    return await asyncio.gather(*tasks)
```

### 6.2 缓存策略

| 缓存项 | 存储位置 | 失效策略 |
|--------|----------|----------|
| 文件哈希 | 文件系统 | 文件修改时 |
| OCR 结果 | data/cache/ocr/ | 手动清理 |
| Embedding | data/cache/embeddings/ | 配置变更时 |
| 元数据 | data/cache/metadata.db | Zotero 同步后 |

---

## 7. 错误处理

### 7.1 错误分类

| 错误类型 | 处理方式 | 恢复策略 |
|----------|----------|----------|
| 文件不存在 | 记录日志，跳过 | - |
| PDF 损坏 | 记录错误，移动到 review | 可人工干预 |
| 元数据缺失 | 使用文件名回退 | 可后续修正 |
| OCR 失败 | 重试 3 次，仍失败则人工复核 | 可替换 OCR 工具 |
| 分类失败 | 进入 uncertain 队列 | 可人工标注 |

### 7.2 状态追踪

```python
@dataclass
class ProcessingState:
    document_id: str
    stage: str  # 'discovery', 'metadata', 'extraction', 'classification', 'indexing', 'done', 'failed'
    status: str  # 'pending', 'in_progress', 'success', 'failed'
    error: Optional[str]
    timestamp: datetime
```

---

## 8. 配置管理

### 8.1 配置层级

1. 默认配置（代码内置）
2. 项目配置 `configs/config.yaml`
3. 环境变量（覆盖配置文件）
4. 命令行参数（最高优先级）

### 8.2 配置结构

```yaml
zotero:
  storage_path: ~/Zotero/storage
  database_path: ~/Zotero/zotero.sqlite

extraction:
  pdf_tool: docling  # docling, marker, pymupdf, etc.
  ocr_tool: paddleocr  # paddleocr, tesseract, etc.
  ocr_cache_dir: data/cache/ocr

classification:
  methods:
    - keyword
    - embedding
    # - llm  # 可选
  confidence_threshold: 0.7

topics:
  food_processing:
    keywords: [fermentation, drying, extraction, ...]
    centroid_path: data/centroids/food_processing.json

indexing:
  vector_store: qdrant  # qdrant, chroma, faiss
  embedding_model: bge-m3
  chunk_size: 512
  chunk_overlap: 50

processing:
  max_workers: 4
  batch_size: 10
```

---

## 9. 可扩展性设计

### 9.1 新增主题分类

只需配置 `topics` 段，无需修改代码：
```yaml
topics:
  new_topic:
    keywords: [...]
    centroid_path: ...
```

### 9.2 新增提取工具

实现 `PDFExtractor` 接口，在配置中指定：
```yaml
extraction:
  pdf_tool: new_tool
```

### 9.3 新增分类方法

实现 `Classifier` 接口，在配置中添加：
```yaml
classification:
  methods:
    - keyword
    - embedding
    - new_method
```

---

## 10. 技术债务与改进方向

| 项目 | 当前方案 | 改进方向 |
|------|----------|----------|
| OCR 质量 | 单一 OCR 工具 | 多工具结果融合 |
| 分类准确率 | 规则+相似度 | 主动学习，用户反馈闭环 |
| 索引规模 | 本地向量库 | 分布式向量库 |
| 元数据质量 | Zotero 读取 | 手动标注界面 |
