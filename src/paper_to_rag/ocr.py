"""
OCR 模块

集成 PaddleOCR，支持中文识别
"""

from pathlib import Path
from typing import Optional, List
import hashlib

from paper_to_rag.logger import get_logger

logger = get_logger(__name__)


class PaddleOCREngine:
    """
    PaddleOCR 引擎封装

    使用百度 PaddleOCR 进行中文 OCR 识别
    """

    def __init__(self, lang: str = "ch", use_gpu: bool = False):
        """
        初始化 PaddleOCR

        Args:
            lang: 语言代码 ('ch' = 中文简体, 'ch_tra' = 中文繁体)
            use_gpu: 是否使用 GPU
        """
        try:
            from paddleocr import PaddleOCR
            self.ocr = PaddleOCR(
                use_angle_cls=True,
                lang=lang,
                show_log=False,
                use_gpu=use_gpu,
            )
            self.lang = lang
            self.use_gpu = use_gpu
            logger.info(f"PaddleOCR 初始化: 语言={lang}, GPU={use_gpu}")
        except ImportError:
            logger.error("PaddleOCR 未安装，OCR 功能不可用")
            self.ocr = None

    def ocr_image(
        self, image_path: str, cache_dir: Optional[Path] = None
    ) -> Optional[str]:
        """
        OCR 识别图片

        Args:
            image_path: 图片路径
            cache_dir: 缓存目录

        Returns:
            Optional[str]: 识别的文本，失败返回 None
        """
        if self.ocr is None:
            return None

        # 检查缓存
        if cache_dir:
            cached = self._check_cache(image_path, cache_dir)
            if cached:
                logger.debug(f"使用缓存: {image_path}")
                return cached

        try:
            # 执行 OCR
            result = self.ocr.ocr(image_path, cls=True)

            # 提取文本
            text_lines = [line[-1][0] for line in result]
            text = "\n".join(text_lines)

            # 保存缓存
            if cache_dir:
                self._save_cache(image_path, text, cache_dir)

            return text

        except Exception as e:
            logger.error(f"PaddleOCR 失败: {e}")
            return None

    def ocr_images(
        self, image_paths: List[str], cache_dir: Optional[Path] = None
    ) -> List[Optional[str]]:
        """
        批量 OCR 识别图片

        Args:
            image_paths: 图片路径列表
            cache_dir: 缓存目录

        Returns:
            List[Optional[str]]: 识别的文本列表
        """
        if self.ocr is None:
            return [None] * len(image_paths)

        results = []
        for image_path in image_paths:
            result = self.ocr_image(image_path, cache_dir)
            results.append(result)

        return results

    def _check_cache(
        self, file_path: str, cache_dir: Path
    ) -> Optional[str]:
        """
        检查缓存

        Args:
            file_path: 文件路径
            cache_dir: 缓存目录

        Returns:
            Optional[str]: 缓存的文本，不存在返回 None
        """
        import os

        # 使用文件内容哈希作为缓存键
        with open(file_path, "rb") as f:
            cache_key = hashlib.md5(f.read()).hexdigest()

        cache_file = cache_dir / f"{cache_key}.txt"

        if cache_file.exists():
            with open(cache_file, "r", encoding="utf-8") as f:
                return f.read()

        return None

    def _save_cache(
        self, file_path: str, text: str, cache_dir: Path
    ) -> None:
        """
        保存缓存

        Args:
            file_path: 文件路径
            text: 识别的文本
            cache_dir: 缓存目录
        """
        import os

        with open(file_path, "rb") as f:
            cache_key = hashlib.md5(f.read()).hexdigest()

        cache_file = cache_dir / f"{cache_key}.txt"

        with open(cache_file, "w", encoding="utf-8") as f:
            f.write(text)

        logger.debug(f"缓存已保存: {cache_file.name}")

    def get_info(self) -> dict:
        """
        获取 OCR 引擎信息

        Returns:
            dict: 引擎信息
        """
        return {
            "available": self.ocr is not None,
            "lang": self.lang,
            "use_gpu": self.use_gpu,
        }


def get_ocr_engine(
    tool_name: str = "paddleocr",
    lang: str = "ch",
    use_gpu: bool = False,
) -> Optional[PaddleOCREngine]:
    """
    获取 OCR 引擎实例

    Args:
        tool_name: OCR 工具名称
        lang: 语言代码
        use_gpu: 是否使用 GPU

    Returns:
        Optional[PaddleOCREngine]: OCR 引擎实例
    """
    if tool_name == "paddleocr":
        return PaddleOCREngine(lang=lang, use_gpu=use_gpu)

    logger.warning(f"未知的 OCR 工具: {tool_name}")
    return None
