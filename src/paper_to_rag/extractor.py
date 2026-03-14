"""
PDF 提取器模块

定义抽象接口和具体实现
"""

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Optional
from datetime import datetime

from paper_to_rag.models import ExtractedContent, DocumentMetadata, Author
from paper_to_rag.logger import get_logger

logger = get_logger(__name__)


class PDFExtractor(ABC):
    """
    PDF 提取器抽象接口

    所有 PDF 提取器应实现此接口
    """

    @abstractmethod
    def extract(self, pdf_path: Path) -> Optional[ExtractedContent]:
        """
        提取 PDF 内容

        Args:
            pdf_path: PDF 文件路径

        Returns:
            Optional[ExtractedContent]: 提取的内容，失败则返回 None
        """
        pass

    @abstractmethod
    def has_text_layer(self, pdf_path: Path) -> bool:
        """
        检测 PDF 是否有可复制的文本层

        Args:
            pdf_path: PDF 文件路径

        Returns:
            bool: True 表示有文本层
        """
        pass

    @abstractmethod
    def get_name(self) -> str:
        """
        获取提取器名称

        Returns:
            str: 提取器名称
        """
        pass


class PyMuPDFExtractor(PDFExtractor):
    """
    PyMuPDF 提取器实现

    使用 PyMuPDF 快速提取文本，无 OCR 能力
    """

    def __init__(self):
        try:
            import pymupdf
            self.pymupdf = pymupdf
        except ImportError:
            logger.warning("PyMuPDF 未安装，此提取器将不可用")
            self.pymupdf = None

    def extract(self, pdf_path: Path) -> Optional[ExtractedContent]:
        """提取 PDF 内容（仅文本）"""
        if self.pymupdf is None:
            logger.error("PyMuPDF 未安装")
            return None

        try:
            doc = self.pymupdf.Document(pdf_path)

            # 提取文本
            text = doc.get_text()

            if not text or len(text.strip()) < 50:
                logger.warning(f"文本层为空或过短: {pdf_path}")
                return None

            # 构造元数据
            metadata = DocumentMetadata(
                title=doc.metadata.get("title", pdf_path.stem),
            )

            # 转换为 Markdown
            markdown_content = f"# {metadata.title}\n\n{text}"

            return ExtractedContent(
                pdf_doc=self._make_pdf_doc(pdf_path),
                metadata=metadata,
                content=markdown_content,
                extraction_method="text",
                quality_score=1.0,  # PyMuPDF 提取质量高
            )

        except Exception as e:
            logger.error(f"PyMuPDF 提取失败: {e}")
            return None

    def has_text_layer(self, pdf_path: Path) -> bool:
        """检测文本层"""
        if self.pymupdf is None:
            return False

        try:
            doc = self.pymupdf.Document(pdf_path)
            text = doc.get_text()
            return text and len(text.strip()) > 50
        except Exception:
            return False

    def get_name(self) -> str:
        """获取提取器名称"""
        return "pymupdf"

    def _make_pdf_doc(self, pdf_path: Path) -> "paper_to_rag.models.PDFDocument":
        """创建 PDF 文档对象"""
        from paper_to_rag.utils import compute_file_hash
        return paper_to_rag.models.PDFDocument(
            path=str(pdf_path),
            file_hash=compute_file_hash(pdf_path),
        )


class DoclingExtractor(PDFExtractor):
    """
    Docling 提取器实现

    使用 IBM Docling 进行结构化提取
    """

    def __init__(self):
        try:
            from docling.document_converter import DocumentConverter
            self.converter = DocumentConverter()
        except ImportError:
            logger.warning("Docling 未安装，此提取器将不可用")
            self.converter = None

    def extract(self, pdf_path: Path) -> Optional[ExtractedContent]:
        """提取 PDF 内容（结构化）"""
        if self.converter is None:
            logger.error("Docling 未安装")
            return None

        try:
            # 调用 Docling
            result = self.converter.convert(str(pdf_path))

            # 获取 Markdown
            markdown = result.document.export_to_markdown()

            # 获取元数据
            json_data = result.document.export_to_json_representation()

            # 解析 JSON 元数据
            import json
            metadata_json = json.loads(json_data) if isinstance(json_data, str) else json_data

            # 构造元数据
            metadata = DocumentMetadata(
                title=metadata_json.get("title", pdf_path.stem),
                abstract=metadata_json.get("abstract"),
            )

            return ExtractedContent(
                pdf_doc=self._make_pdf_doc(pdf_path),
                metadata=metadata,
                content=markdown,
                extraction_method="text",
                quality_score=0.9,  # Docling 质量评估
            )

        except Exception as e:
            logger.error(f"Docling 提取失败: {e}")
            return None

    def has_text_layer(self, pdf_path: Path) -> bool:
        """检测文本层（Docling 无法直接检测）"""
        # Docling 会处理所有 PDF，假设都有文本层或 OCR
        return True

    def get_name(self) -> str:
        """获取提取器名称"""
        return "docling"

    def _make_pdf_doc(self, pdf_path: Path) -> "paper_to_rag.models.PDFDocument":
        """创建 PDF 文档对象"""
        from paper_to_rag.utils import compute_file_hash
        return paper_to_rag.models.PDFDocument(
            path=str(pdf_path),
            file_hash=compute_file_hash(pdf_path),
        )


class MinerUExtractor(PDFExtractor):
    """
    MinerU 提取器实现

    使用上海 AI 实验室的 MinerU 进行高质量提取
    """

    def __init__(self):
        try:
            from magic_pdf.rw.DiskReaderWrapper import DiskReaderWrapper
            self.reader = DiskReaderWrapper()
        except ImportError:
            logger.warning("MinerU 未安装，此提取器将不可用")
            self.reader = None

    def extract(self, pdf_path: Path) -> Optional[ExtractedContent]:
        """提取 PDF 内容（高质量）"""
        if self.reader is None:
            logger.error("MinerU 未安装")
            return None

        try:
            # 调用 MinerU
            result = self.reader.read(str(pdf_path))

            # 获取 Markdown
            markdown = result["md_content"]

            # 获取 JSON 元数据
            metadata_json = result.get("model_json", {})

            # 解析元数据
            import json
            if isinstance(metadata_json, str):
                metadata_dict = json.loads(metadata_json)
            else:
                metadata_dict = metadata_json

            # 构造元数据
            metadata = DocumentMetadata(
                title=metadata_dict.get("title", pdf_path.stem),
                abstract=metadata_dict.get("abstract"),
                authors=self._parse_authors(metadata_dict),
            )

            return ExtractedContent(
                pdf_doc=self._make_pdf_doc(pdf_path),
                metadata=metadata,
                content=markdown,
                extraction_method="text",
                quality_score=0.95,  # MinerU 质量最高
            )

        except Exception as e:
            logger.error(f"MinerU 提取失败: {e}")
            return None

    def has_text_layer(self, pdf_path: Path) -> bool:
        """检测文本层（MinerU 无法直接检测）"""
        return True

    def get_name(self) -> str:
        """获取提取器名称"""
        return "mineru"

    def _make_pdf_doc(self, pdf_path: Path) -> "paper_to_rag.models.PDFDocument":
        """创建 PDF 文档对象"""
        from paper_to_rag.utils import compute_file_hash
        return paper_to_rag.models.PDFDocument(
            path=str(pdf_path),
            file_hash=compute_file_hash(pdf_path),
        )

    def _parse_authors(
        self, metadata_dict: dict
    ) -> List[Author]:
        """
        解析作者信息

        Args:
            metadata_dict: MinerU 元数据字典

        Returns:
            List[Author]: 作者列表
        """
        authors = []
        # MinerU 的作者格式需要根据实际输出调整
        # 这里是示例实现
        author_data = metadata_dict.get("authors", [])
        if isinstance(author_data, list):
            for author in author_data:
                if isinstance(author, str):
                    authors.append(Author(full_name=author))
                elif isinstance(author, dict):
                    authors.append(
                        Author(
                            first_name=author.get("first_name"),
                            last_name=author.get("last_name"),
                        )
                    )
        return authors


class TextLayerDetector:
    """
    文本层检测器

    使用 PyMuPDF 快速检测 PDF 是否有可复制的文本
    """

    def __init__(self):
        try:
            import pymupdf
            self.pymupdf = pymupdf
        except ImportError:
            logger.warning("PyMuPDF 未安装，文本层检测不可用")
            self.pymupdf = None

    def detect(self, pdf_path: Path) -> bool:
        """
        检测 PDF 是否有文本层

        Args:
            pdf_path: PDF 文件路径

        Returns:
            bool: True 表示有文本层
        """
        if self.pymupdf is None:
            return False

        try:
            doc = self.pymupdf.Document(pdf_path)

            # 检查第一页
            if doc.page_count == 0:
                return False

            page = doc[0]

            # 尝试获取文本
            text = page.get_text()

            # 如果文本不为空且长度合理，则认为有文本层
            return text and len(text.strip()) > 50

        except Exception as e:
            logger.error(f"文本层检测失败: {e}")
            return False


def get_extractor(
    tool_name: str,
) -> Optional[PDFExtractor]:
    """
    获取 PDF 提取器实例

    Args:
        tool_name: 提取器名称 (mineru, docling, pymupdf)

    Returns:
        Optional[PDFExtractor]: 提取器实例
    """
    extractors = {
        "mineru": MinerUExtractor,
        "docling": DoclingExtractor,
        "pymupdf": PyMuPDFExtractor,
    }

    extractor_class = extractors.get(tool_name)
    if extractor_class:
        return extractor_class()

    logger.warning(f"未知的提取器: {tool_name}")
    return None


def get_text_detector() -> Optional[TextLayerDetector]:
    """
    获取文本层检测器实例

    Returns:
        Optional[TextLayerDetector]: 检测器实例
    """
    return TextLayerDetector()
