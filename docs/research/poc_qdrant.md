# Qdrant + LlamaIndex POC 测试

## 安装依赖

```bash
pip install qdrant-client llama-index llama-index-vector-stores-qdrant
```

## Qdrant 基本用法

### 创建客户端

```python
from qdrant_client import QdrantClient

# 本地部署
client = QdrantClient(url="http://localhost:6333")

# 内存模式（测试用）
from qdrant_client.models import Distance, VectorParams, PointStruct
client = QdrantClient(":memory:")
```

### 创建 Collection

```python
from qdrant_client.models import Distance, VectorParams

client.create_collection(
    collection_name="food_processing",
    vectors_config=VectorParams(
        size=1024,  # bge-m3 维度
        distance=Distance.COSINE
    )
)
```

### 插入数据

```python
from qdrant_client.models import PointStruct

points = [
    PointStruct(
        id=1,
        vector=[0.1, 0.2, ...],  # 1024 维向量
        payload={
            "title": "Paper Title",
            "content": "chunk content",
            "topic": "food_processing"
        }
    )
]

client.upsert(
    collection_name="food_processing",
    points=points
)
```

### 搜索

```python
search_result = client.search(
    collection_name="food_processing",
    query_vector=[0.1, 0.2, ...],
    limit=5,
    query_filter={
        "must": [
            {"key": "topic", "match": {"value": "food_processing"}}
        ]
    }
)
```

## LlamaIndex 集成

```python
from llama_index.core import VectorStoreIndex, Document
from llama_index.vector_stores.qdrant import QdrantVectorStore

# 创建向量存储
vector_store = QdrantVectorStore(
    collection_name="food_processing",
    client=client
)

# 创建文档
documents = [
    Document(
        text="Document content",
        metadata={
            "title": "Paper Title",
            "author": ["Author A", "Author B"],
            "year": 2024
        }
    )
]

# 构建索引
index = VectorStoreIndex.from_documents(
    documents,
    storage_context=storage_context,
    vector_store=vector_store
)

# 搜索
query_engine = index.as_query_engine()
response = query_engine.query("food fermentation process")
```

## 多主题 Collection 策略

### 方案 A：独立 Collection

```python
# 每个主题独立 collection
collections = [
    "food_processing",
    "food_bioactive",
    "llm",
    "trading",
    "other",
    "uncertain"
]

for collection in collections:
    client.create_collection(
        collection_name=collection,
        vectors_config=VectorParams(size=1024, distance=Distance.COSINE)
    )
```

### 方案 B：单一 Collection + 元数据过滤

```python
# 使用 metadata.topic 字段区分
client.create_collection(
    collection_name="documents",
    vectors_config=VectorParams(size=1024, distance=Distance.COSINE)
)

# 搜索特定主题
search_result = client.search(
    collection_name="documents",
    query_vector=query_vector,
    query_filter={
        "must": [
            {"key": "topic", "match": {"value": "food_processing"}}
        ]
    }
)
```

**推荐**：方案 A（独立 Collection）更清晰，便于管理。

## 测试要点

1. **Qdrant 部署**
   - [ ] 本地 Docker 部署
   - [ ] Python 客户端连接
   - [ ] 性能测试

2. **LlamaIndex 集成**
   - [ ] 文档索引创建
   - [ ] 元数据保留
   - [ ] 搜索功能

3. **多主题支持**
   - [ ] 独立 Collection 创建
   - [ ] 按主题检索
   - [ ] 跨主题检索

## 启动 Qdrant（Docker）

```bash
docker run -p 6333:6333 \
    -v $(pwd)/data:/qdrant/storage \
    qdrant/qdrant:latest
```

## 预期结果

- 成功创建多个 Collection
- 正确存储和检索向量
- 元数据过滤工作正常
- 检索响应时间 < 100ms
