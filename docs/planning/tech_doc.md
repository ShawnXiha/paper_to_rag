# 技术选型文档 (Tech Doc)

## 1. 核心技术栈

| 组件 | 推荐选择 | 备选方案 | 状态 | License |
|------|----------|----------|------|---------|
| PDF 提取 | **MinerU** (主) + Docling (备选) | Docling, Marker, GROBID, PyMuPDF, pdfplumber, unstructured | ✅ 已确定 | Apache 2.0 |
| OCR | **PaddleOCR** | OCRmyPDF, Tesseract | ✅ 已确定 | Apache 2.0 |
| 向量库 | **Qdrant** | Chroma, FAISS, Milvus | ✅ 已确定 | Apache 2.0 |
| RAG 框架 | **LlamaIndex** | LangChain, Haystack | ✅ 已确定 | Apache 2.0 |
| Embedding | **bge-m3** | gte, jina embeddings | ✅ 已确定 | Apache 2.0 |
| Reranker | **bge-reranker-v2-m3** | bge-reranker-large | ✅ 已确定 | Apache 2.0 |
| LLM（可选） | **Ollama** | vLLM, OpenAI, Anthropic | 🔶 待确认 | MIT |

---

## 2. 确定技术栈

### 2.1 Python 依赖

```toml
[tool.poetry.dependencies]
python = "^3.10"

# CLI
typer = { extras = ["all"], version = "^0.9" }
rich = "^13.7"

# 数据处理
pydantic = "^2.5"
python-dotenv = "^1.0"

# 数据库
sqlalchemy = "^2.0"

# 并发
asyncio = "*"  # 内置
concurrent-futures = "*"  # 内置

# 配置
pyyaml = "^6.0"
tomli = "^2.0"

# 工具
tqdm = "^4.66"
loguru = "^0.7"

[tool.poetry.dev-dependencies]
pytest = "^7.4"
pytest-asyncio = "^0.21"
pytest-cov = "^4.1"
black = "^23.12"
ruff = "^0.1"
mypy = "^1.7"
```

---

## 3. 待调研技术方向详细说明

### 3.1 PDF 提取与版面解析

| 工具 | 项目地址 | 特点 | 适用场景 |
|------|----------|------|----------|
| Docling | https://github.com/DS4SD/docling | IBM 开源，支持复杂版面 | 学术论文、技术文档 |
| Marker | https://github.com/VikParuchuri/marker | 转换为 Markdown | 通用 PDF |
| GROBID | https://github.com/kermitt2/grobid | 学术论文专用 | 科研文献 |
| PyMuPDF | https://github.com/pymupdf/python_bindings | 快速、轻量 | 简单文本提取 |
| pymupdf4llm | https://github.com/pymupdf/pymupdf4llm | PyMuPDF 的 LLM 优化版 | LLM 应用 |
| pdfplumber | https://github.com/jsvine/pdfplumber | 专注表格 | 含大量表格的 PDF |
| unstructured | https://github.com/Unstructured-IO/unstructured | 多格式统一接口 | 多种文档类型 |
| MinerU | https://github.com/opendatalab/MinerU | 国内项目，中文支持好 | 中文文档 |

**调研重点**：
- 中文支持能力
- 表格提取质量
- 数学公式处理
- API 易用性
- 性能

---

### 3.2 OCR 工具

| 工具 | 项目地址 | 特点 | 适用场景 |
|------|----------|------|----------|
| PaddleOCR | https://github.com/PaddlePaddle/PaddleOCR | 百度开源，中文优秀 | 中文文档 |
| OCRmyPDF | https://github.com/ocrmypdf/OCRmyPDF | Tesseract 封装，添加文本层 | 批量处理 |
| Tesseract | https://github.com/tesseract-ocr/tesseract | 老牌 OCR | 多语言 |

**调研重点**：
- 中文识别准确率
- 处理速度
- 资源占用
- API 易用性

---

### 3.3 RAG 向量库

| 工具 | 项目地址 | 特点 | 适用场景 |
|------|----------|------|----------|
| Qdrant | https://github.com/qdrant/qdrant | Rust 编写，高性能 | 本地/云端 |
| Chroma | https://github.com/chroma-core/chroma | Python 原生，简单易用 | 快速原型 |
| FAISS | https://github.com/facebookresearch/faiss | Meta 开源，最老牌 | 大规模检索 |
| Milvus | https://github.com/milvus-io/milvus | 企业级，分布式 | 大规模生产 |

**调研重点**：
- 多 collection 支持
- Python API 质量
- 本地部署难度
- 性能

---

### 3.4 RAG 框架

| 框架 | 项目地址 | 特点 | 适用场景 |
|------|----------|------|----------|
| LlamaIndex | https://github.com/run-llama/llama_index | LLM 优化，灵活 | LLM 应用 |
| LangChain | https://github.com/langchain-ai/langchain | 生态最丰富 | 通用 LLM |
| Haystack | https://github.com/deepset-ai/haystack | 深度搜索专注 | 传统检索 |

**调研重点**：
- 向量库集成度
- 文档处理能力
- 中文文档质量
- 学习曲线

---

### 3.5 Embedding 模型

| 模型 | 项目地址 | 维度 | 多语言 | 特点 |
|------|----------|------|--------|------|
| bge-m3 | https://huggingface.co/BAAI/bge-m3 | 1024 | 是 | 多粒度、多功能 |
| gte-base | https://huggingface.co/thenlper/gte-base | 768 | 否 | 高质量 |
| jina-embeddings-v2 | https://huggingface.co/jinaai | 768 | 是 | 性价比高 |

**调研重点**：
- 中文效果
- 本地运行可行性
- 推理速度
- 模型大小

---

### 3.6 Reranker 模型

| 模型 | 项目地址 | 中文 | 特点 |
|------|----------|------|------|
| bge-reranker | https://huggingface.co/BAAI/bge-reranker-large | 是 | 效果好 |

---

## 4. 版本要求

| 依赖 | 最低版本 | 推荐版本 | 说明 |
|------|----------|----------|------|
| Python | 3.10 | 3.11+ | 3.12 兼容性待验证 |
| Poetry | 1.7 | 1.8+ | 依赖管理 |

---

## 5. 环境配置

### 5.1 Python 版本

```bash
python --version  # 期望 >= 3.10
```

### 5.2 依赖安装

```bash
# 使用 Poetry（推荐）
poetry install

# 或使用 pip
pip install -r requirements.txt
```

### 5.3 环境变量

```bash
# .env 文件
ZOTERO_STORAGE_PATH=~/Zotero/storage
ZOTERO_DATABASE_PATH=~/Zotero/zotero.sqlite
VECTOR_DB_PATH=data/indexes/qdrant
LOG_LEVEL=INFO
```

---

## 6. 开发工具

| 工具 | 版本 | 用途 |
|------|------|------|
| pytest | 7.4+ | 单元测试 |
| black | 23.12+ | 代码格式化 |
| ruff | 0.1+ | Linting |
| mypy | 1.7+ | 类型检查 |

---

## 7. 部署要求

### 7.1 硬件要求

| 场景 | CPU | 内存 | 磁盘 | GPU |
|------|-----|------|------|-----|
| 最小配置 | 4核 | 8GB | 50GB | 可选 |
| 推荐配置 | 8核+ | 16GB+ | 100GB+ | 推荐（OCR/Embedding） |

### 7.2 软件要求

| 软件 | 版本 | 说明 |
|------|------|------|
| Python | 3.10+ | - |
| SQLite | 3.x | Python 内置 |
| Docker | 可选 | 向量库容器化部署 |

---

## 8. 安全考虑

1. **API 密钥管理**：使用环境变量或密钥管理工具
2. **文件权限**：确保 PDF 存储路径可读
3. **向量库安全**：本地部署，避免暴露到公网
4. **日志脱敏**：敏感信息不记录

---

## 9. 性能优化方向

| 组件 | 优化方向 | 优先级 |
|------|----------|--------|
| PDF 提取 | 批量处理、缓存 | HIGH |
| OCR | 多进程、GPU 加速 | HIGH |
| Embedding | 批量推理、缓存 | MEDIUM |
| 向量检索 | 索引优化、查询缓存 | LOW |

---

## 10. 技术债务追踪

| ID | 描述 | 优先级 | 计划时间 | 状态 |
|----|------|--------|----------|------|
| TD-001 | 确定技术栈 | P0 | 阶段 0 | ✅ 完成 |
| TD-002 | 完善工具调研 | P0 | 阶段 0 | ✅ 完成 |
| TD-003 | POC 测试 MinerU 和 Docling | P0 | 阶段 1 | 🔶 待执行 |
| TD-004 | POC 测试 Qdrant + LlamaIndex | P0 | 阶段 1 | 🔶 待执行 |
| TD-005 | 测试 PaddleOCR 中文效果 | P0 | 阶段 1 | 🔶 待执行 |
| TD-006 | 测试 bge-m3 中文 embedding | P0 | 阶段 1 | 🔶 待执行 |
| TD-007 | 性能基准测试 | P2 | 阶段 7 | ⚪ 未开始 |

> ✅ = 已完成 | 🔶 = 待执行 | ⚪ = 未开始
