# PaddleOCR POC 测试

## 安装 PaddleOCR

```bash
# 安装 PaddlePaddle
pip install paddlepaddle paddleocr

# 或者使用轻量版本
pip install paddlepaddle-gpu paddleocr  # 如果有 GPU
```

## 基本用法

```python
from paddleocr import PaddleOCR

# 初始化 OCR
ocr = PaddleOCR(
    use_angle_cls=True,  # 使用方向分类器
    lang="ch",  # 中文
    show_log=False
)

# 识别图片
result = ocr.ocr("image.png", cls=True)

# 识别 PDF 页面
from PIL import Image
from pdf2image import convert_from_path

pages = convert_from_path("document.pdf")
for page_num, page in enumerate(pages):
    result = ocr.ocr(page, cls=True)
    print(f"Page {page_num}:")
    for line in result:
        text = line[-1][0]
        confidence = line[-1][1][0]
        print(f"  {text} (confidence: {confidence})")
```

## PaddleOCR + OCRmyPDF 集成

OCRmyPDF 是 Tesseract 的包装器，可以插件形式支持 PaddleOCR。

### 自定义 OCR 引擎

```python
import ocrmypdf

# 使用自定义 OCR 函数
def custom_ocr(image_path):
    from paddleocr import PaddleOCR
    ocr = PaddleOCR(lang="ch")
    result = ocr.ocr(image_path)
    text = "\n".join([line[-1][0] for line in result])
    return text

# OCRmyPDF 调用
# 注意：OCRmyPDF 3.x+ 支持自定义 OCR 引擎
# 具体实现需要查看最新文档
```

### 简单集成方案

```python
from pdf2image import convert_from_path
from paddleocr import PaddleOCR
import pypdf

def pdf_to_text_with_paddleocr(pdf_path):
    """
    使用 PaddleOCR 将 PDF 转换为文本

    Args:
        pdf_path: PDF 文件路径

    Returns:
        str: 提取的文本
    """
    # 尝试直接提取文本
    import pymupdf
    doc = pymupdf.open(pdf_path)
    if doc.page_count > 0 and len(doc[0].get_text()) > 100:
        return doc.get_text()

    # 无文本层，使用 OCR
    ocr = PaddleOCR(lang="ch", use_angle_cls=True)
    pages = convert_from_path(pdf_path)
    full_text = []

    for page in pages:
        result = ocr.ocr(page, cls=True)
        page_text = "\n".join([line[-1][0] for line in result])
        full_text.append(page_text)

    return "\n\n".join(full_text)
```

## 测试要点

1. **中文识别准确率**
   - [ ] 简体中文识别率
   - [ ] 繁体中文识别率
   - [ ] 混合文本识别
   - [ ] 学术术语识别

2. **性能测试**
   - [ ] 单页识别时间
   - [ ] 整体文档处理时间
   - [ ] CPU/GPU 性能对比

3. **特殊场景**
   - [ ] 数学公式
   - [ ] 表格内容
   - [ ] 多栏布局
   - [ ] 图文混排

## 优化建议

1. **使用 GPU 加速**
```python
ocr = PaddleOCR(
    use_angle_cls=True,
    lang="ch",
    use_gpu=True,  # 启用 GPU
    gpu_mem=2000,  # GPU 显存 (MB)
)
```

2. **批处理优化**
```python
# 批量处理多个页面
images = [page1, page2, page3]
results = ocr.ocr(images, cls=True)
```

3. **结果缓存**
```python
import hashlib
import json

def ocr_with_cache(image_path, cache_dir="data/cache/ocr"):
    image_hash = hashlib.md5(Image.open(image_path).tobytes()).hexdigest()
    cache_file = Path(cache_dir) / f"{image_hash}.txt"

    if cache_file.exists():
        with open(cache_file, "r", encoding="utf-8") as f:
            return f.read()

    # 执行 OCR
    result = ocr.ocr(image_path, cls=True)
    text = "\n".join([line[-1][0] for line in result])

    # 保存缓存
    with open(cache_file, "w", encoding="utf-8") as f:
        f.write(text)

    return text
```

## 预期结果

- 中文识别准确率 > 85%
- 单页识别时间 < 2s（CPU）
- 特殊字符（公式、符号）处理合理
- 结果可缓存加速
