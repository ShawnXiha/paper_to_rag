# 贡献指南

欢迎为 Paper to RAG 项目做出贡献！本文档将指导你如何参与项目开发。

---

## 目录

- [行为准则](#行为准则)
- [如何贡献](#如何贡献)
- [开发流程](#开发流程)
- [代码风格](#代码风格)
- [测试要求](#测试要求)
- [提交 PR](#提交-pr)
- [问题报告](#问题报告)

---

## 行为准则

- 尊重所有贡献者
- 接受建设性批评
- 专注于对社区最有利的事情
- 对不同观点保持开放态度

---

## 如何贡献

### 报告问题

1. 在 [GitHub Issues](https://github.com/your-username/paper_to_rag/issues) 搜索现有问题
2. 如果问题不存在，创建新问题
3. 提供详细的信息：
   - 复现步骤
   - 期望行为
   - 实际行为
   - 环境信息（操作系统、Python 版本等）
   - 相关日志

### 提出功能请求

1. 先在 Issues 中讨论
2. 说明功能的使用场景
3. 提供可能的实现方案
4. 等待维护者确认

### 修复 Bug

1. 先确认 Bug 确实存在
2. 在 Issues 中声明你要修复
3. 创建分支进行修复
4. 提交 PR

### 添加新功能

1. 先在 Issues 中讨论
2. 等待设计方案确认
3. 创建功能分支
4. 实现功能（包括测试）
5. 更新文档
6. 提交 PR

---

## 开发流程

### 1. 设置开发环境

```bash
# 克隆仓库
git clone https://github.com/your-username/paper_to_rag.git
cd paper_to_rag

# 创建虚拟环境
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
# 或 .venv\Scripts\activate  # Windows

# 安装开发依赖
pip install -e ".[dev]"
```

### 2. 创建功能分支

```bash
# 从主分支创建
git checkout -b feature/your-feature-name

# 或修复 bug
git checkout -b fix/your-bug-fix
```

### 3. 进行开发

- 遵循代码风格指南
- 编写测试
- 更新文档

### 4. 运行测试

```bash
# 运行所有测试
pytest

# 运行特定测试
pytest tests/test_utils.py

# 生成覆盖率报告
pytest --cov=paper_to_rag --cov-report=html
```

### 5. 提交代码

```bash
git add .
git commit -m "feat: add new PDF extractor"

# 使用约定式提交格式
# feat: 新功能
# fix: 修复 bug
# docs: 文档更新
# test: 测试相关
# refactor: 重构
# style: 代码风格
# chore: 构建/工具相关
```

---

## 代码风格

### Python 代码规范

遵循 PEP 8 规范：

```python
# ✅ 好的代码风格
def process_document(file_path: str) -> dict:
    """处理文档并返回结果。"""
    if not Path(file_path).exists():
        raise FileNotFoundError(f"文件不存在: {file_path}")

    with open(file_path, "r") as f:
        content = f.read()

    return {"content": content}


# ❌ 不好的代码风格
def process_document(path):
    if not os.path.exists(path):
        raise Exception("file not found")
    f=open(path)
    c=f.read()
    return {'c':c}
```

### 类型注解

所有公共函数应有类型注解：

```python
# ✅ 有类型注解
def classify(content: ExtractedContent) -> ClassificationResult:
    """对提取的内容进行分类。"""
    return classifier.classify(content)

# ❌ 缺少类型注解
def classify(content):
    return classifier.classify(content)
```

### 文档字符串

所有模块、类、函数应有文档字符串：

```python
"""模块文档字符串。

这个模块提供文档分类功能。
"""

class Classifier:
    """分类器基类。

    所有分类器应继承此类并实现 classify 方法。
    """

    def classify(self, content: ExtractedContent) -> ClassificationResult:
        """对内容进行分类。

        Args:
            content: 要分类的内容

        Returns:
            ClassificationResult: 分类结果

        Raises:
            ValueError: 当内容为空时
        """
        pass
```

### 命名规范

```python
# 类名：PascalCase
class PDFExtractor:
    pass

# 函数/变量：snake_case
def extract_text(file_path: str) -> str:
    text = ""
    return text

# 常量：UPPER_SNAKE_CASE
MAX_FILE_SIZE = 1024 * 1024 * 10  # 10MB

# 私有函数：前导下划线
def _helper_function():
    pass
```

---

## 测试要求

### 测试覆盖

新功能必须有单元测试，覆盖率应 > 80%。

### 测试结构

```python
import pytest
from pathlib import Path

def test_feature_simple_case():
    """测试功能的简单情况。"""
    # Arrange
    input_value = "test"

    # Act
    result = process(input_value)

    # Assert
    assert result == "expected"

def test_feature_edge_case():
    """测试功能的边界情况。"""
    result = process("")
    assert result == ""

def test_feature_error_case():
    """测试功能的错误情况。"""
    with pytest.raises(ValueError):
        process(None)
```

### 使用 Fixture

```python
@pytest.fixture
def sample_content():
    """提供测试样本内容。"""
    return ExtractedContent(
        pdf_doc=PDFDocument(path="test.pdf", file_hash="123", zotero_key="KEY001", file_size=1024),
        metadata=DocumentMetadata(title="Test"),
        content="test content",
        extraction_method="text",
    )

def test_with_fixture(sample_content):
    result = classify(sample_content)
    assert result.topics == ["test"]
```

---

## 提交 PR

### PR 前检查清单

- [ ] 代码通过所有测试
- [ ] 代码覆盖率不降低
- [ ] 有相应的测试
- [ ] 更新了相关文档
- [ ] 提交信息符合约定式提交规范
- [ ] 代码符合项目风格

### PR 标题格式

```
<类型>: 简短描述

类型包括：
- feat: 新功能
- fix: Bug 修复
- docs: 文档更新
- test: 测试相关
- refactor: 重构
- style: 代码风格
- chore: 构建/工具相关
```

### PR 描述模板

```markdown
## 变更说明
简要描述这个 PR 做了什么。

## 变更类型
- [ ] 新功能
- [ ] Bug 修复
- [ ] 文档更新
- [ ] 重构
- [ ] 其他

## 相关 Issue
Closes #<issue_number>

## 测试
- [ ] 添加了新测试
- [ ] 所有测试通过
- [ ] 更新了测试文档

## 截图/日志
如果有必要，提供截图或日志。

## 检查清单
- [ ] 代码符合项目风格
- [ ] 测试覆盖率 > 80%
- [ ] 更新了相关文档
- [ ] 通过了 CI 检查
```

---

## 项目结构

```
paper_to_rag/
├── src/paper_to_rag/      # 源代码
│   ├── __init__.py        # 模块导出
│   ├── cli.py            # CLI 命令
│   ├── config.py         # 配置管理
│   ├── models.py         # 数据模型
│   ├── logger.py         # 日志配置
│   ├── utils.py         # 工具函数
│   ├── discovery.py     # PDF 发现
│   ├── extractor.py     # PDF 提取
│   ├── ocr.py           # OCR 引擎
│   ├── classification.py # 分类模块
│   ├── chunker.py       # 文本切分
│   ├── vectorizer.py    # 向量化
│   ├── vector_store.py  # 向量库
│   ├── cache.py         # 元数据缓存
│   ├── zotero.py        # Zotero 集成
│   └── pipeline.py      # 流水线编排
├── tests/               # 测试
│   ├── __init__.py
│   ├── test_utils.py
│   ├── test_metadata.py
│   ├── test_pdf.py
│   ├── test_classification.py
│   ├── test_vector.py
│   └── integration_test.py
├── docs/                # 文档
│   ├── planning/        # 设计文档
│   ├── research/        # 调研报告
│   └── USER_GUIDE.md   # 用户指南
├── configs/             # 配置文件
│   └── config.yaml
├── data/                # 数据目录
│   ├── processed/
│   ├── review/
│   ├── cache/
│   └── logs/
└── pyproject.toml       # 项目配置
```

---

## 开发建议

### 1. 保持模块化

```python
# ✅ 好的模块化设计
class PDFExtractor:
    def extract(self, file_path: Path) -> ExtractedContent:
        """提取 PDF 内容。"""
        pass

class PyMuPDFExtractor(PDFExtractor):
    def extract(self, file_path: Path) -> ExtractedContent:
        """使用 PyMuPDF 提取。"""
        pass

class DoclingExtractor(PDFExtractor):
    def extract(self, file_path: Path) -> ExtractedContent:
        """使用 Docling 提取。"""
        pass
```

### 2. 使用工厂模式

```python
def get_extractor(tool_name: str) -> Optional[PDFExtractor]:
    """根据工具名称获取提取器。"""
    extractors = {
        "pymupdf": PyMuPDFExtractor,
        "docling": DoclingExtractor,
        "mineru": MinerUExtractor,
    }
    extractor_class = extractors.get(tool_name)
    return extractor_class() if extractor_class else None
```

### 3. 错误处理

```python
# ✅ 好的错误处理
def extract_pdf(file_path: Path) -> ExtractedContent:
    """提取 PDF 内容。"""
    try:
        return _do_extract(file_path)
    except FileNotFoundError:
        logger.error(f"文件不存在: {file_path}")
        raise
    except Exception as e:
        logger.error(f"提取失败: {e}")
        raise ExtractionError(f"无法提取 {file_path}") from e
```

### 4. 日志记录

```python
from paper_to_rag.logger import get_logger

logger = get_logger(__name__)

def process_document(doc: PDFDocument):
    logger.info(f"开始处理文档: {doc.path}")
    try:
        # 处理逻辑
        logger.debug(f"文档大小: {doc.file_size}")
        logger.info(f"处理完成")
    except Exception as e:
        logger.error(f"处理失败: {e}")
        raise
```

---

## 代码审查

### 审查要点

1. **功能性**: 代码是否实现了预期功能
2. **可读性**: 代码是否易于理解
3. **可维护性**: 代码是否易于维护和扩展
4. **测试**: 是否有充分的测试覆盖
5. **文档**: 是否有必要的文档和注释

### 审查态度

- 建设性的批评
- 解释提出的问题
- 对代码本身而非个人
- 感谢贡献者的工作

---

## 发布流程

### 版本号

遵循语义化版本：`MAJOR.MINOR.PATCH`

- MAJOR: 不兼容的 API 变更
- MINOR: 向后兼容的功能新增
- PATCH: 向后兼容的 Bug 修复

### 发布步骤

1. 更新版本号：`src/paper_to_rag/__init__.py`
2. 更新 CHANGELOG.md
3. 创建 Git 标签
4. 构建发布包
5. 发布到 PyPI

---

## 获取帮助

- 查看文档：`docs/` 目录
- 查看代码：源代码中的注释和文档字符串
- 提问：[GitHub Discussions](https://github.com/your-username/paper_to_rag/discussions)

---

感谢你的贡献！

---

**最后更新**: 2026-03-14
