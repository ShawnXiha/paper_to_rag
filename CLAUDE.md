# paper_to_rag

## 任务
把 `~/Zotero/storage/**/*.pdf` 中的 PDF 批量提取文本、补全元数据、分类，并写入不同的 RAG 知识库，供后续项目复用。目标主题：

- `food_processing`：食品工艺
- `food_bioactive`：食品功能活性
- `llm`：大语言模型
- `trading`：交易 / 量化交易 / 市场研究
- `other`：其他
- `uncertain`：低置信度待人工复核

默认支持**多标签分类**。同一文档可进入多个知识库。

## 强制工作流
1. **先调研，后实现**。不要直接写代码。
2. **并行启动 agents**：
    - `planner`：生成计划、阶段拆分、风险、任务清单
    - `architect`：生成系统设计、目录结构、知识库拆分方案
    - `doc-updater`：整理研究文档、决策记录
3. 开始实现前，必须先完成：
    - `docs/planning/PRD.md`
    - `docs/planning/architecture.md`
    - `docs/planning/system_design.md`
    - `docs/planning/tech_doc.md`
    - `docs/planning/task_list.md`
    - `docs/research/tooling-survey.md`
4. 功能实现时必须使用 `tdd-guide`。
5. 代码修改后必须使用 `code-reviewer`。
6. 提交前建议使用 `security-reviewer`。
7. 构建失败时使用 `build-error-resolver`。

## 调研顺序
1. **GitHub code search first**
    - `gh search repos`
    - `gh search code`
2. **官方文档 second**
3. **包注册表 third**
4. **更广泛网页检索 last**

优先复用成熟方案，不重复造轮子。

## 必查技术方向
### PDF 提取与版面解析
- `Docling`
- `Marker`
- `GROBID`
- `PyMuPDF` / `pymupdf4llm`
- `pdfplumber`
- `unstructured`
- `MinerU`

### OCR
- `PaddleOCR`
- `OCRmyPDF`
- `Tesseract`

### Zotero 元数据
- `zotero.sqlite`
- Better BibTeX 导出
- Zotero Web API

> 不要只依赖文件名。Zotero 元数据通常比存储目录更可靠。

### 分类
- 关键词规则
- embedding 相似度 / 轻量分类器
- zero-shot / LLM 多标签分类
- 低置信度人工复核队列

### RAG 与索引
- `Qdrant`
- `Chroma`
- `FAISS`
- `Milvus`
- `LlamaIndex`
- `LangChain`
- `Haystack`

### Embedding / Reranker
- `bge-m3`
- `gte`
- `jina embeddings`
- `bge-reranker`

## 初始分类种子
| label | 说明 | 示例关键词 |
|---|---|---|
| `food_processing` | 食品工艺/加工 | fermentation, drying, extraction, emulsification, sterilization, packaging |
| `food_bioactive` | 功能活性/营养活性 | peptide, polyphenol, antioxidant, probiotic, bioavailability |
| `llm` | 大语言模型/RAG/Agent | transformer, LLM, RAG, fine-tuning, embeddings, agent |
| `trading` | 金融/量化交易 | trading, market, portfolio, alpha, execution, risk |

`trading` 默认指**金融/量化交易**。如语义不同，先在计划文档中确认。

## 文档要求
`docs/research/tooling-survey.md` 必须包含工具对比表，至少比较：

- license
- 中文支持
- OCR 能力
- 版面/表格支持
- 本地运行能力
- 批处理能力
- 速度
- 维护状态
- 接入难度

每份文档至少包含：

- 需求摘要
- 备选方案
- 推荐方案与理由
- 风险与未知项
- 下一步

## 默认目标架构
1. 发现 PDF
2. 解析 Zotero 元数据
3. 检测文本层；无文本层时走 OCR
4. 提取正文、标题、表格、参考信息
5. 规范化与质量检查
6. 多标签分类
7. 切分 chunk，并附带 metadata
8. 写入不同 topic 的 RAG collection / namespace
9. 输出低置信度复核报告

默认优先考虑：**同一向量库，多 collection/namespace 表示不同知识库**；只有在隔离需求明确时才拆成完全独立库。

## 设计约束
- **本地优先**
- **Python 优先**
- **CLI 优先，notebook 可选**
- **开源优先，不默认依赖付费 API**
- **可批处理、可增量更新、可重复运行**
- **不移动、不修改原始 PDF**
- 提取结果优先保存为 **Markdown + JSON metadata**
- 保留 `source_path`、`file_hash`、标题、作者、年份、DOI、Zotero key、topic、confidence
- 大文件索引、OCR 缓存、临时产物默认不入 git

## 推荐目录
- `docs/`
- `configs/`
- `src/` 或 `scripts/`
- `data/processed/`
- `data/review/`
- `data/indexes/{topic}/`

## 验收标准
- 至少对 20 个 PDF 做样本验证
- 同时覆盖**可复制文本 PDF**与**扫描 PDF**
- 输出工具对比表、推荐方案、风险项
- 输出分类置信度报告
- 支持按 topic 重建索引
- 低置信度文档进入 `uncertain` / review 队列

## 当前阶段
当前优先级是：**工具调研 + 方案文档 + 实施计划**。  
未经明确批准，不要跳过调研直接实现整套流水线。