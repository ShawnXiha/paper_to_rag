# bge-m3 Embedding POC 测试

## 安装依赖

```bash
pip install sentence-transformers torch
```

## 基本用法

```python
from sentence_transformers import SentenceTransformer

# 加载模型
model = SentenceTransformer("BAAI/bge-m3")

# 生成嵌入
text = "这是一个关于食品发酵工艺的研究论文"
embedding = model.encode(
    text,
    normalize_embeddings=True,  # 归一化
    show_progress_bar=True
)

# 获取维度
print(f"Embedding 维度: {embedding.shape}")  # (1024,)

# 批量编码
texts = [
    "食品发酵工艺研究",
    "大语言模型RAG应用",
    "量化交易策略"
]
embeddings = model.encode(
    texts,
    normalize_embeddings=True,
    show_progress_bar=True
)
```

## 相似度计算

```python
from sentence_transformers import util

# 余弦相似度
def cosine_similarity(vec1, vec2):
    return util.cos_sim(vec1, vec2)

# 批量相似度
corpus_embeddings = model.encode(corpus)
query_embedding = model.encode(query)

scores = util.cos_sim(query_embedding, corpus_embeddings)
```

## LlamaIndex 集成

```python
from llama_index.core import Settings
from llama_index.embeddings import HuggingFaceEmbedding

# 配置嵌入模型
embed_model = HuggingFaceEmbedding(
    model_name="BAAI/bge-m3",
    device="cpu",  # 或 "cuda"
    model_kwargs={"device": "cpu"}
)

# 创建 Settings
settings = Settings(
    embed_model=embed_model,
    chunk_size=512,
    chunk_overlap=50
)

# 构建索引时自动使用嵌入
index = VectorStoreIndex.from_documents(
    documents,
    storage_context=storage_context,
    settings=settings
)
```

## 主题 Centroid 计算

```python
import numpy as np

def compute_topic_centroid(model, topic_keywords, corpus):
    """
    计算主题的中心向量

    Args:
        model: 嵌入模型
        topic_keywords: 主题关键词列表
        corpus: 文档语料库

    Returns:
        np.ndarray: 主题中心向量
    """
    # 找到与关键词相关的文档
    relevant_docs = []
    for doc in corpus:
        if any(keyword in doc for keyword in topic_keywords):
            relevant_docs.append(doc)

    # 计算嵌入
    embeddings = model.encode(relevant_docs)

    # 计算中心（平均）
    centroid = np.mean(embeddings, axis=0)

    return centroid


# 保存中心向量
import json

centroids = {}
for topic, config in topic_configs.items():
    centroid = compute_topic_centroid(model, config.keywords, corpus)
    centroids[topic] = centroid.tolist()

with open("data/centroids/topics.json", "w") as f:
    json.dump(centroids, f, indent=2)
```

## 中文效果测试

### 测试语料

```python
test_texts = {
    "food_processing": [
        "食品发酵过程中的微生物控制",
        "干燥工艺对食品品质的影响",
        "乳液稳定性的研究进展",
    ],
    "food_bioactive": [
        "多肽的抗氧化活性研究",
        "多酚类化合物的提取",
        "益生菌的生物利用度评估",
    ],
    "llm": [
        "Transformer 架构的注意力机制",
        "RAG 系统的检索优化",
        "大语言模型的微调策略",
    ],
    "trading": [
        "量化交易中的因子挖掘",
        "市场微观结构研究",
        "投资组合优化算法",
    ],
}

# 生成嵌入并测试
for topic, texts in test_texts.items():
    embeddings = model.encode(texts)
    print(f"\n{topic}:")
    print(f"  嵌入维度: {embeddings.shape}")
    print(f"  向量范围: [{embeddings.min():.4f}, {embeddings.max():.4f}]")
```

## 测试要点

1. **多语言支持**
   - [ ] 中文嵌入质量
   - [ ] 英文嵌入质量
   - [ ] 混合语言处理
   - [ ] 跨语言相似度

2. **性能测试**
   - [ ] 单句嵌入时间
   - [ ] 批量处理吞吐量
   - [ ] CPU/GPU 性能对比

3. **主题分类效果**
   - [ ] 主题中心计算
   - [ ] 相似度排序准确性
   - [ ] 置信度评估

## 优化建议

1. **使用 GPU**
```python
model = SentenceTransformer(
    "BAAI/bge-m3",
    device="cuda"  # 使用 GPU
)
```

2. **批处理**
```python
# 批量处理更高效
texts = ["text1", "text2", "text3"]
embeddings = model.encode(texts, batch_size=8)
```

3. **结果缓存**
```python
import pickle
from pathlib import Path

def embed_with_cache(model, text, cache_dir="data/cache/embeddings"):
    text_hash = hashlib.md5(text.encode()).hexdigest()
    cache_file = Path(cache_dir) / f"{text_hash}.pkl"

    if cache_file.exists():
        with open(cache_file, "rb") as f:
            return pickle.load(f)

    embedding = model.encode(text)
    with open(cache_file, "wb") as f:
        pickle.dump(embedding, f)

    return embedding
```

## 预期结果

- 中文嵌入质量高
- 跨语言语义理解准确
- 单句嵌入时间 < 100ms（CPU）
- 主题分类准确率 > 80%

## 模型规格

| 规格 | 值 |
|------|-----|
| 模型名称 | BAAI/bge-m3 |
| 维度 | 1024 |
| 最大序列长度 | 8192 |
| 模型大小 | ~2.2 GB |
| 许可证 | Apache 2.0 |
| 支持语言 | 100+ |
