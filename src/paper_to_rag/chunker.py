"""
文档切分模块

将提取的内容切分为适合向量检索的 chunk
"""

from typing import List, Optional, Tuple
from dataclasses import dataclass
from pathlib import Path
import re

from paper_to_rag.models import (
    ExtractedContent,
    TextChunk,
    ChunkMetadata,
)
from paper_to_rag.logger import get_logger

logger = get_logger(__name__)


@dataclass
class ChunkerConfig:
    """切分器配置"""
    chunk_size: int = 512
    chunk_overlap: int = 50
    max_chunk_size: int = 1024  # 最大 chunk 大小
    respect_headers: bool = True
    respect_paragraphs: bool = True
    respect_sentences: bool = True


class MarkdownChunker:
    """
    Markdown 智能切分器

    支持：
    - 标题级别切分
    - 段落切分
    - 句子切分
    - 固定长度切分
    """

    def __init__(self, config: ChunkerConfig = None):
        """
        初始化切分器

        Args:
            config: 切分器配置
        """
        self.config = config or ChunkerConfig()

    def chunk(
        self, content: ExtractedContent
    ) -> List[TextChunk]:
        """
        切分内容

        Args:
            content: 提取的内容

        Returns:
            List[TextChunk]: 切分后的 chunk 列表
        """
        lines = content.content.split("\n")

        # 首先按结构切分（标题、段落）
        structured_chunks = self._chunk_by_structure(lines)

        # 如果切分不够细，再按长度细分
        final_chunks = []
        for chunk in structured_chunks:
            if len(chunk) > self.config.chunk_size:
                sub_chunks = self._chunk_by_length(chunk)
                final_chunks.extend(sub_chunks)
            else:
                final_chunks.append(chunk)

        # 构建 TextChunk 对象
        chunks = []
        for idx, text in enumerate(final_chunks):
            chunk_id = self._generate_chunk_id(content, idx)
            chunk = TextChunk(
                chunk_id=chunk_id,
                content=text,
                metadata=self._build_chunk_metadata(content, idx),
                chunk_index=idx,
                page_range=None,  # 需要从源文件提取
            )
            chunks.append(chunk)

        logger.info(f"切分完成: {len(chunks)} 个 chunks")
        return chunks

    def _chunk_by_structure(self, lines: List[str]) -> List[str]:
        """
        按 Markdown 结构切分

        Args:
            lines: Markdown 行列表

        Returns:
            List[str]: 切分后的文本块列表
        """
        chunks = []
        current_chunk = []

        for line in lines:
            # 检测标题（# ## ### 等）
            if self.config.respect_headers and self._is_header(line):
                if current_chunk:
                    chunks.append("\n".join(current_chunk))
                current_chunk = []
                current_chunk.append(line)
            # 检测段落（空行分隔）
            elif self.config.respect_paragraphs and not line.strip():
                if current_chunk:
                    chunks.append("\n".join(current_chunk))
                    current_chunk = []
            # 检测句结束（句号、问号、感叹号）
            elif self.config.respect_sentences and self._is_sentence_end(line):
                if current_chunk:
                    current_chunk.append(line)
                    chunks.append("\n".join(current_chunk))
                    current_chunk = []
                else:
                    current_chunk.append(line)
            else:
                current_chunk.append(line)

        # 添加最后一个 chunk
        if current_chunk:
            chunks.append("\n".join(current_chunk))

        return chunks

    def _is_header(self, line: str) -> bool:
        """
        检测是否为标题

        Args:
            line: 当前行

        Returns:
            bool: 是否为标题
        """
        stripped = line.strip()
        return (
            stripped.startswith("#")
            or stripped.startswith("##")
            or stripped.startswith("###")
            or stripped.startswith("####")
            or stripped.startswith("#####")
            or stripped.startswith("######")
        )

    def _is_sentence_end(self, line: str) -> bool:
        """
        检测是否为句结束

        Args:
            line: 当前行

        Returns:
            bool: 是否为句结束
        """
        stripped = line.strip()
        return stripped.endswith((".") or stripped.endswith("?") or stripped.endswith("!"))

    def _chunk_by_length(self, text: str) -> List[str]:
        """
        按固定长度切分

        Args:
            text: 要切分的文本

        Returns:
            List[str]: 切分后的文本列表
        """
        chunks = []
        start = 0

        while start < len(text):
            end = start + self.config.chunk_size

            # 尝试在边界处切分
            chunk = text[start:end]

            # 如果不在空格处切分，向后退到空格
            if end < len(text) and text[end].strip():
                # 找下一个空格
                next_space = text.find(" ", end)
                if next_space != -1:
                    chunk = text[start:next_space + 1]
                    end = next_space + 1

            chunks.append(chunk)
            start = end - self.config.chunk_overlap

        return chunks

    def _generate_chunk_id(
        self, content: ExtractedContent, index: int
    ) -> str:
        """
        生成 chunk ID

        Args:
            content: 提取的内容
            index: chunk 索引

        Returns:
            str: chunk ID
        """
        file_hash = content.pdf_doc.file_hash if content.pdf_doc else "unknown"
        return f"{file_hash}_{index:04d}"

    def _build_chunk_metadata(
        self, content: ExtractedContent, index: int
    ) -> dict:
        """
        构建 chunk 元数据

        Args:
            content: 提取的内容
            index: chunk 索引

        Returns:
            dict: chunk 元数据
        """
        return {
            "source_path": content.pdf_doc.path if content.pdf_doc else "",
            "file_hash": content.pdf_doc.file_hash if content.pdf_doc else "unknown",
            "zotero_key": content.metadata.zotero_key,
            "title": content.metadata.title,
            "authors": [a.display_name for a in content.metadata.authors],
            "year": content.metadata.year,
            "doi": content.metadata.doi,
        }


def get_chunker(config: ChunkerConfig = None) -> MarkdownChunker:
    """
    获取切分器实例

    Args:
        config: 切分器配置

    Returns:
        MarkdownChunker: 切分器实例
    """
    return MarkdownChunker(config=config)
