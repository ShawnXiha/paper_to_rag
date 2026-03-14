# Docling POC 测试

## 安装 Docling

Docling 是 IBM Research 开源的文档处理工具。

```bash
pip install docling
```

## 基本用法

```python
from docling.document_converter import DocumentConverter, PdfFormatOption

# 创建转换器
converter = DocumentConverter()

# 读取 PDF
result = converter.convert("path/to/document.pdf")

# 导出为 Markdown
markdown = result.document.export_to_markdown()
with open("output.md", "w", encoding="utf-8") as f:
    f.write(markdown)

# 导出为 JSON
json_data = result.document.export_to_json_representation()
with open("output.json", "w", encoding="utf-8") as f:
    import json
    json.dump(json_data, f, indent=2, ensure_ascii=False)
```

## 版面理解

Docling 能够识别和保留文档的版面结构：

```python
# 访问文档元素
for element in result.document.iterate_elements():
    if element.category == "table":
        print(f"表格: {element.text}")
    elif element.category == "section-header":
        print(f"标题: {element.text}")
    elif element.category == "text":
        print(f"正文: {element.text}")
```

## 测试要点

1. **中文学术 PDF 处理**
   - [ ] 标题层级识别
   - [ ] 段落结构保留
   - [ ] 表格提取
   - [ ] 公式处理

2. **性能对比**
   - [ ] 与 MinerU 对比
   - [ ] 处理速度
   - [ ] 输出质量

3. **版面理解能力**
   - [ ] 多栏布局
   - [ ] 图文混排
   - [ ] 页眉页脚
   - [ ] 页码识别

## 预期结果

- Markdown 格式保留结构
- 元数据完整
- 表格格式化输出
- 公式转换为 LaTeX

## 与 MinerU 对比

| 特性 | Docling | MinerU |
|------|----------|--------|
| 公司/机构 | IBM Research | 上海 AI 实验室 |
| 中文优化 | 一般 | 优秀 |
| 输出格式 | Markdown, JSON | Markdown, JSON |
| 表格支持 | 好 | 好 |
| 公式支持 | 有 | 有 |
| 版面理解 | 强 | 强 |
