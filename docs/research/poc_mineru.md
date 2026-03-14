# MinerU POC 测试

## 安装 MinerU

MinerU 是上海人工智能实验室开源的一站式 PDF 文档解析工具。

### 方法 1：从源码安装

```bash
# 克隆仓库
git clone https://github.com/opendatalab/MinerU.git
cd MinerU

# 安装依赖
pip install -e .
```

### 方法 2：使用 pip 安装（待发布）

```bash
pip install mineru
```

## 基本用法

```python
from magic_pdf.rw.DiskReaderWrapper import DiskReaderWrapper

# 读取 PDF
reader = DiskReaderWrapper()
pdf_path = "path/to/document.pdf"
result = reader.read(pdf_path)

# 获取 Markdown
markdown = result["md_content"]

# 获取 JSON 元数据
metadata = result["model_json"]

# 保存结果
with open("output.md", "w", encoding="utf-8") as f:
    f.write(markdown)

with open("metadata.json", "w", encoding="utf-8") as f:
    import json
    json.dump(metadata, f, ensure_ascii=False, indent=2)
```

## 测试要点

1. **中文学术 PDF 处理效果**
   - [ ] 表格提取准确率
   - [ ] 公式识别
   - [ ] 标题层级保留
   - [ ] 参考文献格式

2. **性能测试**
   - [ ] 单个 PDF 处理时间
   - [ ] 批量处理能力
   - [ ] 内存占用

3. **与 Zotero 元数据整合**
   - [ ] 提取标题匹配
   - [ ] 提取作者匹配
   - [ ] 提取年份匹配

## 预期结果

- Markdown 格式保留版面结构
- JSON 包含完整的元数据
- 中文文本无乱码
- 公式转换为 LaTeX 或图片

## 备选方案

如果 MinerU 不满足需求，备选使用 Docling：

```python
from docling.document_converter import convert_pdf

result = convert_pdf("path/to/document.pdf")
markdown = result.to_markdown()
```
