"""PDF 发现和提取模块测试"""

import pytest
import tempfile
from pathlib import Path

from paper_to_rag.discovery import PDFScanner, discover_pdfs, DiscoveryResult
from paper_to_rag.extractor import (
    PyMuPDFExtractor,
    get_extractor,
    TextLayerDetector,
    get_text_detector,
)
from paper_to_rag.ocr import get_ocr_engine


def test_discovery_empty_directory(tmp_path: Path):
    """测试空目录扫描"""
    empty_dir = tmp_path / "empty"
    empty_dir.mkdir()

    scanner = PDFScanner(max_workers=1)
    result = scanner.scan_directory(str(empty_dir))

    assert result.total_files == 0
    assert len(result.pdf_files) == 0


def test_discovery_with_pdfs(tmp_path: Path):
    """测试有 PDF 的目录"""
    test_dir = tmp_path / "test_pdfs"
    test_dir.mkdir()

    # 创建测试 PDF 文件（空文件用于测试）
    (test_dir / "paper1.pdf").touch()
    (test_dir / "paper2.pdf").touch()
    (test_dir / "paper3.pdf").touch()

    scanner = PDFScanner(max_workers=1)
    result = scanner.scan_directory(str(test_dir))

    assert result.total_files == 3
    assert len(result.pdf_files) == 3


def test_discovery_skip_duplicates(tmp_path: Path):
    """测试跳过重复文件"""
    test_dir = tmp_path / "test_duplicates"
    test_dir.mkdir()

    pdf_file = test_dir / "paper.pdf"
    pdf_file.touch()

    # 第一次扫描
    scanner = PDFScanner(max_workers=1)
    result1 = scanner.scan_directory(str(test_dir))

    assert result1.total_files == 1
    assert len(result1.pdf_files) == 1

    # 获取发现的哈希
    new_hashes = scanner.get_new_hashes()

    # 第二次扫描，跳过已知哈希
    result2 = scanner.scan_directory(
        str(test_dir),
        skip_existing=True,
        known_hashes=new_hashes,
    )

    assert result2.total_files == 1
    assert result2.skipped_files == 1


def test_discovery_filter_extensions(tmp_path: Path):
    """测试扩展名过滤"""
    test_dir = tmp_path / "test_extensions"
    test_dir.mkdir()

    # 创建混合文件
    (test_dir / "paper.pdf").touch()
    (test_dir / "doc.txt").touch()
    (test_dir / "image.jpg").touch()

    scanner = PDFScanner(file_extensions=[".pdf"], max_workers=1)
    result = scanner.scan_directory(str(test_dir))

    assert result.total_files == 1  # 只有 PDF


def test_text_detector():
    """测试文本层检测器"""
    detector = get_text_detector()

    # 测试不存在的文件
    result = detector.detect(Path("nonexistent.pdf"))
    assert result is False


def test_extractor_factory():
    """测试提取器工厂"""
    # 测试不存在的提取器
    extractor = get_extractor("unknown")
    assert extractor is None

    # 测试已安装的提取器（如果 PyMuPDF 已安装）
    pymupdf_extractor = get_extractor("pymupdf")
    assert pymupdf_extractor is not None or pymupdf_extractor.pymupdf is None


def test_pymupdf_extractor():
    """测试 PyMuPDF 提取器"""
    extractor = PyMuPDFExtractor()

    assert extractor.get_name() == "pymupdf"

    # 测试不存在的文件
    result = extractor.extract(Path("nonexistent.pdf"))
    assert result is None


def test_pymupdf_text_detection():
    """测试 PyMuPDF 文本层检测"""
    extractor = PyMuPDFExtractor()

    # 测试不存在的文件
    result = extractor.has_text_layer(Path("nonexistent.pdf"))
    assert result is False


def test_ocr_engine():
    """测试 OCR 引擎"""
    ocr_engine = get_ocr_engine("paddleocr")

    assert ocr_engine.get_info()["available"] is False  # PaddleOCR 未安装


def test_discovery_result():
    """测试发现结果数据类"""
    result = DiscoveryResult(
        total_files=10,
        pdf_files=[],  # 简化测试
        skipped_files=2,
        duplicate_files=1,
        failed_files=0,
        scan_duration=1.5,
    )

    assert result.total_files == 10
    assert result.pdf_files == []
    assert result.skipped_files == 2
    assert result.duplicate_files == 1
    assert result.failed_files == 0
    assert result.scan_duration == 1.5


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
