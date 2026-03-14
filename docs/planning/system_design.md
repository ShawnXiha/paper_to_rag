# 系统设计 (System Design)

## 1. 知识库组织方案

### 1.1 方案选择：单库多 Collection

**推荐方案**：使用单一向量数据库，每个主题对应独立的 Collection/Namespace

**理由**：
1. **简化部署**：只需维护一个向量数据库实例
2. **资源复用**：Embedding 计算可在所有 collection 间复用
3. **查询灵活**：支持跨主题查询和单主题查询
4. **成本较低**：减少基础设施开销
5. **管理简便**：统一的备份、监控和维护

**当独立拆分的理由明确时才使用多库**：
- 不同主题需要完全隔离（访问控制、网络隔离）
- 不同主题使用不同的向量库技术
- 不同主题需要不同的部署环境

### 1.2 Collection/Namespace 结构

```
Vector Database (Qdrant/Chroma/etc.)
├── food_processing
│   ├── chunks (vectors)
│   └── metadata (payload)
├── food_bioactive
│   ├── chunks (vectors)
│   └── metadata (payload)
├── llm
│   ├── chunks (vectors)
│   └── metadata (payload)
├── trading
│   ├── chunks (vectors)
│   └── metadata (payload)
├── other
│   ├── chunks (vectors)
│   └── metadata (payload)
└── uncertain
    ├── chunks (vectors)
    └── metadata (payload)
```

---

## 2. 数据模型设计

### 2.1 文档 Chunk Metadata

```python
@dataclass
class ChunkMetadata:
    # 来源标识
    source_path: str           # 原始 PDF 路径
    file_hash: str             # SHA-256 哈希

    # Zotero 信息
    zotero_key: Optional[str]  # Zotero item key

    # 文档元数据
    title: str
    authors: List[str]
    year: Optional[int]
    doi: Optional[str]

    # Chunk 信息
    chunk_id: str              # 唯一 ID
    chunk_index: int           # 在文档中的序号
    page_range: Optional[Tuple[int, int]]  # 页码范围

    # 分类信息
    topics: List[str]          # 所属主题列表
    confidence: Dict[str, float]  # 各主题置信度

    # 处理信息
    extraction_method: str     # 'text' 或 'ocr'
    extracted_at: datetime
```

### 2.2 索引 Payload 结构

以 Qdrant 为例：

```json
{
  "source_path": "/path/to/paper.pdf",
  "file_hash": "abc123...",
  "zotero_key": "ABCD1234",
  "title": "Paper Title",
  "authors": ["Author A", "Author B"],
  "year": 2024,
  "doi": "10.1234/abcd",
  "chunk_id": "abc123_0005",
  "chunk_index": 5,
  "page_range": [3, 4],
  "topics": ["llm", "other"],
  "confidence": {"llm": 0.95, "other": 0.60},
  "extraction_method": "text",
  "extracted_at": "2026-03-14T10:00:00Z"
}
```

---

## 3. 存储设计

### 3.1 目录结构

```
paper_to_rag/
├── configs/
│   └── config.yaml          # 主配置文件
├── data/
│   ├── processed/            # 提取结果
│   │   ├── {file_hash}.md   # Markdown 内容
│   │   └── {file_hash}.json # 元数据
│   ├── review/              # 待人工复核
│   │   └── {file_hash}.json # 复核记录
│   ├── cache/               # 缓存目录
│   │   ├── ocr/            # OCR 结果缓存
│   │   └── embeddings/     # Embedding 缓存
│   ├── indexes/            # 向量索引数据
│   │   └── {vector_store}/ # Qdrant/Chroma 数据目录
│   └── centroids/          # 各主题的 centroid 向量
│       ├── food_processing.json
│       ├── food_bioactive.json
│       ├── llm.json
│       └── trading.json
├── src/
│   └── ...
└── tests/
    └── ...
```

### 3.2 文件命名规范

| 文件类型 | 命名格式 | 示例 |
|----------|----------|------|
| 提取结果 (Markdown) | `{file_hash}.md` | `a1b2c3d4.md` |
| 提取结果 (Metadata) | `{file_hash}.json` | `a1b2c3d4.json` |
| OCR 缓存 | `{file_hash}_ocr.txt` | `a1b2c3d4_ocr.txt` |
| Embedding 缓存 | `{file_hash}_embeddings.npy` | `a1b2c3d4_embeddings.npy` |
| 复核记录 | `{file_hash}_review.json` | `a1b2c3d4_review.json` |

---

## 4. 索引策略

### 4.1 Chunk 切分策略

**混合策略**：
1. 优先按结构切分（段落、标题）
2. 控制最大长度（避免超过模型限制）
3. 添加 overlap（保持上下文连续性）

```python
class Chunker:
    def __init__(self, max_length: int = 512, overlap: int = 50):
        self.max_length = max_length
        self.overlap = overlap

    def chunk(self, markdown: str) -> List[str]:
        # 1. 解析 Markdown 结构
        # 2. 按标题和段落切分
        # 3. 应用最大长度限制
        # 4. 添加 overlap
        pass
```

### 4.2 向量化策略

**单次嵌入 vs 批量嵌入**：
- 小规模（<100 chunks）：逐个嵌入，更灵活
- 大规模（>100 chunks）：批量嵌入，更高效

**嵌入内容优化**：
- 优先包含 chunk 文本
- 可附加关键 metadata（标题、主题）提升检索效果

```python
def build_embedding_text(chunk: str, metadata: ChunkMetadata) -> str:
    return f"Title: {metadata.title}\nTopics: {', '.join(metadata.topics)}\n\n{chunk}"
```

---

## 5. 分类策略

### 5.1 多标签分类流程

```
Document
    │
    ├─► Keyword Matching ──► {topics} @ confidence=1.0
    │
    ├─► Embedding Similarity ──► {topics} @ confidence=score
    │
    └─► LLM Classification (optional) ──► {topics} @ confidence=score
              │
              └─► Fusion ──► Final {topics} @ weighted_confidence
```

### 5.2 置信度融合

```python
def fuse_confidences(
    keyword_result: Dict[str, float],
    embedding_result: Dict[str, float],
    llm_result: Dict[str, float],
    weights: Dict[str, float] = {'keyword': 0.4, 'embedding': 0.4, 'llm': 0.2}
) -> Dict[str, float]:
    """
    融合多种分类方法的置信度
    """
    all_topics = set(keyword_result) | set(embedding_result) | set(llm_result)

    final = {}
    for topic in all_topics:
        final[topic] = (
            keyword_result.get(topic, 0) * weights['keyword'] +
            embedding_result.get(topic, 0) * weights['embedding'] +
            llm_result.get(topic, 0) * weights['llm']
        )

    return final
```

### 5.3 低置信度判定规则

| 条件 | 进入 uncertain |
|------|----------------|
| 所有主题置信度 < 阈值 | 是 |
| 多个主题置信度接近（max - second < delta） | 是 |
| LLM 标记为不确定 | 是 |

---

## 6. 元数据解析设计

### 6.1 Zotero 数据源优先级

```
1. zotero.sqlite (直接读取)
    ↓ 失败/不可用
2. Better BibTeX 导出文件
    ↓ 失败/不可用
3. Zotero Web API (需要认证)
    ↓ 失败
4. 文件名回退 (最后手段)
```

### 6.2 Zotero SQLite Schema 关键字段

```sql
-- Items 表
CREATE TABLE items (
    itemID INTEGER PRIMARY KEY,
    itemType TEXT,
    dateAdded TEXT,
    dateModified TEXT,
    key TEXT  -- Zotero key
);

-- Fields 表
CREATE TABLE itemData (
    itemID INTEGER,
    fieldID INTEGER,
    value TEXT
);

-- 创作者
CREATE TABLE creators (
    creatorID INTEGER PRIMARY KEY,
    firstName TEXT,
    lastName TEXT,
    creatorType TEXT
);

-- 字段类型映射
-- 1 = title
-- 14 = abstract
-- 3 = DOI
-- 12 = publicationTitle
-- etc.
```

---

## 7. 状态管理设计

### 7.1 处理状态数据库

```python
@dataclass
class ProcessingStatus:
    file_hash: str              # 主键
    source_path: str
    zotero_key: Optional[str]
    current_stage: str          # 'discovery', 'extraction', 'classification', 'indexing', 'done', 'failed'
    status: str                 # 'pending', 'in_progress', 'success', 'failed'
    started_at: Optional[datetime]
    completed_at: Optional[datetime]
    error_message: Optional[str]
    retry_count: int = 0
```

**存储**：SQLite 数据库 `data/processing_status.db`

### 7.2 恢复策略

```python
def resume_pipeline():
    """
    从上次中断处恢复执行
    """
    failed = get_failed_documents()
    for doc in failed:
        if doc.retry_count < MAX_RETRIES:
            retry_document(doc)
```

---

## 8. CLI 设计

### 8.1 命令结构

```bash
# 主命令
paper-to-rag [OPTIONS] COMMAND [ARGS]...

# 子命令
paper-to-rag scan [SOURCE]           # 扫描并发现 PDF
paper-to-rag extract [FILES]...     # 提取文本（支持多个文件）
paper-to-rag classify [FILES]...     # 分类文档
paper-to-rag index [FILES]...        # 构建索引
paper-to-rag run [SOURCE]            # 完整流水线
paper-to-rag review                  # 查看待复核文档
paper-to-rag rebuild [TOPIC]         # 重建指定主题索引
paper-to-rag search [QUERY]          # 搜索索引（调试用）
```

### 8.2 选项设计

```bash
# 全局选项
--config PATH      # 配置文件路径
--verbose          # 详细输出
--quiet            # 静默模式
--workers N        # 并发数

# run 子命令选项
--topics LIST      # 指定主题（默认全部）
--dry-run          # 模拟运行
--skip-existing    # 跳过已处理文件
--force-reprocess  # 强制重新处理

# extract 子命令选项
--use-ocr          # 强制使用 OCR
--no-ocr           # 禁用 OCR

# classify 子命令选项
--threshold FLOAT  # 置信度阈值
--methods LIST     # 分类方法
```

### 8.3 输出格式

```bash
$ paper-to-rag run ~/Zotero/storage

[████████████████████] 100% Processing PDFs
✓ Discovered 150 PDFs
✓ Extracted 150 documents (145 text, 5 OCR)
✓ Classified 150 documents
  - food_processing: 45
  - food_bioactive: 38
  - llm: 42
  - trading: 15
  - other: 8
  - uncertain: 2
✓ Indexed 2,340 chunks

⚠ Low confidence documents: 2
  → Use 'paper-to-rag review' to review them

Summary:
  Processed: 150 documents
  Failed: 0
  Time: 12m 34s
```

---

## 9. 测试策略

### 9.1 测试数据

准备 3 组测试 PDF：
1. **纯文本 PDF**（10 个）：正常提取测试
2. **扫描 PDF**（5 个）：OCR 测试
3. **混合格式**（5 个）：版面解析测试

### 9.2 测试覆盖

| 模块 | 测试类型 | 覆盖目标 |
|------|----------|----------|
| Discovery | 单元测试 | 文件扫描、哈希计算 |
| Metadata | 集成测试 | Zotero 读取、回退策略 |
| Extraction | 单元测试 | 文本提取、OCR 调用 |
| Classification | 单元测试 | 各分类方法 |
| Indexing | 集成测试 | 向量库操作 |
| CLI | 端到端测试 | 完整流水线 |

### 9.3 验收测试清单

- [ ] 20 个 PDF 全部处理成功
- [ ] 元数据提取准确率 > 90%
- [ ] 分类准确率 > 80%（人工评估）
- [ ] OCR 中文识别率 > 70%
- [ ] 向量检索召回率 > 70%
- [ ] 低置信度文档正确进入 uncertain
- [ ] 支持断点恢复
- [ ] 支持按主题重建索引

---

## 10. 监控与日志

### 10.1 日志级别

| 级别 | 用途 | 示例 |
|------|------|------|
| DEBUG | 详细调试信息 | 函数入口/出口、中间变量 |
| INFO | 正常操作 | 开始处理、完成处理 |
| WARNING | 可恢复问题 | OCR 回退、低置信度 |
| ERROR | 错误但继续 | 单个文件失败 |
| CRITICAL | 严重错误 | 数据库连接失败 |

### 10.2 指标收集

```python
@dataclass
class Metrics:
    total_documents: int = 0
    successful_documents: int = 0
    failed_documents: int = 0
    ocr_documents: int = 0
    total_chunks: int = 0
    processing_time: float = 0
```

### 10.3 报告输出

```json
{
  "run_id": "20260314_100000",
  "start_time": "2026-03-14T10:00:00Z",
  "end_time": "2026-03-14T10:12:34Z",
  "metrics": {
    "total_documents": 150,
    "successful": 148,
    "failed": 2,
    "ocr_used": 5
  },
  "classification_summary": {
    "food_processing": 45,
    "food_bioactive": 38,
    "llm": 42,
    "trading": 15,
    "other": 8,
    "uncertain": 2
  }
}
```
