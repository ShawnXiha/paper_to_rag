"""
PDF 发现模块

递归扫描目录，发现 PDF 文件并计算哈希
"""

from pathlib import Path
from typing import List, Set, Iterator, Optional
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass

from paper_to_rag.models import PDFDocument
from paper_to_rag.utils import compute_file_hash
from paper_to_rag.logger import get_logger

logger = get_logger(__name__)


@dataclass
class DiscoveryResult:
    """发现结果"""

    total_files: int
    pdf_files: List[PDFDocument]
    skipped_files: int
    duplicate_files: int
    failed_files: int
    scan_duration: float  # 秒


class PDFScanner:
    """
    PDF 扫描器

    功能：
    - 递归扫描目录
    - 计算文件哈希
    - 去重
    - 并行处理
    """

    def __init__(
        self,
        max_workers: int = 4,
        file_extensions: List[str] = None,
        recursive: bool = True,
    ):
        """
        初始化 PDF 扫描器

        Args:
            max_workers: 最大工作线程数
            file_extensions: 文件扩展名过滤
            recursive: 是否递归扫描
        """
        self.max_workers = max_workers
        self.file_extensions = file_extensions or [".pdf"]
        self.recursive = recursive
        self._seen_hashes: Set[str] = set()

    def scan_directory(
        self,
        source_path: str,
        skip_existing: bool = False,
        known_hashes: Optional[Set[str]] = None,
    ) -> DiscoveryResult:
        """
        扫描目录发现 PDF 文件

        Args:
            source_path: 源目录路径
            skip_existing: 是否跳过已知的哈希
            known_hashes: 已知的哈希集合（用于增量处理）

        Returns:
            DiscoveryResult: 扫描结果
        """
        import time
        start_time = time.time()

        source = Path(source_path).expanduser()

        if not source.exists():
            logger.error(f"源目录不存在: {source}")
            return DiscoveryResult(
                total_files=0,
                pdf_files=[],
                skipped_files=0,
                duplicate_files=0,
                failed_files=0,
                scan_duration=0,
            )

        logger.info(f"开始扫描: {source}")

        # 准备已知哈希集合
        if known_hashes is None:
            known_hashes = set()
        elif skip_existing:
            self._seen_hashes = known_hashes.copy()

        total_files = 0
        pdf_files = []
        skipped_files = 0
        duplicate_files = 0
        failed_files = 0

        # 查找所有 PDF 文件
        pdf_paths = self._find_pdfs(source)

        total_files = len(pdf_paths)
        logger.info(f"发现 {total_files} 个 PDF 文件")

        # 并行处理
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            futures = {
                executor.submit(self._process_pdf, path, known_hashes)
                for path in pdf_paths
            }

            for future in as_completed(futures):
                try:
                    result = future.result()
                    if result is None:
                        failed_files += 1
                    elif result == "skipped":
                        skipped_files += 1
                    elif result == "duplicate":
                        duplicate_files += 1
                    else:
                        pdf_files.append(result)
                except Exception as e:
                    logger.error(f"处理文件失败: {e}")
                    failed_files += 1

        scan_duration = time.time() - start_time

        logger.info(
            f"扫描完成: 总计={total_files}, "
            f"新增={len(pdf_files)}, "
            f"跳过={skipped_files}, "
            f"重复={duplicate_files}, "
            f"失败={failed_files}, "
            f"耗时={scan_duration:.2f}s"
        )

        return DiscoveryResult(
            total_files=total_files,
            pdf_files=pdf_files,
            skipped_files=skipped_files,
            duplicate_files=duplicate_files,
            failed_files=failed_files,
            scan_duration=scan_duration,
        )

    def _find_pdfs(self, directory: Path) -> List[Path]:
        """
        查找目录中的所有 PDF 文件

        Args:
            directory: 目录路径

        Returns:
            List[Path]: PDF 文件路径列表
        """
        if self.recursive:
            pdf_files = [
                p
                for ext in self.file_extensions
                for p in directory.rglob(f"*{ext}")
            ]
        else:
            pdf_files = [
                directory / f
                for f in directory.iterdir()
                if f.suffix.lower() in self.file_extensions
            ]

        logger.debug(f"找到 {len(pdf_files)} 个 PDF 文件")
        return pdf_files

    def _process_pdf(
        self,
        pdf_path: Path,
        known_hashes: Set[str],
    ) -> Optional[PDFDocument]:
        """
        处理单个 PDF 文件

        Args:
            pdf_path: PDF 文件路径
            known_hashes: 已知的哈希集合

        Returns:
            Optional[PDFDocument]: PDF 文档对象，None 表示跳过或重复
        """
        try:
            # 计算哈希
            file_hash = compute_file_hash(pdf_path)

            # 检查是否重复
            if file_hash in known_hashes:
                logger.debug(f"重复文件: {pdf_path.name}")
                return "duplicate"

            # 检查是否已处理
            if file_hash in self._seen_hashes:
                logger.debug(f"已处理文件: {pdf_path.name}")
                return "skipped"

            # 标记为已见
            self._seen_hashes.add(file_hash)

            # 获取文件信息
            file_size = pdf_path.stat().st_size if pdf_path.exists() else None

            return PDFDocument(
                path=str(pdf_path),
                file_hash=file_hash,
                file_size=file_size,
            )

        except Exception as e:
            logger.error(f"处理文件 {pdf_path} 失败: {e}")
            return None

    def get_new_hashes(self) -> Set[str]:
        """
        获取本次扫描中发现的新哈希集合

        Returns:
            Set[str]: 新哈希集合
        """
        return self._seen_hashes.copy()


def discover_pdfs(
    source_path: str,
    max_workers: int = 4,
    skip_existing: bool = False,
    known_hashes: Optional[Set[str]] = None,
) -> DiscoveryResult:
    """
    发现 PDF 文件的便捷函数

    Args:
        source_path: 源目录路径
        max_workers: 最大工作线程数
        skip_existing: 是否跳过已知的哈希
        known_hashes: 已知的哈希集合

    Returns:
        DiscoveryResult: 扫描结果
    """
    scanner = PDFScanner(max_workers=max_workers)
    return scanner.scan_directory(source_path, skip_existing, known_hashes)
