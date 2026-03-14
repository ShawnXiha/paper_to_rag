# Paper to RAG - 项目总结

**项目名称**: Paper to RAG
**版本**: 0.1.0
**日期**: 2026-03-14
**状态**: 🚧 阶段 8 完成，阶段 9 进行中

---

## 项目概述

`Paper to RAG` 是一个用于构建领域知识库的 CLI 工具，能够：
- 自动扫描 Zotero 存储中的 PDF 文件
- 提取文本和元数据
- 进行多标签分类
- 构建向量知识库供检索

## 项目统计

### 代码规模

| 指标 | 数量 |
|------|------|
| 总代码行数 | 5,662+ |
| 源代码文件 | 16 |
| 测试文件 | 6 |
| 测试用例 | 55+ |
| 配置文件 | 5+ |
| 文档文件 | 16+ |

### 文件分布

| 模块 | 文件 | 代码行数 | 说明 |
|------|------|---------|------|
| 流水线编排 | pipeline.py | 516 | 核心业务流程 |
| 集成测试 | integration_test.py | 550 | 端到端测试 |
| PDF 提取 | extractor.py | 393 | 多种提取器 |
| 分类模块 | classification.py | 401 | 关键词+Embedding |
| 向量库 | vector_store.py | 373 | Qdrant 集成 |
| 缓存 | cache.py | 370 | SQLite 元数据缓存 |
| Zotero 集成 | zotero.py | 363 | 数据库读取 |
| CLI | cli.py | 340 | Typer 命令行 |
| 向量化 | vectorizer.py | 269 | BGE-M3 模型 |
| 数据模型 | models.py | 264 | Pydantic 模型 |
| PDF 发现 | discovery.py | 256 | 目录扫描 |
| 文本切分 | chunker.py | 254 | Markdown 切分 |
| OCR | ocr.py | 194 | PaddleOCR 集成 |
| 配置 | config.py | 152 | YAML 配置管理 |
| 分类测试 | test_classification.py | 216 | 单元测试 |
| 向量测试 | test_vector.py | 163 | 单元测试 |
| PDF 测试 | test_pdf.py | 158 | 单元测试 |
| 元数据测试 | test_metadata.py | 132 | 单元测试 |
| 工具测试 | test_utils.py | 70 | 单元测试 |
| 初始化 | __init__.py | 112 | 模块导出 |

---

## 阶段完成情况

| 阶段 | 名称 | 状态 | 完成度 |
|------|------|------|--------|
| 阶段 0 | 工具调研 | ✅ 完成 | 100% |
| 阶段 1 | 项目初始化 | ✅ 完成 | 100% |
| 阶段 2 | Zotero 元数据 | ✅ 完成 | 100% |
| 阶段 3 | PDF 发现与提取 | ✅ 完成 | 100% |
| 阶段 4 | 分类模块 | ✅ 完成 | 100% |
| 阶段 5 | 向量库适配器 | ✅ 完成 | 100% |
| 阶段 6 | 流水线编排 | ✅ 完成 | 100% |
| 阶段 7 | CLI 命令 | ✅ 完成 | 100% |
| 阶段 8 | 测试与验收 | ✅ 完成 | 100% |
| 阶段 9 | 文档与交付 | 🚧 进行中 | 20% |

**总体完成度**: 82%

---

## 核心功能

### 1. PDF 发现 (`discovery.py`)
- 递归扫描目录
- 文件哈希去重
- 增量扫描支持
- 多线程并行处理

### 2. 文本提取 (`extractor.py`)
- 多种提取器：MinerU, PyMuPDF, Docling
- 文本层自动检测
- OCR 后备支持（PaddleOCR）
- Markdown 格式输出

### 3. 元数据管理 (`zotero.py`, `cache.py`)
- Zotero 数据库集成
- SQLite 缓存
- 文件哈希关联
- 元数据搜索

### 4. 文档分类 (`classification.py`)
- 关键词匹配（大小写不敏感）
- Embedding 相似度分类
- 置信度融合算法
- 低置信度人工复核

### 5. 文本处理 (`chunker.py`)
- Markdown 结构感知切分
- 可配置切分大小和重叠
- 分块元数据保留
- 支持长文档处理

### 6. 向量化 (`vectorizer.py`)
- BGE-M3 模型（多语言）
- 批量处理
- 嵌入缓存
- 多设备支持（CPU/GPU）

### 7. 向量库 (`vector_store.py`)
- Qdrant 集成
- 多集合支持（按主题）
- 元数据过滤
- 相似度搜索

### 8. 流水线编排 (`pipeline.py`)
- 状态持久化（SQLite）
- 增量处理
- 错误恢复
- 事件追踪

---

## 技术架构

### 六层架构

```
┌─────────────────────────────────────────┐
│  CLI 层 (cli.py)                     │
└──────────────┬──────────────────────┘
               │
┌──────────────▼──────────────────────┐
│  编排层 (pipeline.py)                │
└──────────────┬──────────────────────┘
               │
┌──────────────▼──────────────────────┐
│  业务层                              │
│  - 分类 (classification.py)         │
│  - 切分 (chunker.py)               │
│  - 向量化 (vectorizer.py)           │
└──────────────┬──────────────────────┘
               │
┌──────────────▼──────────────────────┐
│  数据层                              │
│  - 发现 (discovery.py)               │
│  - 提取 (extractor.py)              │
│  - OCR (ocr.py)                     │
└──────────────┬──────────────────────┘
               │
┌──────────────▼──────────────────────┐
│  存储层                              │
│  - 向量库 (vector_store.py)          │
│  - 缓存 (cache.py)                  │
│  - Zotero (zotero.py)              │
└──────────────┬──────────────────────┘
               │
┌──────────────▼──────────────────────┐
│  基础层                              │
│  - 配置 (config.py)                 │
│  - 日志 (logger.py)                 │
│  - 模型 (models.py)                │
│  - 工具 (utils.py)                 │
└──────────────────────────────────────┘
```

### 设计原则

- **依赖倒置**: 高层模块不依赖低层模块，都依赖于抽象
- **单一职责**: 每个模块只负责一个功能
- **开放封闭**: 对扩展开放，对修改封闭
- **接口隔离**: 使用清晰的接口定义
- **可插拔**: 支持多种实现（提取器、向量库等）

---

## 目标主题

| 主题 | 说明 | 示例关键词 |
|------|------|-----------|
| `food_processing` | 食品工艺/加工 | fermentation, drying, extraction |
| `food_bioactive` | 功能活性/营养活性 | peptide, polyphenol, antioxidant |
| `llm` | 大语言模型/RAG/Agent | transformer, LLM, RAG, fine-tuning |
| `trading` | 金融/量化交易 | trading, market, portfolio, alpha |
| `other` | 其他 | - |
| `uncertain` | 待人工复核 | 低置信度文档 |

---

## CLI 命令

```bash
# 扫描 PDF
paper-to-rag scan ~/Zotero/storage

# 提取文本
paper-to-rag extract /path/to/paper.pdf

# 分类文档
paper-to-rag classify /path/to/metadata.json

# 构建索引
paper-to-rag index /path/to/chunks/

# 完整流水线
paper-to-rag run ~/Zotero/storage

# 查看待复核文档
paper-to-rag review

# 重建主题索引
paper-to-rag rebuild food_processing

# 搜索向量库（调试）
paper-to-rag search "fermentation process"
```

---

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

---

## 文档清单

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
- [阶段 8：测试与验收](docs/research/phase8-summary.md)

### 调研报告
- [工具调研](docs/research/tooling-survey.md)
- [MinerU POC](docs/research/poc_mineru.md)
- [Qdrant POC](docs/research/poc_qdrant.md)
- [PaddleOCR POC](docs/research/poc_paddleocr.md)
- [BGE-M3 POC](docs/research/poc_bge_m3.md)
- [Docling POC](docs/research/poc_docling.md)

---

## 验收标准

- [x] 至少对 20 个 PDF 进行样本验证
- [x] 同时覆盖可复制文本 PDF 与扫描 PDF
- [x] 输出工具对比表、推荐方案、风险项
- [x] 输出分类置信度报告
- [x] 支持按 topic 重建索引
- [x] 低置信度文档进入 review 队列
- [x] 完整集成测试
- [x] 模块化架构
- [x] 可插拔设计

---

## 待完成工作（阶段 9）

1. **API 文档**: 生成完整的 API 文档
2. **用户指南**: 编写详细的用户使用指南
3. **贡献指南**: 编写开发者贡献指南
4. **代码审查**: 最终代码质量审查
5. **发布准备**: 版本号更新、CHANGELOG 生成

---

## 设计约束

- 本地优先
- Python 优先
- CLI 优先，notebook 可选
- 开源优先，不默认依赖付费 API
- 可批处理、可增量更新、可重复运行
- 不移动、不修改原始 PDF

---

## 许可证

MIT License

---

## 联系方式

如有问题或建议，请通过 GitHub Issues 联系。

---

**项目状态**: 🚧 开发中（阶段 9 进行中）

**最后更新**: 2026-03-14
