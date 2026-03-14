# 阶段 1 总结

**日期**: 2026-03-14
**状态**: ✅ 已完成

---

## 完成情况

### 项目初始化 ✅

已创建完整的 Python 项目结构：

| 文件/目录 | 说明 |
|-----------|------|
| `pyproject.toml` | Poetry 配置文件 |
| `src/paper_to_rag/__init__.py` | 包初始化 |
| `src/paper_to_rag/config.py` | 配置管理模块 |
| `src/paper_to_rag/cli.py` | CLI 接口（含所有命令） |
| `src/paper_to_rag/logger.py` | 日志模块 |
| `src/paper_to_rag/utils.py` | 工具函数模块 |
| `tests/__init__.py` | 测试包 |
| `tests/test_utils.py` | 工具函数测试 |
| `configs/config.yaml` | 配置文件模板 |
| `.env.example` | 环境变量模板 |
| `data/centroids/` | 主题中心向量目录 |
| `logs/` | 日志目录 |

### CLI 命令结构 ✅

已实现以下 CLI 命令框架：

```bash
paper-to-rag scan [SOURCE]           # 扫描 PDF
paper-to-rag extract [FILES]...     # 提取文本
paper-to-rag classify [FILES]...     # 分类文档
paper-to-rag index [FILES]...        # 构建索引
paper-to-rag run [SOURCE]            # 完整流水线
paper-to-rag review                  # 查看待复核
paper-to-rag rebuild [TOPIC]         # 重建索引
paper-to-rag search [QUERY]           # 搜索（调试）
```

### 配置系统 ✅

使用 Pydantic 实现了类型安全的配置管理：

- Zotero 配置
- PDF 提取配置
- 分类配置（多方法融合）
- 主题配置（含关键词和中心向量路径）
- 索引配置
- 处理配置
- 日志配置

### POC 测试文档 ✅

已创建完整的 POC 测试指南：

| POC 文档 | 内容 |
|-----------|------|
| `poc_mineru.md` | MinerU 安装和用法 |
| `poc_docling.md` | Docling 安装和用法 |
| `poc_paddleocr.md` | PaddleOCR 中文 OCR 测试 |
| `poc_qdrant.md` | Qdrant + LlamaIndex 集成 |
| `poc_bge_m3.md` | bge-m3 Embedding 测试 |

---

## 配置文件结构

### config.yaml

```yaml
zotero:
  storage_path: "~/Zotero/storage"
  database_path: "~/Zotero/zotero.sqlite"
  metadata_source: "sqlite"

extraction:
  pdf_tool: "mineru"     # 主选
  ocr_tool: "paddleocr"
  ocr_enabled: true
  output_dir: "data/processed"

classification:
  methods: ["keyword", "embedding"]
  confidence_threshold: 0.7
  weights: {keyword: 0.4, embedding: 0.4, llm: 0.2}

topics:
  food_processing: {关键词, centroid_path}
  food_bioactive: {关键词, centroid_path}
  llm: {关键词, centroid_path}
  trading: {关键词, centroid_path}
  other: {关键词, centroid_path}
  uncertain: {关键词, centroid_path}

indexing:
  vector_store: "qdrant"
  embedding_model: "bge-m3"
  reranker_model: "bge-reranker-v2-m3"
  chunk_size: 512
  chunk_overlap: 50

processing:
  max_workers: 4
  max_retries: 3
  skip_existing: true
```

---

## 核心依赖

| 类别 | 包名 | 用途 |
|------|------|------|
| CLI | typer, rich | 命令行界面 |
| 数据处理 | pydantic, python-dotenv | 配置和验证 |
| PDF | pymupdf, mineru, docling | PDF 提取 |
| OCR | paddleocr | 中文 OCR |
| 向量库 | qdrant-client | 向量数据库 |
| RAG | llama-index, sentence-transformers | 框架和嵌入 |
| 工具 | pyyaml, loguru | 配置和日志 |

---

## 下一步行动（阶段 2）

### Zotero 元数据模块

1. **SQLite 读取器**
   - [ ] 解析 zotero.sqlite Schema
   - [ ] 读取 items 和 fields 表
   - [ ] 解析 creators 信息

2. **元数据缓存**
   - [ ] 设计缓存表结构
   - [ ] 实现缓存读写

3. **元数据模型**
   - [ ] 完善 Pydantic 模型
   - [ ] 添加验证逻辑

### PDF 提取模块

1. **提取器接口**
   - [ ] 定义 PDFExtractor 抽象类
   - [ ] 实现 MinerU 适配器
   - [ ] 实现 Docling 备选适配器

2. **文本层检测**
   - [ ] 实现检测逻辑

3. **OCR 集成**
   - [ ] 集成 PaddleOCR
   - [ ] 实现缓存机制

---

## 技术决策确认

| 决策 | 状态 |
|------|------|
| PDF 提取：MinerU | ✅ 确认 |
| OCR：PaddleOCR | ✅ 确认 |
| 向量库：Qdrant | ✅ 确认 |
| RAG 框架：LlamaIndex | ✅ 确认 |
| Embedding：bge-m3 | ✅ 确认 |
| Reranker：bge-reranker-v2-m3 | ✅ 确认 |

---

## 验收标准

### 阶段 1 验收

- [x] 项目目录结构完整
- [x] 配置文件模板创建
- [x] CLI 命令框架实现
- [x] 配置管理模块实现
- [x] POC 测试文档完整
- [x] 依赖配置清晰

### 代码质量

- [x] 使用 Pydantic 类型验证
- [x] 使用 Rich 终端美化
- [x] 模块化设计
- [x] 日志系统集成
- [x] 配置 YAML 支持

---

## 风险与缓解

| 风险 | 缓解措施 |
|------|----------|
| MinerU 未在 PyPI 发布 | 使用源码安装，Docling 作为备选 |
| PaddleOCR 依赖复杂 | 提供详细安装文档 |
| 依赖较多 | 逐步添加，按需安装 |
