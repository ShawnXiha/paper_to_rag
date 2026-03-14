# 产品需求文档 (PRD)
## Paper to RAG - PDF 批量处理与多主题知识库

## 1. 文档信息

| 项目 | 内容 |
|------|------|
| 项目名称 | paper_to_rag |
| 版本 | v1.0 |
| 文档日期 | 2026-03-14 |
| 状态 | 草稿 |

---

## 2. 项目概述

### 2.1 项目目标

构建一个完整的 PDF 文档处理流水线，将 Zotero 存储中的学术 PDF 批量处理，提取文本和元数据，进行多标签分类，并写入不同的 RAG 知识库，供后续项目复用。

### 2.2 目标用户

- 研究人员和学术工作者
- 需要构建领域知识库的开发者
- 多学科交叉研究的团队

### 2.3 使用场景

1. **知识库构建**：将个人或团队的文献库转换为可检索的向量知识库
2. **跨主题检索**：按不同主题（食品、LLM、交易等）构建独立但可复用的知识库
3. **增量更新**：持续添加新文献并更新知识库

---

## 3. 功能需求

### 3.1 核心功能

#### 3.1.1 PDF 发现与元数据解析
- [ ] 递归扫描 `~/Zotero/storage/**/*.pdf` 发现 PDF 文件
- [ ] 从 Zotero 数据库读取元数据（优先级高于文件名）
  - 标题
  - 作者
  - 年份
  - DOI
  - 摘要
  - 关键词
  - Zotero key
- [ ] 支持多种元数据来源
  - zotero.sqlite 直接读取
  - Better BibTeX 导出
  - Zotero Web API

#### 3.1.2 文本提取
- [ ] 智能检测 PDF 文本层
- [ ] 有文本层：直接提取结构化内容
  - 正文
  - 标题层级
  - 表格
  - 参考文献列表
- [ ] 无文本层：启用 OCR
  - 多语言支持（优先中文）
  - OCR 结果缓存
- [ ] 输出格式：Markdown + JSON metadata

#### 3.1.3 文档规范化与质量检查
- [ ] 编码规范化（统一 UTF-8）
- [ ] 最小长度验证（过滤空文档）
- [ ] 异常字符检测和清理
- [ ] 重复检测（基于文件哈希）

#### 3.1.4 多标签分类
- [ ] 支持多标签分类（同一文档可属于多个主题）
- [ ] 多种分类方法
  1. 关键词规则匹配
  2. Embedding 相似度
  3. LLM zero-shot 分类（可选）
- [ ] 置信度评估
  - 低置信度文档进入 `uncertain` 队列
  - 可配置置信度阈值
- [ ] 目标主题
  - `food_processing`：食品工艺
  - `food_bioactive`：食品功能活性
  - `llm`：大语言模型
  - `trading`：金融/量化交易
  - `other`：其他
  - `uncertain`：待人工复核

#### 3.1.5 文档切分
- [ ] 智能分块策略
  - 按段落/标题边界
  - 固定长度 + overlap
- [ ] 保留完整 metadata
  - source_path
  - file_hash
  - 标题
  - 作者
  - 年份
  - DOI
  - Zotero key
  - topic 标签
  - confidence 置信度

#### 3.1.6 RAG 索引构建
- [ ] 按主题创建独立 collection/namespace
- [ ] 批量插入 chunks
- [ ] 支持增量更新
- [ ] 支持按主题重建索引

#### 3.1.7 CLI 工具
```bash
paper-to-rag scan          # 扫描并发现 PDF
paper-to-rag extract       # 提取文本（支持单个/批量）
paper-to-rag classify      # 执行分类
paper-to-rag index         # 构建向量索引
paper-to-rag run           # 完整流水线
paper-to-rag review        # 查看待复核文档
paper-to-rag rebuild       # 重建指定主题索引
```

### 3.2 非功能需求

#### 3.2.1 性能
- [ ] 支持批量处理 1000+ PDF
- [ ] OCR 处理速度可接受（<30秒/页）
- [ ] 索引构建速度可接受

#### 3.2.2 可靠性
- [ ] 不移动、不修改原始 PDF
- [ ] 失败重试机制
- [ ] 错误日志和恢复支持
- [ ] 幂等性：可重复运行

#### 3.2.3 可维护性
- [ ] 模块化设计
- [ ] 配置文件管理
- [ ] 详细的日志输出
- [ ] 进度条显示

#### 3.2.4 可扩展性
- [ ] 新增主题分类只需配置
- [ ] 新增提取工具只需适配接口
- [ ] 分类方法可插拔

---

## 4. 设计约束

| 约束项 | 说明 |
|--------|------|
| 部署方式 | 本地优先 |
| 编程语言 | Python |
| 接口类型 | CLI 优先，notebook 可选 |
| 依赖类型 | 开源优先，不默认依赖付费 API |
| 运行模式 | 可批处理、可增量更新、可重复运行 |
| 原始文件 | 不移动、不修改 |
| 提取结果 | Markdown + JSON metadata |
| 索引存储 | 本地向量库 |

---

## 5. 数据流

```
PDF 发现 → 元数据解析 → 文本层检测 → 文本提取/OCR → 规范化
→ 多标签分类 → 文档切分 → 向量化 → 写入 RAG 知识库
```

---

## 6. 验收标准

### 6.1 功能验收
- [ ] 至少对 20 个 PDF 进行样本验证
- [ ] 同时覆盖可复制文本 PDF 与扫描 PDF
- [ ] 成功提取元数据（标题、作者、年份等）
- [ ] 成功进行多标签分类
- [ ] 成功构建向量索引
- [ ] 低置信度文档进入 review 队列

### 6.2 质量验收
- [ ] 输出工具对比表
- [ ] 输出推荐方案和理由
- [ ] 输出分类置信度报告
- [ ] 支持按 topic 重建索引
- [ ] OCR 中文识别率可接受

### 6.3 性能验收
- [ ] 20 个 PDF 处理时间 < 10 分钟（不含 OCR）
- [ ] 批量处理无内存泄漏
- [ ] 支持中断后恢复

---

## 7. 交付物

| 交付物 | 说明 |
|--------|------|
| CLI 工具 | paper-to-rag 命令行工具 |
| 配置文件 | YAML/TOML 配置模板 |
| 文档 | README、API 文档、配置说明 |
| 测试报告 | 验收测试结果 |

---

## 8. 风险与未知项

| 风险 | 等级 | 缓解措施 |
|------|------|----------|
| PDF 格式多样性 | HIGH | 多工具组合、OCR 回退 |
| 中文 OCR 准确率 | HIGH | 优先 PaddleOCR、人工复核 |
| 分类准确率 | MEDIUM | 多方法融合、可调阈值 |
| 性能瓶颈 | MEDIUM | 多进程、增量处理 |

---

## 9. 附录

### 9.1 初始分类种子

| label | 说明 | 示例关键词 |
|-------|------|-----------|
| food_processing | 食品工艺/加工 | fermentation, drying, extraction, emulsification, sterilization, packaging |
| food_bioactive | 功能活性/营养活性 | peptide, polyphenol, antioxidant, probiotic, bioavailability |
| llm | 大语言模型/RAG/Agent | transformer, LLM, RAG, fine-tuning, embeddings, agent |
| trading | 金融/量化交易 | trading, market, portfolio, alpha, execution, risk |

### 9.2 目录结构

```
paper_to_rag/
├── docs/
│   ├── research/
│   │   └── tooling-survey.md
│   └── planning/
│       ├── PRD.md
│       ├── architecture.md
│       ├── system_design.md
│       ├── tech_doc.md
│       └── task_list.md
├── configs/
│   └── config.yaml
├── src/
│   ├── __init__.py
│   ├── cli.py
│   ├── discovery.py
│   ├── metadata.py
│   ├── extraction.py
│   ├── classification.py
│   ├── indexing.py
│   └── utils.py
├── data/
│   ├── processed/          # Markdown + JSON metadata
│   ├── review/             # 待人工复核
│   └── indexes/            # 向量索引
│       ├── food_processing/
│       ├── food_bioactive/
│       ├── llm/
│       ├── trading/
│       ├── other/
│       └── uncertain/
└── tests/
```
