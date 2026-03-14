# 更新日志

所有重要的项目变更都将记录在此文件中。

格式基于 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.0.0/)。

## [0.1.0] - 2026-03-14

### 新增

#### 核心功能
- PDF 发现：递归扫描目录，支持文件哈希去重和增量扫描
- 文本提取：支持 MinerU、PyMuPDF、Docling 三种提取器
- OCR 集成：PaddleOCR 支持，自动检测扫描版 PDF
- Zotero 集成：从 Zotero 数据库读取元数据
- 文档分类：关键词匹配 + Embedding 相似度，置信度融合
- 文本切分：Markdown 结构感知切分，可配置大小和重叠
- 向量化：BGE-M3 模型支持，多语言 embedding
- 向量库：Qdrant 集成，多集合支持
- 流水线编排：完整的数据处理流水线，状态持久化

#### CLI 命令
- `scan`: 扫描 PDF 文件
- `extract`: 提取 PDF 文本
- `classify`: 分类文档
- `index`: 构建向量索引
- `run`: 运行完整流水线
- `review`: 查看待复核文档
- `rebuild`: 重建主题索引
- `search`: 搜索向量库

#### 配置
- YAML 配置文件支持
- 环境变量支持
- 多主题配置（food_processing, food_bioactive, llm, trading, other, uncertain）
- 可插拔工具选择（提取器、OCR、向量库）

#### 数据模型
- PDFDocument: PDF 文档表示
- DocumentMetadata: 文档元数据
- ExtractedContent: 提取的内容
- ClassificationResult: 分类结果
- TextChunk: 文本块
- ChunkMetadata: 块元数据
- TopicCentroid: 主题质心

#### 测试
- 55+ 测试用例
- 集成测试框架
- 单元测试覆盖
- 端到端测试

#### 文档
- 用户指南
- API 参考
- 贡献指南
- 项目总结
- 各阶段开发总结

### 技术亮点
- 六层架构设计
- 依赖倒置原则
- 可插拔组件设计
- 多线程并行处理
- SQLite 状态持久化
- Rich 终端输出
- Pydantic 数据验证

### 依赖
- Python 3.10+
- Typer (CLI)
- Rich (终端)
- Pydantic (配置)
- PyMuPDF / Docling / MinerU (PDF 提取)
- PaddleOCR (OCR)
- sentence-transformers (Embedding)
- Qdrant-client (向量库)

## [Unreleased]

### 计划
- 更多 PDF 提取器支持
- 更多 OCR 引擎选择
- 更多向量库后端（FAISS、Milvus）
- Web UI 界面
- 更多语言支持

---

**版本说明**: 版本号遵循 [语义化版本](https://semver.org/lang/zh-CN/) 规范。
