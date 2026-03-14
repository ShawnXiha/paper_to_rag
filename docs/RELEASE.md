# 发布准备检查清单

本文档记录 Paper to RAG v0.1.0 发布前的准备情况。

---

## 版本信息

- **版本号**: 0.1.0
- **发布日期**: 2026-03-14
- **发布类型**: 首次发布

---

## 检查清单

### 代码质量

- [x] 所有 Python 文件通过语法检查
- [x] 无通配符导入（`import *`）
- [x] 类型注解完整（核心模块）
- [x] 文档字符串存在（公共 API）
- [x] 无明显的 TODO/FIXME（共 7 个，均为合理的待实现标记）

### 测试

- [x] 55+ 测试用例
- [x] 集成测试框架完整
- [x] 单元测试覆盖核心模块
- [x] 端到端测试框架实现

### 文档

- [x] README.md（项目概述、快速开始）
- [x] USER_GUIDE.md（详细用户指南）
- [x] API_REFERENCE.md（API 文档）
- [x] CONTRIBUTING.md（贡献指南）
- [x] CHANGELOG.md（变更日志）
- [x] PROJECT_SUMMARY.md（项目总结）

#### 设计文档

- [x] PRD.md（产品需求）
- [x] architecture.md（系统架构）
- [x] system_design.md（系统设计）
- [x] tech_doc.md（技术选型）
- [x] decisions.md（架构决策）

#### 阶段总结

- [x] phase0-summary.md（工具调研）
- [x] phase1-summary.md（项目初始化）
- [x] phase2-summary.md（Zotero 元数据）
- [x] phase3-summary.md（PDF 发现与提取）
- [x] phase4-summary.md（分类模块）
- [x] phase5-summary.md（向量库适配器）
- [x] phase6-summary.md（流水线编排）
- [x] phase7-summary.md（CLI 命令）
- [x] phase8-summary.md（测试与验收）

#### 调研报告

- [x] tooling-survey.md（工具调研）
- [x] poc_mineru.md（MinerU POC）
- [x] poc_qdrant.md（Qdrant POC）
- [x] poc_paddleocr.md（PaddleOCR POC）
- [x] poc_bge_m3.md（BGE-M3 POC）
- [x] poc_docling.md（Docling POC）

### 功能

#### 核心模块

- [x] PDF 发现（`discovery.py`）
- [x] 文本提取（`extractor.py`）
- [x] OCR 引擎（`ocr.py`）
- [x] Zotero 集成（`zotero.py`）
- [x] 元数据缓存（`cache.py`）
- [x] 文档分类（`classification.py`）
- [x] 文本切分（`chunker.py`）
- [x] 向量化（`vectorizer.py`）
- [x] 向量库（`vector_store.py`）
- [x] 流水线编排（`pipeline.py`）

#### CLI 命令

- [x] `scan` - 扫描 PDF
- [x] `extract` - 提取文本
- [x] `classify` - 分类文档
- [x] `index` - 构建索引
- [x] `run` - 运行流水线
- [x] `review` - 查看待复核
- [x] `rebuild` - 重建索引
- [x] `search` - 搜索向量库

#### 工具函数

- [x] `compute_file_hash` - 文件哈希计算
- [x] `ensure_dir` - 目录创建
- [x] `safe_filename` - 安全文件名
- [x] `setup_logging` - 日志设置
- [x] `get_logger` - 日志获取

### 配置

- [x] YAML 配置文件
- [x] 多主题配置
- [x] 工具选择配置
- [x] 默认值设置
- [x] 配置验证

### 架构

- [x] 六层架构设计
- [x] 依赖倒置原则
- [x] 可插拔组件
- [x] 工厂模式实现

---

## 项目统计

| 指标 | 数值 |
|------|------|
| 总代码行数 | 5,662+ |
| 源代码文件 | 16 |
| 测试文件 | 6 |
| 测试用例 | 55+ |
| 文档文件 | 20+ |
| CLI 命令 | 8 |
| 支持的主题 | 6 |

---

## 依赖清单

### 核心依赖

```
typer>=0.9.0
rich>=13.0.0
pydantic>=2.0.0
pyyaml>=6.0
```

### 可选依赖

#### PDF 提取

```
pymupdf>=1.23.0
```

```
docling>=0.1.0
```

```
mineru[docling]>=0.1.0
```

#### OCR

```
paddleocr>=2.7.0
paddlepaddle>=2.5.0
```

#### 向量库

```
qdrant-client>=1.7.0
```

#### Embedding

```
sentence-transformers>=2.2.0
```

---

## 已知问题

1. **模型下载**: 首次使用时需要下载 BGE-M3 模型（约 2GB）
2. **OCR 速度**: PaddleOCR 处理速度较慢，建议批量处理
3. **内存占用**: 处理大量文档时建议配置合适的 batch_size

---

## 待实现功能（后续版本）

- 更多 PDF 提取器支持
- 更多 OCR 引擎选择
- 更多向量库后端（FAISS、Milvus）
- Web UI 界面
- 更多语言支持
- 分布式处理支持

---

## 发布步骤

1. 更新版本号：`__init__.py` 中的 `__version__` ✅
2. 更新 CHANGELOG.md ✅
3. 构建发布包：
   ```bash
   python -m build
   ```
4. 测试发布包：
   ```bash
   twine check dist/*
   pip install dist/paper_to_rag-0.1.0.tar.gz
   ```
5. 发布到 PyPI：
   ```bash
   twine upload dist/*
   ```
6. 创建 GitHub Release
7. 标记 Git 标签：
   ```bash
   git tag -a v0.1.0 -m "Release v0.1.0"
   git push origin v0.1.0
   ```

---

## 发布说明

### 简介

Paper to RAG 是一个用于构建领域知识库的 CLI 工具，能够自动扫描 Zotero 存储中的 PDF 文件，提取文本和元数据，进行多标签分类，并构建向量知识库供检索。

### 主要特性

- 自动发现 Zotero PDF 文件
- 支持多种 PDF 提取工具（MinerU、PyMuPDF、Docling）
- OCR 支持，处理扫描版 PDF
- Zotero 元数据集成
- 多标签文档分类
- Markdown 结构感知切分
- BGE-M3 多语言嵌入
- Qdrant 向量数据库

### 适用人群

- 学术研究者：管理和检索文献
- 知识库构建者：构建领域知识库
- RAG 系统开发者：快速搭建向量检索系统

---

**准备状态**: ✅ 完成

**最后更新**: 2026-03-14
