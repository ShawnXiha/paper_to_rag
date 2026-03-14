"""
Zotero 元数据读取模块

支持从 Zotero SQLite 数据库读取元数据
"""

import sqlite3
from datetime import datetime
from typing import List, Optional, Dict, Any
from pathlib import Path

from paper_to_rag.models import (
    DocumentMetadata,
    Author,
    ProcessingState,
)
from paper_to_rag.logger import get_logger

logger = get_logger(__name__)


class ZoteroReader:
    """
    Zotero SQLite 读取器

    支持：
    - 从 SQLite 数据库读取元数据
    - 解析 items、fields、creators
    - 缓存结果
    """

    # Zotero 字段类型常量
    FIELD_TYPE_TITLE = 1
    FIELD_TYPE_ABSTRACT = 14
    FIELD_TYPE_DOI = 26
    FIELD_TYPE_PUBLICATION_TITLE = 12
    FIELD_TYPE_PAGES = 21
    FIELD_TYPE_VOLUME = 22
    FIELD_TYPE_ISSUE = 23
    FIELD_TYPE_DATE = 28
    FIELD_TYPE_EXTRA = "extra"

    def __init__(self, database_path: str, cache_enabled: bool = True):
        """
        初始化 Zotero 读取器

        Args:
            database_path: zotero.sqlite 文件路径
            cache_enabled: 是否启用缓存
        """
        self.database_path = Path(database_path).expanduser()
        self.cache_enabled = cache_enabled
        self._metadata_cache: Dict[str, DocumentMetadata] = {}

        logger.info(f"Zotero 读取器初始化: {self.database_path}")

    def _connect(self) -> sqlite3.Connection:
        """
        创建数据库连接

        Returns:
            sqlite3.Connection: 数据库连接
        """
        # 使用只读连接，避免锁定问题
        conn = sqlite3.connect(
            f"file:{self.database_path}?mode=ro",
            uri=True,
            check_same_thread=False
        )
        conn.row_factory = sqlite3.Row
        return conn

    def _get_field_value(
        self, conn: sqlite3.Connection, item_id: int, field_type: int
    ) -> Optional[str]:
        """
        获取字段值

        Args:
            conn: 数据库连接
            item_id: 项目 ID
            field_type: 字段类型

        Returns:
            Optional[str]: 字段值
        """
        cursor = conn.execute(
            """
            SELECT value
            FROM itemData
            WHERE itemID = ? AND fieldID = ?
            LIMIT 1
            """,
            (item_id, field_type),
        )
        row = cursor.fetchone()
        return row["value"] if row else None

    def _get_creators(
        self, conn: sqlite3.Connection, item_id: int
    ) -> List[Author]:
        """
        获取创作者列表

        Args:
            conn: 数据库连接
            item_id: 项目 ID

        Returns:
            List[Author]: 作者列表
        """
        cursor = conn.execute(
            """
            SELECT c.firstName, c.lastName, c.creatorTypeID
            FROM itemCreators ic
            JOIN creators c ON ic.creatorID = c.creatorID
            WHERE ic.itemID = ?
            ORDER BY ic.orderIndex
            """,
            (item_id,),
        )

        authors = []
        for row in cursor.fetchall():
            authors.append(
                Author(
                    first_name=row["firstName"],
                    last_name=row["lastName"],
                    full_name=None,
                )
            )
        return authors

    def read_metadata_by_key(
        self, zotero_key: str
    ) -> Optional[DocumentMetadata]:
        """
        通过 Zotero key 读取元数据

        Args:
            zotero_key: Zotero 项目 key

        Returns:
            Optional[DocumentMetadata]: 元数据
        """
        if self.cache_enabled and zotero_key in self._metadata_cache:
            return self._metadata_cache[zotero_key]

        try:
            with self._connect() as conn:
                # 查询项目
                cursor = conn.execute(
                    """
                    SELECT itemID, key, itemTypeID, dateAdded, dateModified
                    FROM items
                    WHERE key = ?
                    LIMIT 1
                    """,
                    (zotero_key,),
                )
                item_row = cursor.fetchone()

                if not item_row:
                    logger.warning(f"未找到 Zotero 项目: {zotero_key}")
                    return None

                item_id = item_row["itemID"]

                # 读取元数据
                metadata = DocumentMetadata(
                    zotero_key=zotero_key,
                    title=self._get_field_value(
                        conn, item_id, self.FIELD_TYPE_TITLE
                    ),
                    abstract=self._get_field_value(
                        conn, item_id, self.FIELD_TYPE_ABSTRACT
                    ),
                    doi=self._get_field_value(
                        conn, item_id, self.FIELD_TYPE_DOI
                    ),
                    publication_title=self._get_field_value(
                        conn, item_id, self.FIELD_TYPE_PUBLICATION_TITLE
                    ),
                    pages=self._get_field_value(
                        conn, item_id, self.FIELD_TYPE_PAGES
                    ),
                    item_type=self._get_item_type_name(conn, item_row["itemTypeID"]),
                    authors=self._get_creators(conn, item_id),
                    date_added=datetime.fromisoformat(item_row["dateAdded"]),
                    date_modified=datetime.fromisoformat(item_row["dateModified"]),
                )

                # 缓存结果
                if self.cache_enabled:
                    self._metadata_cache[zotero_key] = metadata

                return metadata

        except Exception as e:
            logger.error(f"读取 Zotero 元数据失败: {e}")
            return None

    def read_metadata_by_path(
        self, file_path: str, file_hash: str
    ) -> Optional[DocumentMetadata]:
        """
        通过文件路径和哈希查找元数据

        注意：这需要额外的映射（路径 -> Zotero key）
        或者通过附件信息关联

        Args:
            file_path: 文件路径
            file_hash: 文件哈希

        Returns:
            Optional[DocumentMetadata]: 元数据
        """
        # TODO: 实现路径到 key 的映射
        # 当前实现返回空元数据
        return DocumentMetadata(file_hash=file_hash)

    def _get_item_type_name(self, conn: sqlite3.Connection, item_type_id: int) -> str:
        """
        获取项目类型名称

        Args:
            conn: 数据库连接
            item_type_id: 项目类型 ID

        Returns:
            str: 类型名称
        """
        cursor = conn.execute(
            """
            SELECT typeName
            FROM itemTypes
            WHERE itemTypeID = ?
            LIMIT 1
            """,
            (item_type_id,),
        )
        row = cursor.fetchone()
        return row["typeName"] if row else "unknown"

    def search_items(
        self,
        title_pattern: Optional[str] = None,
        author_pattern: Optional[str] = None,
        year: Optional[int] = None,
        limit: int = 1000,
    ) -> List[DocumentMetadata]:
        """
        搜索 Zotero 项目

        Args:
            title_pattern: 标题匹配模式
            author_pattern: 作者匹配模式
            year: 年份
            limit: 最大返回数量

        Returns:
            List[DocumentMetadata]: 匹配的元数据列表
        """
        try:
            with self._connect() as conn:
                query = """
                SELECT i.itemID, i.key, i.itemTypeID, i.dateAdded, i.dateModified
                FROM items i
                WHERE 1=1
                """

                params = []

                if title_pattern:
                    query += " AND EXISTS (SELECT 1 FROM itemData WHERE itemID = i.itemID AND fieldID = ? AND value LIKE ?)"
                    params.extend([self.FIELD_TYPE_TITLE, f"%{title_pattern}%"])

                if author_pattern:
                    query += """
                    AND EXISTS (
                        SELECT 1 FROM itemCreators ic
                        JOIN creators c ON ic.creatorID = c.creatorID
                        WHERE ic.itemID = i.itemID
                        AND (c.firstName LIKE ? OR c.lastName LIKE ?)
                    )
                    """
                    params.extend([f"%{author_pattern}%", f"%{author_pattern}%"])

                if year:
                    query += " AND CAST(strftime('%Y', i.dateAdded) AS INTEGER) = ?"
                    params.append(year)

                query += " ORDER BY i.dateAdded DESC LIMIT ?"
                params.append(limit)

                cursor = conn.execute(query, params)
                results = []

                for row in cursor.fetchall():
                    item_id = row["itemID"]
                    metadata = DocumentMetadata(
                        zotero_key=row["key"],
                        title=self._get_field_value(
                            conn, item_id, self.FIELD_TYPE_TITLE
                        ),
                        abstract=self._get_field_value(
                            conn, item_id, self.FIELD_TYPE_ABSTRACT
                        ),
                        doi=self._get_field_value(
                            conn, item_id, self.FIELD_TYPE_DOI
                        ),
                        publication_title=self._get_field_value(
                            conn, item_id, self.FIELD_TYPE_PUBLICATION_TITLE
                        ),
                        pages=self._get_field_value(
                            conn, item_id, self.FIELD_TYPE_PAGES
                        ),
                        year=year,  # 从搜索条件获取
                        authors=self._get_creators(conn, item_id),
                        date_added=datetime.fromisoformat(row["dateAdded"]),
                        date_modified=datetime.fromisoformat(row["dateModified"]),
                    )
                    results.append(metadata)

                logger.info(f"搜索到 {len(results)} 个匹配项")
                return results

        except Exception as e:
            logger.error(f"搜索 Zotero 项目失败: {e}")
            return []

    def clear_cache(self) -> None:
        """清空元数据缓存"""
        self._metadata_cache.clear()
        logger.info("Zotero 元数据缓存已清空")

    def get_cache_stats(self) -> Dict[str, Any]:
        """
        获取缓存统计信息

        Returns:
            Dict[str, Any]: 缓存统计
        """
        return {
            "enabled": self.cache_enabled,
            "size": len(self._metadata_cache),
            "keys": list(self._metadata_cache.keys()),
        }


def get_zotero_reader(database_path: str, cache_enabled: bool = True) -> ZoteroReader:
    """
    获取 Zotero 读取器实例

    Args:
        database_path: zotero.sqlite 文件路径
        cache_enabled: 是否启用缓存

    Returns:
        ZoteroReader: Zotero 读取器实例
    """
    return ZoteroReader(database_path=database_path, cache_enabled=cache_enabled)
