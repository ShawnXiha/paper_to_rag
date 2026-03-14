# Paper to RAG - 用户指南

本文档详细介绍 Paper to RAG 的安装、配置和使用方法。

---

## 目录

- [安装](#安装)
- [配置](#配置)
- [快速开始](#快速开始)
- [命令参考](#命令参考)
- [使用示例](#使用示例)
- [常见问题](#常见问题)
- [故障排除](#故障排除)

---

## 安装

### 系统要求

- Python 3.10 或更高版本
- 至少 4GB 可用内存
- 磁盘空间：根据 PDF 数量而定（建议预留 10GB+）

### 标准安装

```bash
# 克隆项目
git clone https://github.com/your-username/paper_to_rag.git
cd paper_to_rag

# 安装核心依赖
pip install -e .
```

### 安装 PDF 提取工具

根据你的需求选择一种或多种 PDF 提取工具：

```bash
# 推荐：MinerU（最佳提取质量，需要 docling 或 pymupdf）
pip install -e ".[mineru]"

# 备选 1：PyMuPDF（快速，兼容性好）
pip install -e ".[pymupdf]"

# 备选 2：Docling（开源，多语言支持好）
pip install -e ".[docling]"
```

### 安装 OCR（可选）

如果你有扫描版 PDF，建议安装 OCR：

```bash
# PaddleOCR（中文 OCR 效果好）
pip install paddleocr
```

### 安装向量库

```bash
# Qdrant 客户端
pip install qdrant-client

# 启动 Qdrant 服务（使用 Docker）
docker run -d -p 6333:6333 qdrant/qdrant:latest
```

### 安装开发依赖（可选）

```bash
pip install -e ".[dev]"
```

### 验证安装

```bash
# 检查安装
paper-to-rag --version

# 查看帮助
paper-to-rag --help
```

---

## 配置

### 配置文件位置

主配置文件：`configs/config.yaml`

### 基本配置

编辑 `config.yaml` 设置 Zotero 路径：

```yaml
zotero:
  storage_path: ~/Zotero/storage  # Zotero 存储目录
  database_path: ~/Zotero/zotero.sqlite  # Zotero 数据库路径
```

### PDF 提取配置

```yaml
extraction:
  # 选择提取工具：mineru, pymupdf, docling
  pdf_tool: "mineru"

  # OCR 配置
  ocr_enabled: true
  ocr_tool: "paddleocr"
  ocr_language: "ch"  # 中文
  ocr_threshold: 0.5  # 文本层质量阈值，低于此值使用 OCR
```

### 分类配置

```yaml
classification:
  # 分类方法：keyword, embedding, fusion
  method: "fusion"

  # 融合权重
  weights:
    keyword: 0.6
    embedding: 0.4

  # 置信度阈值
  confidence_threshold: 0.5
```

### 主题配置

```yaml
topics:
  food_processing:
    name: "食品工艺"
    keywords:
      - "fermentation"
      - "drying"
      - "extraction"
      - "emulsification"
      - "酶处理"

  food_bioactive:
    name: "功能活性"
    keywords:
      - "peptide"
      - "polyphenol"
      - "antioxidant"
      - "probiotic"
      - "bioactive"

  llm:
    name: "大语言模型"
    keywords:
      - "transformer"
      - "LLM"
      - "RAG"
      - "fine-tuning"
      - "embeddings"
      - "attention"

  trading:
    name: "金融交易"
    keywords:
      - "trading"
      - "market"
      - "portfolio"
      - "alpha"
      - "execution"

  other:
    name: "其他"
    keywords: []

  uncertain:
    name: "待复核"
    keywords: []
```

### 索引配置

```yaml
indexing:
  # 向量库类型：qdrant, faiss
  vector_store: "qdrant"

  # 切分配置
  chunk_size: 500
  chunk_overlap: 50

  # 向量化配置
  batch_size: 32
  model_name: "BAAI/bge-m3"

  # Qdrant 连接配置
  qdrant:
    host: "localhost"
    port: 6333
```

### 处理配置

```yaml
processing:
  max_workers: 4  # 并发处理数量
  retry_attempts: 3  # 失败重试次数
```

### 日志配置

```yaml
logging:
  level: "INFO"  # DEBUG, INFO, WARNING, ERROR
  format: "rich"  # rich, simple
  file: "data/logs/paper_to_rag.log"
```

---

## 快速开始

### 1. 扫描 PDF

```bash
# 扫描 Zotero 存储目录
paper-to-rag scan ~/Zotero/storage

# 输出示例：
# 发现 50 个 PDF 文件
#   新增: 50 个
#   耗时: 2.34s
```

### 2. 运行完整流水线

```bash
# 处理所有主题
paper-to-rag run ~/Zotero/storage

# 只处理特定主题
paper-to-rag run ~/Zotero/storage --topics food_processing,llm

# 模拟运行（不实际处理）
paper-to-rag run ~/Zotero/storage --dry-run
```

### 3. 查看待复核文档

```bash
# 查看分类置信度低的文档
paper-to-rag review
```

### 4. 搜索向量库

```bash
# 在所有主题中搜索
paper-to-rag search "发酵工艺"

# 在特定主题中搜索
paper-to-rag search "RAG system" --topic llm
```

---

## 命令参考

### `scan` - 扫描 PDF

扫描指定目录中的 PDF 文件。

```bash
paper-to-rag scan [PATH] [OPTIONS]
```

**参数**：
- `PATH`: 扫描路径（默认使用配置中的 Zotero 路径）

**选项**：
- `--no-recursive`: 不递归扫描子目录
- `-v, --verbose`: 详细输出

**示例**：
```bash
paper-to-rag scan ~/Documents/papers
paper-to-rag scan ~/Zotero/storage --no-recursive
```

---

### `extract` - 提取文本

提取 PDF 文件的文本内容。

```bash
paper-to-rag extract [FILES] [OPTIONS]
```

**参数**：
- `FILES`: 要提取的 PDF 文件列表（可多个）

**选项**：
- `--use-ocr`: 强制使用 OCR
- `--no-ocr`: 禁用 OCR

**示例**：
```bash
paper-to-rag extract paper1.pdf paper2.pdf
paper-to-rag extract scanned.pdf --use-ocr
```

---

### `classify` - 分类文档

根据关键词和 Embedding 对文档进行分类。

```bash
paper-to-rag classify [FILES] [OPTIONS]
```

**参数**：
- `FILES`: 要分类的文档文件（JSON 格式）

**选项**：
- `-t, --threshold FLOAT`: 置信度阈值

**示例**：
```bash
paper-to-rag classify data/processed/*.json
paper-to-rag classify doc.json --threshold 0.7
```

---

### `index` - 构建索引

为文档切分内容构建向量索引。

```bash
paper-to-rag index [FILES] [OPTIONS]
```

**参数**：
- `FILES`: 要索引的切分文件目录

**示例**：
```bash
paper-to-rag index data/chunks/
```

---

### `run` - 运行流水线

执行完整的 PDF 处理流水线。

```bash
paper-to-rag run [SOURCE] [OPTIONS]
```

**参数**：
- `SOURCE`: 源路径（默认使用配置中的 Zotero 路径）

**选项**：
- `--topics TEXT`: 指定主题（逗号分隔）
- `--dry-run`: 模拟运行
- `--skip-existing`: 跳过已处理文件
- `--force`: 强制重新处理所有文件

**示例**：
```bash
# 处理所有主题
paper-to-rag run ~/Zotero/storage

# 只处理特定主题
paper-to-rag run ~/Zotero/storage --topics food_processing

# 模拟运行查看将要处理的文件
paper-to-rag run ~/Zotero/storage --dry-run

# 跳过已处理的文件
paper-to-rag run ~/Zotero/storage --skip-existing

# 强制重新处理
paper-to-rag run ~/Zotero/storage --force
```

---

### `review` - 查看待复核

查看分类置信度低的文档。

```bash
paper-to-rag review
```

**说明**：
低置信度文档会被保存到 `data/review/` 目录，需要人工确认分类。

---

### `rebuild` - 重建索引

重建指定主题的索引。

```bash
paper-to-rag rebuild TOPIC
```

**参数**：
- `TOPIC`: 要重建的主题名称

**示例**：
```bash
paper-to-rag rebuild food_processing
paper-to-rag rebuild llm
```

---

### `search` - 搜索向量库

在向量库中搜索相关文档。

```bash
paper-to-rag search QUERY [OPTIONS]
```

**参数**：
- `QUERY`: 搜索查询字符串

**选项**：
- `-t, --topic TEXT`: 限制搜索到特定主题
- `-n, --limit INT`: 返回结果数量（默认 5）

**示例**：
```bash
# 在所有主题中搜索
paper-to-rag search "发酵工艺"

# 在特定主题中搜索
paper-to-rag search "attention mechanism" --topic llm

# 限制返回结果数量
paper-to-rag search "RAG" --limit 10
```

---

## 使用示例

### 示例 1：首次处理 Zotero PDF

```bash
# 1. 配置 Zotero 路径
vim configs/config.yaml
# 设置 zotero.storage_path = ~/Zotero/storage

# 2. 扫描 PDF
paper-to-rag scan ~/Zotero/storage

# 3. 运行完整流水线
paper-to-rag run ~/Zotero/storage

# 4. 查看结果
paper-to-rag review
```

### 示例 2：增量更新

```bash
# 添加新 PDF 到 Zotero 后

# 1. 跳过已处理文件，只处理新增的
paper-to-rag run ~/Zotero/storage --skip-existing
```

### 示例 3：重新分类

```bash
# 修改主题配置后，重新分类

# 1. 编辑主题关键词
vim configs/config.yaml

# 2. 重建指定主题索引
paper-to-rag rebuild food_processing
```

### 示例 4：调试模式

```bash
# 查看详细日志
paper-to-rag run ~/Zotero/storage --verbose
```

---

## 常见问题

### Q1: 如何选择 PDF 提取工具？

**A**:
- **MinerU**: 推荐选择，提取质量最好，支持多列布局
- **PyMuPDF**: 速度快，兼容性好，适合简单布局
- **Docling**: 开源免费，多语言支持好

### Q2: OCR 什么时候会被触发？

**A**: 当 PDF 没有文本层或文本层质量低于配置的阈值时，会自动使用 OCR。

### Q3: 如何处理扫描版 PDF？

**A**:
1. 确保安装了 PaddleOCR
2. 在配置中设置 `extraction.ocr_enabled: true`
3. 运行提取时会自动使用 OCR

### Q4: 如何添加新的主题？

**A**: 编辑 `configs/config.yaml`，在 `topics` 部分添加：

```yaml
topics:
  new_topic:
    name: "新主题"
    keywords:
      - "关键词1"
      - "关键词2"
```

### Q5: 如何查看已处理的文档？

**A**:
- 提取结果：`data/processed/`
- 切分结果：`data/chunks/`
- 向量索引：Qdrant 数据库
- 待复核：`data/review/`

### Q6: 分类结果不准确怎么办？

**A**:
1. 检查主题关键词配置
2. 调整置信度阈值
3. 使用 `paper-to-rag review` 查看低置信度文档
4. 考虑添加更多关键词或调整融合权重

### Q7: 如何清理数据？

**A**:
```bash
# 清理缓存
rm -rf data/cache/

# 清理向量库（重新初始化）
docker restart qdrant

# 清理日志
rm -rf data/logs/
```

---

## 故障排除

### 问题：找不到 Zotero 数据库

**错误**：
```
Error: Zotero database not found at /path/to/zotero.sqlite
```

**解决**：
1. 确认 Zotero 数据库路径正确
2. 检查数据库文件是否存在
3. 在 `config.yaml` 中设置正确的路径

### 问题：PDF 提取失败

**错误**：
```
Error: Failed to extract text from PDF
```

**解决**：
1. 检查 PDF 文件是否损坏
2. 尝试使用不同的提取工具
3. 启用 OCR：`--use-ocr`
4. 查看详细日志：`--verbose`

### 问题：OCR 失败

**错误**：
```
Error: PaddleOCR not available
```

**解决**：
1. 安装 PaddleOCR：`pip install paddleocr`
2. 安装 PaddlePaddle：`pip install paddlepaddle`（CPU）或 `paddlepaddle-gpu`（GPU）
3. 验证安装：`python -c "import paddleocr; print('OK')"`

### 问题：Qdrant 连接失败

**错误**：
```
Error: Failed to connect to Qdrant
```

**解决**：
1. 确认 Qdrant 服务已启动：`docker ps | grep qdrant`
2. 如果未启动，运行：`docker run -d -p 6333:6333 qdrant/qdrant:latest`
3. 检查配置中的 host 和 port

### 问题：内存不足

**错误**：
```
Error: Out of memory
```

**解决**：
1. 减少 batch_size：在配置中设置 `indexing.batch_size = 16`
2. 减少 max_workers：在配置中设置 `processing.max_workers = 2`
3. 分批处理 PDF

### 问题：分类结果都是 "uncertain"

**原因**：置信度阈值设置过高

**解决**：
1. 降低置信度阈值：`classification.confidence_threshold = 0.3`
2. 检查主题关键词配置
3. 查看文档内容是否与主题相关

---

## 性能优化

### 提高处理速度

1. **增加并发数**：
   ```yaml
   processing:
     max_workers: 8  # 根据 CPU 核心数调整
   ```

2. **使用 GPU 加速**：
   ```yaml
   indexing:
     device: "cuda"  # 使用 GPU
   ```

3. **增加批处理大小**：
   ```yaml
   indexing:
     batch_size: 64  # 根据内存调整
   ```

### 减少内存使用

1. **减少并发数**
2. **减少批处理大小**
3. **禁用 OCR**（如果不需要）

---

## 更多帮助

- 查看项目 README: `README.md`
- 查看项目总结: `docs/PROJECT_SUMMARY.md`
- 提交问题: [GitHub Issues](https://github.com/your-username/paper_to_rag/issues)

---

**最后更新**: 2026-03-14
