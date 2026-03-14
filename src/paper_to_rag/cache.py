"""
元数据缓存模块

提供元数据的持久化缓存，避免重复读取 Zotero
"""

import sqlite3
import json
from datetime import datetime
from typing import Optional, List, Dict
from pathlib import Path

from paper_to_rag.models import DocumentMetadata
from paper_to_rag.logger import get_logger

logger = get_logger(__name__)


class MetadataCache:
    """
    元数据缓存

    使用 SQLite 存储元数据，支持快速查询和更新
    """

    def __init__(self, cache_path: str = "data/cache/metadata.db"):
        """
        初始化元数据缓存

        Args:
            cache_path: 缓存数据库路径
        """
        self.cache_path = Path(cache_path).expanduser()
        self.cache_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

        logger.info(f"元数据缓存初始化: {self.cache_path}")

    def _init_db(self) -> None:
        """初始化数据库表"""
        with sqlite3.connect(self.cache_path) as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS metadata (
                    file_hash TEXT PRIMARY KEY,
                    zotero_key TEXT UNIQUE,
                    title TEXT,
                    authors TEXT,  -- JSON 数组
                    year INTEGER,
                    doi TEXT,
                    abstract TEXT,
                    keywords TEXT,  -- JSON 数组
                    publication_title TEXT,
                    pages TEXT,
                    item_type TEXT,
                    date_added TEXT,
                    date_modified TEXT,
                    extra TEXT,  -- JSON 对象
                    cached_at TEXT
                )
                """
            )

            conn.execute(
                """
                CREATE INDEX IF NOT EXISTS idx_zotero_key ON metadata(zotero_key)
                """
            )

            conn.execute(
                """
                CREATE INDEX IF NOT EXISTS idx_title ON metadata(title)
                """
            )

    def get(self, file_hash: str) -> Optional[DocumentMetadata]:
        """
        获取缓存的元数据

        Args:
            file_hash: 文件哈希

        Returns:
            Optional[DocumentMetadata]: 元数据，不存在则返回 None
        """
        try:
            with sqlite3.connect(self.cache_path) as conn:
                cursor = conn.execute(
                    """
                    SELECT file_hash, zotero_key, title, authors, year, doi,
                           abstract, keywords, publication_title, pages, item_type,
                           date_added, date_modified, extra
                    FROM metadata
                    WHERE file_hash = ?
                    """,
                    (file_hash,),
                )
                row = cursor.fetchone()
                if row:
                    return self._row_to_metadata(row)
                return None
        except Exception as e:
            logger.error(f"获取缓存失败: {e}")
            return None

    def set(
        self,
        metadata: DocumentMetadata,
        overwrite: bool = False
    ) -> bool:
        """
        设置元数据到缓存

        Args:
            metadata: 元数据对象
            overwrite: 是否覆盖已存在的记录

        Returns:
            bool: 是否成功
        """
        try:
            with sqlite3.connect(self.cache_path) as conn:
                # 检查是否存在
                if not overwrite:
                    cursor = conn.execute(
                        "SELECT 1 FROM metadata WHERE file_hash = ?",
                        (metadata.file_hash,),
                    )
                    if cursor.fetchone():
                        logger.debug(
                            f"元数据已存在，跳过: {metadata.file_hash}"
                        )
                        return False

                # 插入或更新
                conn.execute(
                    """
                    INSERT OR REPLACE INTO metadata (
                        file_hash, zotero_key, title, authors, year, doi,
                        abstract, keywords, publication_title, pages, item_type,
                        date_added, date_modified, extra, cached_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        metadata.file_hash,
                        metadata.zotero_key,
                        metadata.title,
                        json.dumps([a.display_name for a in metadata.authors]),
                        metadata.year,
                        metadata.doi,
                        metadata.abstract,
                        json.dumps(metadata.keywords),
                        metadata.publication_title,
                        metadata.pages,
                        metadata.item_type,
                        metadata.date.isoformat() if metadata.date else None,
                        metadata.date_modified.isoformat() if metadata.date_modified else None,
                        json.dumps(metadata.extra),
                        datetime.now().isoformat(),
                    ),
                )
                conn.commit()
                logger.info(f"元数据已缓存: {metadata.file_hash}")
                return True
        except Exception as e:
            logger.error(f"设置缓存失败: {e}")
            return False

    def get_by_zotero_key(
        self, zotero_key: str
    ) -> Optional[DocumentMetadata]:
        """
        通过 Zotero key 获取元数据

        Args:
            zotero_key: Zotero 项目 key

        Returns:
            Optional[DocumentMetadata]: 元数据
        """
        try:
            with sqlite3.connect(self.cache_path) as conn:
                cursor = conn.execute(
                    "SELECT * FROM metadata WHERE zotero_key = ?",
                    (zotero_key,),
                )
                row = cursor.fetchone()
                if row:
                    return self._row_to_metadata(row)
                return None
        except Exception as e:
            logger.error(f"通过 key 获取缓存失败: {e}")
            return None

    def search(
        self,
        title_pattern: Optional[str] = None,
        author_pattern: Optional[str] = None,
        year: Optional[int] = None,
        limit: int = 1000,
    ) -> List[DocumentMetadata]:
        """
        搜索缓存的元数据

        Args:
            title_pattern: 标题匹配模式
            author_pattern: 作者匹配模式
            year: 年份
            limit: 最大返回数量

        Returns:
            List[DocumentMetadata]: 匹配的元数据列表
        """
        try:
            with sqlite3.connect(self.cache_path) as conn:
                query = "SELECT * FROM metadata WHERE 1=1"
                params = []

                if title_pattern:
                    query += " AND title LIKE ?"
                    params.append(f"%{title_pattern}%")

                if author_pattern:
                    query += " AND authors LIKE ?"
                    params.append(f"%{author_pattern}%")

                if year:
                    query += " AND year = ?"
                    params.append(year)

                query += " ORDER BY date_added DESC LIMIT ?"
                params.append(limit)

                cursor = conn.execute(query, params)
                results = [
                    self._row_to_metadata(row) for row in cursor.fetchall()
                ]

                logger.info(f"搜索到 {len(results)} 个缓存记录")
                return results
        except Exception as e:
            logger.error(f"搜索缓存失败: {e}")
            return []

    def clear(self, older_than_days: Optional[int] = None) -> int:
        """
        清空缓存

        Args:
            older_than_days: 清空 N 天前的缓存，None 表示全部清空

        Returns:
            int: 清空的记录数
        """
        try:
            with sqlite3.connect(self.cache_path) as conn:
                if older_than_days:
                    cursor = conn.execute(
                        """
                        DELETE FROM metadata
                        WHERE datetime(cached_at) < datetime('now', '-{} days')
                        """,
                        (older_than_days,),
                    )
                else:
                    cursor = conn.execute("DELETE FROM metadata")

                deleted = cursor.rowcount
                conn.commit()
                logger.info(f"清空了 {deleted} 条缓存记录")
                return deleted
        except Exception as e:
            logger.error(f"清空缓存失败: {e}")
            return 0

    def _row_to_metadata(self, row: sqlite3.Row) -> DocumentMetadata:
        """
        将数据库行转换为 DocumentMetadata 对象

        Args:
            row: 数据库行

        Returns:
            DocumentMetadata: 元数据对象
        """
        from paper_to_rag.models import Author

        authors_json = row["authors"]
        authors = []
        if authors_json:
            authors_list = json.loads(authors_json)
            for name in authors_list:
                parts = name.split(", ")
                if len(parts) == 2:
                    authors.append(
                        Author(last_name=parts[0], first_name=parts[1])
                    )
                else:
                    authors.append(Author(full_name=name))

        extra = {}
        if row["extra"]:
            try:
                extra = json.loads(row["extra"])
            except json.JSONDecodeError:
                pass

        keywords = []
        if row["keywords"]:
            try:
                keywords = json.loads(row["keywords"])
            except json.JSONDecodeError:
                pass

        return DocumentMetadata(
            file_hash=row["file_hash"],
            zotero_key=row["zotero_key"],
            title=row["title"],
            authors=authors,
            year=row["year"],
            doi=row["doi"],
            abstract=row["abstract"],
            keywords=keywords,
            publication_title=row["publication_title"],
            pages=row["pages"],
            item_type=row["item_type"],
            date=datetime.fromisoformat(row["date_added"]) if row["date_added"] else None,
            date_modified=datetime.fromisoformat(row["date_modified"]) if row["date_modified"] else None,
            extra=extra,
        )

    def get_stats(self) -> Dict[str, any]:
        """
        获取缓存统计信息

        Returns:
            Dict[str, any]: 统计信息
        """
        try:
            with sqlite3.connect(self.cache_path) as conn:
                cursor = conn.execute("SELECT COUNT(*) as count FROM metadata")
                count = cursor.fetchone()["count"]

                cursor = conn.execute(
                    "SELECT MIN(cached_at) as oldest, MAX(cached_at) as newest FROM metadata"
                )
                time_row = cursor.fetchone()

                return {
                    "total_count": count,
                    "oldest_cache": time_row["oldest"],
                    "newest_cache": time_row["newest"],
                    "cache_path": str(self.cache_path),
                }
        except Exception as e:
            logger.error(f"获取缓存统计失败: {e}")
            return {"error": str(e)}


def get_metadata_cache(cache_path: str = "data/cache/metadata.db") -> MetadataCache:
    """
    获取元数据缓存实例

    Args:
        cache_path: 缓存数据库路径

    Returns:
        MetadataCache: 缓存实例
    """
    return MetadataCache(cache_path=cache_path)
