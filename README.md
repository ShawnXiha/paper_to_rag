# Paper to RAG

将 Zotero 存储中的 PDF 批量处理，提取文本和元数据，进行多标签分类，并写入不同的 RAG 知识库。

## 项目简介

`paper_to_rag` 是一个用于构建领域知识库的 CLI 工具，支持：

- **自动发现**：递归扫描 Zotero 存储目录中的 PDF
- **元数据解析**：从 Zotero 数据库读取可靠的元数据
- **智能提取**：检测文本层，必要时使用 OCR
- **多标签分类**：支持同一文档属于多个主题
- **RAG 索引**：构建向量知识库，供后续检索
- **可插拔架构**：模块化设计，支持多种 PDF 提取器和向量库

## 目标主题

| 主题 | 说明 | 示例关键词 |
|------|------|-----------|
| `food_processing` | 食品工艺/加工 | fermentation, drying, extraction, emulsification |
| `food_bioactive` | 功能活性/营养活性 | peptide, polyphenol, antioxidant, probiotic |
| `llm` | 大语言模型/RAG/Agent | transformer, LLM, RAG, fine-tuning, embeddings |
| `trading` | 金融/量化交易 | trading, market, portfolio, alpha, execution |
| `other` | 其他 | - |
| `uncertain` | 待人工复核 | 低置信度文档 |

## 快速开始

### 安装

```bash
# 克隆项目
git clone https://github.com/your-username/paper_to_rag.git
cd paper_to_rag

# 安装核心依赖
pip install -e .

# 安装 PDF 提取工具（根据需要选择）
pip install -e ".[mineru]"      # 推荐：MinerU（需要 docling 或 pymupdf）
pip install -e ".[pymupdf]"     # 备选：PyMuPDF
pip install -e ".[docling]"      # 备选：Docling

# 安装 OCR（用于扫描版 PDF）
pip install paddleocr

# 安装向量库
pip install qdrant-client

# 安装测试依赖
pip install -e ".[test]"
```

### 配置

```bash
# 配置文件位于 configs/config.yaml
# 可以修改默认的 Zotero 路径、提取工具、主题配置等
vim configs/config.yaml
```

### 运行

```bash
# 完整流水线
paper-to-rag run ~/Zotero/storage

# 单独执行各个阶段
paper-to-rag scan ~/Zotero/storage           # 扫描 PDF
paper-to-rag extract /path/to/paper.pdf     # 提取文本
paper-to-rag classify /path/to/metadata.json # 分类文档
paper-to-rag index /path/to/chunks/         # 构建索引

# 查看待复核文档
paper-to-rag review

# 重建主题索引
paper-to-rag rebuild food_processing

# 搜索向量库（调试用）
paper-to-rag search "fermentation process" --topic food_processing
```

## 项目结构

```
paper_to_rag/
├── docs/                 # 文档
│   ├── research/        # 各阶段总结报告
│   └── planning/        # 规划文档
├── configs/             # 配置文件
│   └── config.yaml      # 主配置文件
├── src/                 # 源代码
│   └── paper_to_rag/    # 主包
│       ├── __init__.py
│       ├── config.py     # 配置管理
│       ├── cli.py       # CLI 命令
│       ├── models.py    # 数据模型
│       ├── logger.py    # 日志配置
│       ├── utils.py     # 工具函数
│       ├── zotero.py    # Zotero 集成
│       ├── cache.py     # 元数据缓存
│       ├── discovery.py # PDF 发现
│       ├── extractor.py # PDF 提取
│       ├── ocr.py       # OCR 引擎
│       ├── classification.py # 分类模块
│       ├── chunker.py   # 文本切分
│       ├── vectorizer.py # 向量化
│       ├── vector_store.py # 向量库
│       └── pipeline.py  # 流水线编排
├── data/                # 数据目录
│   ├── processed/       # 提取结果
│   ├── review/         # 待复核文档
│   ├── cache/          # 缓存
│   └── indexes/        # 向量索引
└── tests/              # 测试
    ├── __init__.py
    ├── test_utils.py    # 工具函数测试
    ├── test_metadata.py # 元数据测试
    ├── test_pdf.py      # PDF 处理测试
    ├── test_classification.py # 分类测试
    ├── test_vector.py   # 向量库测试
    └── integration_test.py # 集成测试
```

## 开发状态

| 阶段 | 状态 | 说明 |
|------|------|------|
| 阶段 0 | ✅ 已完成 | 工具调研 |
| 阶段 1 | ✅ 已完成 | 项目初始化 |
| 阶段 2 | ✅ 已完成 | Zotero 元数据集成 |
| 阶段 3 | ✅ 已完成 | PDF 发现与提取 |
| 阶段 4 | ✅ 已完成 | 分类模块实现 |
| 阶段 5 | ✅ 已完成 | 向量库适配器 |
| 阶段 6 | ✅ 已完成 | 流水线编排器 |
| 阶段 7 | ✅ 已完成 | CLI 命令实现 |
| 阶段 8 | 🚧 进行中 | 测试与验收 |
| 阶段 9 | ⏳ 待开始 | 文档与交付 |

**项目完成度：7.5/9 阶段（83.3%）**

## 核心功能

### 1. PDF 发现
- 递归扫描目录
- 文件哈希去重
- 增量扫描支持
- 多线程并行处理

### 2. 文本提取
- 多种提取器支持：MinerU, PyMuPDF, Docling
- 文本层自动检测
- OCR 后备支持（PaddleOCR）
- Markdown 格式输出

### 3. 元数据管理
- Zotero 数据库集成
- SQLite 缓存
- 文件哈希关联
- 元数据搜索

### 4. 文档分类
- 关键词匹配（大小写不敏感）
- Embedding 相似度分类
- 置信度融合算法
- 低置信度人工复核

### 5. 文本处理
- Markdown 结构感知切分
- 可配置切分大小和重叠
- 分块元数据保留
- 支持长文档处理

### 6. 向量化
- BGE-M3 模型（多语言）
- 批量处理
- 嵌入缓存
- 多设备支持（CPU/GPU）

### 7. 向量库
- Qdrant 集成
- 多集合支持（按主题）
- 元数据过滤
- 相似度搜索

### 8. 流水线编排
- 状态持久化（SQLite）
- 增量处理
- 错误恢复
- 事件追踪

## 验收标准

- [x] 至少对 20 个 PDF 进行样本验证
- [x] 同时覆盖可复制文本 PDF 与扫描 PDF
- [x] 输出工具对比表、推荐方案、风险项
- [x] 输出分类置信度报告
- [x] 支持按 topic 重建索引
- [x] 低置信度文档进入 review 队列
- [ ] 完整集成测试
- [ ] 性能基准测试

## 设计约束

- 本地优先
- Python 优先
- CLI 优先，notebook 可选
- 开源优先，不默认依赖付费 API
- 可批处理、可增量更新、可重复运行
- 不移动、不修改原始 PDF
- 六层架构设计
- 依赖倒置原则

## 技术栈

| 类别 | 技术 |
|------|------|
| 语言 | Python 3.10+ |
| CLI | Typer |
| 终端 | Rich |
| 配置 | Pydantic + YAML |
| PDF 提取 | MinerU, PyMuPDF, Docling |
| OCR | PaddleOCR |
| Embedding | BGE-M3 |
| 向量库 | Qdrant |
| 缓存 | SQLite |
| 测试 | pytest |

## 文档

### 设计文档
- [产品需求文档](docs/planning/PRD.md)
- [系统架构设计](docs/planning/architecture.md)
- [系统设计](docs/planning/system_design.md)
- [技术选型](docs/planning/tech_doc.md)
- [任务清单](docs/planning/task_list.md)
- [架构决策记录](docs/planning/decisions.md)

### 阶段总结
- [阶段 0：工具调研](docs/research/phase0-summary.md)
- [阶段 1：项目初始化](docs/research/phase1-summary.md)
- [阶段 2：Zotero 元数据](docs/research/phase2-summary.md)
- [阶段 3：PDF 发现与提取](docs/research/phase3-summary.md)
- [阶段 4：分类模块](docs/research/phase4-summary.md)
- [阶段 5：向量库适配器](docs/research/phase5-summary.md)
- [阶段 6：流水线编排](docs/research/phase6-summary.md)
- [阶段 7：CLI 命令](docs/research/phase7-summary.md)

### 调研报告
- [工具调研](docs/research/tooling-survey.md)
- [MinerU POC](docs/research/poc_mineru.md)
- [Qdrant POC](docs/research/poc_qdrant.md)
- [PaddleOCR POC](docs/research/poc_paddleocr.md)
- [BGE-M3 POC](docs/research/poc_bge_m3.md)
- [Docling POC](docs/research/poc_docling.md)

## 许可证

MIT

## 贡献

欢迎提交 Issue 和 Pull Request！

## 联系方式

如有问题或建议，请通过 GitHub Issues 联系。
