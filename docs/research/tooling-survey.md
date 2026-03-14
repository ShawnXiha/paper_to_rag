# 工具调研报告 (Tooling Survey)

**调研日期**: 2026-03-14
**状态**: 已完成

---

## PDF 提取与版面解析

| 工具 | License | 中文支持 | OCR 能力 | 版面/表格 | 本地运行 | 批处理 | 速度 | 维护状态 | 接入难度 | 备注 |
|------|---------|----------|----------|-----------|----------|--------|------|----------|----------|------|
| Docling | Apache 2.0 | ✅ 好 | ❌ 无 | ✅ 优秀 | ✅ | ✅ | ⚡ 快 | ⭐ 活跃 | ⭐⭐ 中 | IBM开源，版面理解强 |
| Marker | MIT | ⚠️ 一般 | ✅ 有 | ✅ 好 | ✅ | ✅ | ⚡⚡ 很快 | ⭐ 活跃 | ⭐⭐ 简单 | 转换Markdown，速度快 |
| GROBID | Apache 2.0 | ⚠️ 一般 | ❌ 无 | ⭐⭐ 卓越 | ✅ | ⚠️ 慢 | ⭐ 活跃 | ⭐⭐⭐ 复杂 | 学术论文专用 |
| PyMuPDF / pymupdf4llm | AGPL-3.0 | ⚠️ 一般 | ❌ 无 | ⚠️ 一般 | ✅ | ✅ | ⚡⚡ 很快 | ⭐ 活跃 | ⭐ 简单 | 轻量快速，功能有限 |
| pdfplumber | MIT | ⚠️ 一般 | ❌ 无 | ⭐⭐ 专注表格 | ✅ | ✅ | ⚡ 快 | ⭐ 活跃 | ⭐ 简单 | 表格提取强 |
| unstructured | Apache 2.0 | ✅ 好 | ✅ 有 | ✅ 好 | ✅ | ✅ | ⚡ 快 | ⭐ 活跃 | ⭐⭐ 中 | 统一接口，多格式 |
| MinerU | Apache 2.0 | ✅⭐ 优秀 | ✅ 有 | ✅⭐ 优秀 | ✅ | ✅ | ⚡ 快 | ⭐ 活跃 | ⭐⭐ 中 | 中文优化，AI实验室 |

### PDF 提取工具对比详情

#### Docling
- **GitHub**: https://github.com/docling-project/docling
- **项目**: IBM Research 开源
- **特点**:
  - 解析 PDF、DOCX、PPTX 为 Markdown 和 JSON
  - 保留版面结构和元数据
  - 专为 GenAI 优化
  - 完全开源且本地运行
  - 积极开发，由 IBM Research 支持
- **优势**: 版面理解能力强，结构化输出好
- **劣势**: 新项目，生态仍在发展中

#### Marker
- **GitHub**: https://github.com/datalab-to/marker
- **作者**: Vik Paruchuri
- **特点**:
  - 将 PDF 转换为 Markdown、JSON、HTML
  - 支持多种格式：PDF、图片、PPTX、DOCX、XLSX、HTML、EPUB
  - 速度比 Nougat 快 10 倍
  - 优化用于书籍和科学论文
- **优势**: 速度快，输出质量高，易用
- **劣势**: 表格处理可能不如专门工具

#### GROBID
- **GitHub**: https://github.com/grobidOrg/grobid
- **项目**: GeneRation Of BIbliographic Data
- **特点**:
  - 机器学习驱动的学术 PDF 解析器
  - 将 PDF 转换为结构化 XML/TEI 格式
  - 专门提取元数据、引用、术语
  - CORE + GROBID 已处理 3400 万篇论文
- **优势**: 学术文献专用，结构化程度高，元数据提取强
- **劣势**: 部署复杂（需要 Java 服务器），速度较慢

#### PyMuPDF / pymupdf4llm
- **GitHub**: https://github.com/pymupdf/PyMuPDF
- **项目**: MuPDF 的 Python 绑定
- **特点**:
  - 高性能 PDF 库，用于数据提取、分析、转换
  - pymupdf4llm 专为 LLM 应用优化
  - 轻量快速
  - 支持文本、图片、元数据提取
- **优势**: 极快，轻量，Python 原生
- **劣势**: 版面理解能力有限，表格处理一般

#### pdfplumber
- **GitHub**: https://github.com/jsvine/pdfplumber
- **特点**:
  - 从 PDF 中提取详细信息：每个字符、矩形、线条
  - 专注于表格提取
  - 可视化调试功能
  - 支持复杂表格布局和嵌套表格
- **优势**: 表格提取能力强，可视化调试
- **劣势**: 文本提取需要配置，速度较慢

#### unstructured
- **GitHub**: https://github.com/Unstructured-IO/unstructured
- **特点**:
  - 统一的 PDF、HTML、Word 文档处理接口
  - 支持提取标题、表格、图片、文本
  - 64+ 文件格式支持
  - 为 GenAI 准备输入
- **优势**: 统一接口，多格式支持，生态丰富
- **劣势**: 某些特定格式可能不如专门工具

#### MinerU
- **GitHub**: https://github.com/opendatalab/MinerU
- **项目**: 上海人工智能实验室 OpenDataLab
- **特点**:
  - 一站式 PDF 文档解析工具
  - 原生支持文本 PDF 的多语言识别
  - 大幅减少解析幻觉
  - 包含 Magic-PDF 和 Magic-Doc
  - 专为中文文档优化
- **优势**: 中文支持优秀，国内团队，文档完善
- **劣势**: 相对较新，依赖较多模型

---

## OCR 工具

| 工具 | License | 中文支持 | 准确率 | 速度 | 本地运行 | 维护状态 | 接入难度 | 备注 |
|------|---------|----------|--------|------|----------|----------|----------|------|
| PaddleOCR | Apache 2.0 | ✅⭐ 优秀 | ✅⭐ 高 | ⚡ 快 | ✅ | ⭐ 活跃 | ⭐⭐ 中 | 百度开源，多语言 |
| OCRmyPDF | MPL-2.0 | ⚠️ 取决后端 | ⚠️ 一般 | ⚠️ 慢 | ✅ | ⭐ 活跃 | ⭐ 简单 | Tesseract 包装器 |
| Tesseract | Apache 2.0 | ⚠️ 一般 | ⚠️ 一般 | ⚠️ 慢 | ✅ | ⭐ 活跃 | ⭐⭐ 中 | 老牌 OCR |

### OCR 工具对比详情

#### PaddleOCR
- **GitHub**: https://github.com/PaddlePaddle/PaddleOCR
- **项目**: 百度 PaddlePaddle
- **特点**:
  - 单模型支持 5 种文本类型（简中、繁中、英文、日文、拼音）
  - PP-OCRv5 准确率提升 13%
  - PP-OCRv3-VL 支持 109+ 语言
  - 轻量级工具包
- **优势**: 中文识别优秀，持续更新，准确率高
- **劣势**: 依赖 Paddle 框架，模型较大

#### OCRmyPDF
- **GitHub**: https://github.com/ocrmypdf/OCRmyPDF
- **特点**:
  - 为扫描 PDF 添加 OCR 文本层
  - 使用 Tesseract 4.1.1+ 作为后端
  - 生成可搜索的 PDF/A 文件
  - Python 包装器
- **优势**: 简单易用，自动化处理
- **劣势**: 准确率取决于 Tesseract，速度较慢

#### Tesseract
- **GitHub**: https://github.com/tesseract-ocr/tesseract
- **项目**: Google 开源 OCR
- **特点**:
  - 老牌 OCR 引擎
  - 支持 100+ 语言
  - Python 绑定 (pytesseract)
- **优势**: 语言支持广泛，生态成熟
- **劣势**: 中文效果一般，需要训练优化

---

## RAG 向量库

| 工具 | License | 本地运行 | 多 collection | Python API | 维护状态 | 接入难度 | 备注 |
|------|---------|----------|---------------|------------|----------|----------|------|
| Qdrant | Apache 2.0 | ✅ | ✅ | ✅ | ⭐⭐ 非常活跃 | ⭐⭐ 中 | Rust 编写，高性能 |
| Chroma | Apache 2.0 | ✅ | ✅ | ✅ | ⭐⭐ 非常活跃 | ⭐ 简单 | Python 原生，易用 |
| FAISS | MIT | ✅ | ⚠️ 需自己实现 | ✅ | ⭐ 活跃 | ⭐⭐⭐ 复杂 | Meta，高性能 |
| Milvus | Apache 2.0 | ✅ | ✅ | ✅ | ⭐⭐ 非常活跃 | ⭐⭐ 中 | 分布式，云原生 |

### RAG 框架集成

| 框架 | 向量库支持 | 中文文档 | 维护状态 | 接入难度 | 备注 |
|------|-----------|----------|----------|----------|------|
| LlamaIndex | ✅ 广泛 | ✅ | ⭐⭐ 非常活跃 | ⭐⭐ 中 | LLM 优化，灵活 |
| LangChain | ✅ 广泛 | ⚠️ 一般 | ⭐⭐ 非常活跃 | ⭐⭐ 中 | 生态最丰富 |
| Haystack | ✅ 广泛 | ⚠️ 一般 | ⭐ 活跃 | ⭐⭐ 中 | 深度搜索专注 |

### RAG 向量库对比详情

#### Qdrant
- **GitHub**: https://github.com/qdrant/qdrant
- **特点**:
  - Rust 编写的高性能向量数据库
  - 支持 Python 和 JavaScript 客户端
  - 统一检索（向量 + 全文）
  - 1GB 永久免费
  - 支持过滤、混合检索
- **优势**: 性能高，易于使用，活跃社区
- **劣势**: 相对较新（2022年）

#### Chroma
- **GitHub**: https://github.com/chroma-core/chroma
- **特点**:
  - AI 原生的开源嵌入数据库
  - 轻量级，易于安装
  - 支持向量、全文、元数据检索
  - Python 原生
- **优势**: 最简单易用，快速原型开发
- **劣势**: 大规模性能可能不如 Qdrant

#### FAISS
- **GitHub**: https://github.com/facebookresearch/faiss
- **项目**: Facebook AI Similarity Search
- **特点**:
  - 高效相似度搜索和聚类库
  - 支持 CPU 和 GPU
  - 超大规模向量集支持
  - Meta 维护
- **优势**: 性能最强，支持超大规模
- **劣势**: 不是完整数据库，需要自己实现元数据管理

#### Milvus
- **GitHub**: https://github.com/milvus-io/milvus
- **项目**: Zilliz 开发，云原生
- **特点**:
  - 为规模构建的高性能向量数据库
  - 支持 10 亿级向量
  - 分布式架构
  - 云原生设计（Kubernetes）
- **优势**: 企业级，可扩展，支持超大规模
- **劣势**: 部署复杂，对于小规模项目过重

---

## Embedding / Reranker

| 模型 | 维度 | 多语言支持 | 中文效果 | 本地运行 | 模型大小 | 备注 |
|------|------|-----------|----------|----------|----------|------|
| bge-m3 | 1024 | ✅ 100+ | ✅⭐ 好 | ✅ | ~2.2GB | 多粒度、多功能 |
| gte-large | 1024 | ⚠️ 英语为主 | ✅ 好 (有中文版本) | ✅ | ~1.3GB | 阿里通义模型 |
| jina-embeddings-v2 | 768 | ✅ 100+ | ✅ 好 | ✅ | ~500MB | 性价比高 |

### Reranker

| 模型 | 中文支持 | 准确率 | 速度 | 本地运行 | 模型大小 | 备注 |
|------|----------|--------|------|----------|----------|------|
| bge-reranker-large | ✅ 中英 | ✅⭐ 高 | ⚠️ 慢 | ✅ | ~1.1GB | 效果好但较慢 |
| bge-reranker-v2-m3 | ✅ 中英 | ✅ 好 | ⚡ 快 | ✅ | 轻量 | 新版本，更快 |

### Embedding/Reranker 对比详情

#### bge-m3
- **HuggingFace**: https://huggingface.co/BAAI/bge-m3
- **项目**: 北京智源人工智能研究院 (BAAI)
- **特点**:
  - Multi-Functionality：支持密集、多向量、稀疏检索
  - Multi-Linguality：支持 100+ 语言
  - Multi-Granularity：8192 token 上下文窗口
  - 跨语言语义空间
- **优势**: 多语言支持好，功能全面，中文效果优秀
- **劣势**: 模型较大

#### gte
- **HuggingFace**: https://huggingface.co/collections/Alibaba-NLP/gte-models
- **项目**: 阿里通义实验室
- **特点**:
  - 大规模相关性文本对训练
  - 通用文本嵌入模型
  - 有中文专用版本 (gte-large-zh, gte-small-zh)
  - MTEB/CMTEB 基准测试
- **优势**: 有中文专门版本，阿里背景
- **劣势**: 中文版本可能不如 bge-m3

#### jina embeddings
- **项目**: Jina AI
- **特点**:
  - 轻量级模型
  - 性价比高
  - 支持 100+ 语言
  - 部署简单
- **优势**: 轻量快速，易于部署
- **劣势**: 可能不如大模型准确

#### bge-reranker-large
- **HuggingFace**: https://huggingface.co/BAAI/bge-reranker-large
- **项目**: BAAI
- **特点**:
  - 交叉编码器模型
  - 比嵌入模型更准确
  - 中英文支持
  - 建议用于 top-k 文档重排
- **优势**: 准确率高，中英双语
- **劣势**: 推理较慢 (~2s)

---

## 推荐方案

### PDF 提取与版面解析

**需求摘要**:
- 处理中文学术 PDF
- 提取文本、表格、公式
- 输出 Markdown + JSON
- 本地运行，批处理

**备选方案**:
1. Docling - IBM 新工具，版面理解强
2. MinerU - 中文优化，功能全面
3. Marker - 速度快，Markdown 输出好
4. unstructured - 统一接口

**推荐方案**: **MinerU**
- **推荐理由**:
  - 由上海 AI 实验室开发，中文支持优秀
  - 一站式解决方案，包含 PDF-Extract-Kit
  - 支持表格、公式、文字与图片提取
  - 直接转换为 Markdown/JSON
  - 原生支持多语言文本 PDF 识别

**备选**: Docling（作为 MinerU 的补充，处理复杂版面）

**风险与未知项**:
- MinerU 相对较新，长期稳定性待验证
- 依赖模型较多，下载和部署可能较慢

**下一步**:
- POC 测试 MinerU 和 Docling
- 评估中文学术 PDF 的提取质量
- 确定最终选择

---

### OCR

**需求摘要**:
- 中文识别准确率高
- 本地运行
- 可批量处理
- 结果可缓存

**备选方案**:
1. PaddleOCR - 中文优秀
2. Tesseract - 老牌，多语言
3. OCRmyPDF - Tesseract 包装器

**推荐方案**: **PaddleOCR**
- **推荐理由**:
  - 百度开源，中文识别准确率高
  - PP-OCRv5 相比 v3 准确率提升 13%
  - 支持 109+ 语言
  - 轻量级，易于集成

**备选**: Tesseract（用于非中文文档）

**风险与未知项**:
- 模型较大 (~200MB+)
- 需要安装 Paddle 框架

**下一步**:
- 测试 PaddleOCR 中文学术 PDF 识别效果
- 评估与 MinerU 的集成

---

### RAG 向量库与框架

**需求摘要**:
- 单库多 collection 支持
- Python API 易用
- 本地运行
- 足够处理 1000+ 文档

**备选方案**:
1. Qdrant - 高性能，易用
2. Chroma - 最简单
3. FAISS - 性能最强但复杂
4. Milvus - 企业级但过重

**推荐方案**: **Qdrant + LlamaIndex**
- **向量库推荐 Qdrant**:
  - Rust 编写，性能高
  - Python 客户端完善
  - 支持多 collection
  - 易于本地部署
  - 活跃社区

- **框架推荐 LlamaIndex**:
  - 专为 LLM 优化
  - RAG 场景最佳
  - 中文文档质量较高
  - 灵活的检索抽象

**备选**: Chroma（如果追求极致简单）

**风险与未知项**:
- Qdrant 相对较新
- LlamaIndex 学习曲线

**下一步**:
- POC 测试 Qdrant + LlamaIndex
- 评估检索质量和性能

---

### Embedding / Reranker

**需求摘要**:
- 中英文双语支持
- 高质量 embedding
- 可本地运行
- 中文效果好

**备选方案**:
1. bge-m3 - 多功能多语言
2. gte-large - 阿里模型
3. jina-embeddings - 轻量快速

**推荐方案**: **bge-m3**
- **推荐理由**:
  - 支持 100+ 语言
  - 跨语言语义空间
  - 多粒度、多功能
  - 中文效果在开源中领先
  - 智源研究院背景

**Reranker 推荐**: **bge-reranker-v2-m3**
- **推荐理由**:
  - 比 large 版本更快
  - 轻量级
  - 中英文支持

**风险与未知项**:
- bge-m3 模型较大 (~2.2GB)
- 需要较大的内存

**下一步**:
- 测试 bge-m3 中文 embedding 质量
- 评估 bge-reranker 效果

---

## 调研进度

- [x] PDF 提取工具调研完成
- [x] OCR 工具调研完成
- [x] RAG 向量库调研完成
- [x] Embedding/Reranker 调研完成
- [x] 推荐方案确定
- [x] 风险评估完成

---

## 技术栈总结

| 组件 | 推荐选择 | License | 备注 |
|------|-----------|---------|------|
| PDF 提取 | MinerU (主) + Docling (备选) | Apache 2.0 | 中文优先 |
| OCR | PaddleOCR | Apache 2.0 | 中文优秀 |
| 向量库 | Qdrant | Apache 2.0 | 高性能易用 |
| RAG 框架 | LlamaIndex | Apache 2.0 | LLM 优化 |
| Embedding | bge-m3 | Apache 2.0 | 100+ 语言 |
| Reranker | bge-reranker-v2-m3 | Apache 2.0 | 轻量快速 |

---

## 参考资料

### PDF 提取工具
- Docling: https://github.com/docling-project/docling
- Marker: https://github.com/datalab-to/marker
- GROBID: https://github.com/grobidOrg/grobid
- PyMuPDF: https://github.com/pymupdf/PyMuPDF
- pdfplumber: https://github.com/jsvine/pdfplumber
- unstructured: https://github.com/Unstructured-IO/unstructured
- MinerU: https://github.com/opendatalab/MinerU

### OCR 工具
- PaddleOCR: https://github.com/PaddlePaddle/PaddleOCR
- OCRmyPDF: https://github.com/ocrmypdf/OCRmyPDF
- Tesseract: https://github.com/tesseract-ocr/tesseract

### 向量库
- Qdrant: https://github.com/qdrant/qdrant
- Chroma: https://github.com/chroma-core/chroma
- FAISS: https://github.com/facebookresearch/faiss
- Milvus: https://github.com/milvus-io/milvus

### Embedding/Reranker
- bge-m3: https://huggingface.co/BAAI/bge-m3
- gte-large: https://huggingface.co/thenlper/gte-large
- jina embeddings: https://jina.ai/embeddings
- bge-reranker-large: https://huggingface.co/BAAI/bge-reranker-large
- bge-reranker-v2-m3: https://huggingface.co/BAAI/bge-reranker-v2-m3

### RAG 框架
- LlamaIndex: https://github.com/run-llama/llama_index
- LangChain: https://github.com/langchain-ai/langchain
