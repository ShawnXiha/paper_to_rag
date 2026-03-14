"""
CLI 模块 - 命令行接口（完整集成版本）

集成所有已实现的模块，提供完整的命令行工具
"""

from pathlib import Path
from typing import List, Optional, Dict, Any

import typer
from rich.console import Console
from rich.progress import track, Progress
from rich.table import Table as RichTable

from paper_to_rag.config import config
from paper_to_rag.logger import setup_logging, get_logger, logger
from paper_to_rag.models import (
    DocumentMetadata,
    PDFDocument,
    ExtractedContent,
    ClassifiedDocument,
    ChunkMetadata,
)
from paper_to_rag.discovery import discover_pdfs, DiscoveryResult
from paper_to_rag.zotero import get_zotero_reader
from paper_to_rag.extractor import get_extractor
from paper_to_rag.ocr import get_ocr_engine
from paper_to_rag.classification import (
    get_classifiers,
    create_topic_configs,
)
from paper_to_rag.chunker import get_chunker
from paper_to_rag.vectorizer import get_vectorizer
from paper_to_rag.vector_store import get_vector_store

# 初始化日志
setup_logging(config.logging)

console = Console()

# 创建 CLI 应用
app = typer.Typer(
    name="paper-to-rag",
    help="Process Zotero PDFs and build multi-topic RAG knowledge bases",
    add_completion=False,
)


@app.command()
def scan(
    source: Optional[Path] = typer.Argument(None, help="Zotero 存储路径"),
    recursive: bool = typer.Option(True, help="递归扫描"),
    verbose: bool = typer.Option(False, "--verbose", "-v", help="详细输出"),
):
    """
    扫描并发现 PDF 文件
    """
    if verbose:
        logger.setLevel("DEBUG")

    source_path = str(source or config.zotero.storage_path)

    console.print("[bold cyan]扫描 PDF 文件...[/bold cyan]")

    result: DiscoveryResult = discover_pdfs(
        source_path=source_path,
        max_workers=config.processing.max_workers,
        recursive=recursive,
    )

    # 显示结果
    console.print(f"\n[bold green]发现 {result.total_files} 个 PDF 文件[/bold green]")
    console.print(f"  [bold blue]新增[/bold blue]: {len(result.pdf_files)} 个")
    if result.skipped_files > 0:
        console.print(f"  [bold yellow]跳过[/bold yellow]: {result.skipped_files} 个")
    if result.duplicate_files > 0:
        console.print(f"  [bold red]重复[/bold red]: {result.duplicate_files} 个")
    if result.failed_files > 0:
        console.print(f"  [bold red]失败[/bold red]: {result.failed_files} 个")

    console.print(f"  [dim]耗时: {result.scan_duration:.2f}s[/dim]")
    console.print(f"\n[dim]使用 'paper-to-rag run' 执行完整流程[/dim]")


@app.command()
def extract(
    files: List[Path] = typer.Argument(None, help="要提取的 PDF 文件列表"),
    use_ocr: bool = typer.Option(False, "--use-ocr", help="强制使用 OCR"),
    no_ocr: bool = typer.Option(False, "--no-ocr", help="禁用 OCR"),
):
    """
    提取 PDF 文本
    """
    if use_ocr and no_ocr:
        console.print("[bold red]错误: --use-ocr 和 --no-ocr 不能同时使用[/bold red]")
        raise typer.Exit(1)

    console.print("[bold cyan]提取 PDF 文本...[/bold cyan]")

    # 获取 Zotero 读取器
    zotero = get_zotero_reader(
        database_path=config.zotero.database_path,
        cache_enabled=True,
    )

    # 获取提取器
    extractor = get_extractor(config.extraction.pdf_tool)

    # 获取 OCR 引擎
    if use_ocr or config.extraction.ocr_enabled:
        ocr = get_ocr_engine(config.extraction.ocr_tool)
    else:
        ocr = None

    # TODO: 实现完整的提取流程
    # 1. 文本层检测
    # 2. 提取内容
    # 3. OCR（如需要）
    # 4. 保存结果

    console.print("[bold yellow]提取功能待完整集成[/bold yellow]")
    console.print("[dim]提示: 现已实现基本框架，各模块可以独立使用[/dim]")


@app.command()
def classify(
    files: List[Path] = typer.Argument(None, help="要分类的文档文件列表"),
    threshold: Optional[float] = typer.Option(
        None, "--threshold", "-t", help="置信度阈值"
    ),
):
    """
    分类文档
    """
    console.print("[bold cyan]分类文档...[/bold cyan]")

    # 创建主题配置
    topic_configs = create_topic_configs(config.topics)

    # 获取分类器
    classifiers = get_classifiers(topic_configs)

    # TODO: 从文件读取内容并分类
    console.print("[bold yellow]分类功能待完整集成[/bold yellow]")


@app.command()
def index(
    files: List[Path] = typer.Argument(None, help="要索引的文档文件列表"),
):
    """
    构建向量索引
    """
    console.print("[bold cyan]构建向量索引...[/bold cyan]")

    # 获取向量库
    vector_store = get_vector_store(store_type=config.indexing.vector_store)

    # 获取切分器
    chunker = get_chunker(
        chunk_size=config.indexing.chunk_size,
        chunk_overlap=config.indexing.chunk_overlap,
    )

    # 获取向量化器
    vectorizer = get_vectorizer(
        batch_size=config.indexing.batch_size,
    )

    # TODO: 完整索引流程
    console.print("[bold yellow]索引功能待完整集成[/bold yellow]")


@app.command()
def run(
    source: Optional[Path] = typer.Argument(None, help="Zotero 存储路径"),
    topics: Optional[List[str]] = typer.Option(
        None, "--topics", help="指定处理的主题（逗号分隔）"
    ),
    dry_run: bool = typer.Option(False, "--dry-run", help="模拟运行"),
    skip_existing: bool = typer.Option(None, "--skip-existing", help="跳过已处理文件"),
    force_reprocess: bool = typer.Option(False, "--force", help="强制重新处理"),
):
    """
    运行完整流水线
    """
    if dry_run and force_reprocess:
        console.print("[bold red]错误: --dry-run 与 --force 不能同时使用[/bold red]")
        raise typer.Exit(1)

    console.print("[bold green]运行完整流水线...[/bold green]")

    from paper_to_rag.pipeline import PipelineOrchestrator

    source_path = str(source or config.zotero.storage_path)
    selected_topics = topics or list(config.topics.keys())

    # 创建流水线编排器
    pipeline = PipelineOrchestrator(
        max_workers=config.processing.max_workers,
        chunk_size=config.indexing.chunk_size,
        chunk_overlap=config.indexing.chunk_overlap,
        batch_size=config.indexing.batch_size,
    )

    # 执行流水线
    result = pipeline.run(
        source_path=source_path,
        topics=selected_topics,
        dry_run=dry_run,
        skip_existing=skip_existing,
        force_reprocess=force_reprocess,
    )

    # 显示结果
    _display_pipeline_result(result)


def _display_pipeline_result(result) -> None:
    """显示流水线执行结果"""
    console.print("\n[bold]───────────────────────────────────────────────────[/bold]")
    console.print(f"[bold]流水线完成[/bold]")

    # 创建结果表格
    table = RichTable(title="处理统计")
    table.add_column("指标", style="cyan")
    table.add_column("数值", style="green")

    table.add_row("发现文件", f"{result.total_files:,}")
    table.add_row("新增处理", f"{result.successful:,}")
    table.add_row("失败", f"{result.failed:,}")
    table.add_row("跳过", f"{result.skipped:,}")
    table.add_row("耗时", f"{result.duration:.2f}s")

    console.print(table)

    # 如果有失败或跳过，显示详情
    if result.failed > 0 or result.skipped > 0:
        console.print("\n[bold yellow]详情:[/bold yellow]")
        console.print("  - 失败: 文件可能在提取或索引阶段失败")
        console.print("  - 跳过: 文件已在之前处理过")
        console.print("  - 使用 --force 强制重新处理所有文件")

    # 显示低置信度文档位置
    review_file = Path("data/review")
    if review_file.exists():
        uncertain_count = len(list(review_file.glob("*.json")))
        if uncertain_count > 0:
            console.print(f"\n[dim]低置信度文档: {uncertain_count} 个[/dim]")
            console.print(f"[dim]使用 'paper-to-rag review' 命令查看[/dim]")


@app.command()
def review():
    """
    查看待复核文档
    """
    review_path = Path("data/review")

    if not review_path.exists():
        console.print("[bold yellow]没有待复核文档[/bold yellow]")
        return

    files = list(review_path.glob("*.json"))
    if not files:
        console.print("[bold yellow]review 目录为空[/bold yellow]")
        return

    console.print(f"[bold cyan]找到 {len(files)} 个待复核文档[/bold cyan]")

    # 创建表格显示
    table = RichTable(title="待复核文档")
    table.add_column("文件名", style="cyan")
    table.add_column("主题", style="green")
    table.add_column("标题", style="blue")
    table.add_column("置信度", style="yellow")

    for file_path in sorted(files):
        import json
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        filename = file_path.name
        topics = ", ".join(data.get("topics", []))
        title = data.get("title", "Unknown")
        max_conf = max(data.get("confidence", {}).values()) if data.get("confidence") else 0

        table.add_row(
            filename,
            topics[:30] if len(topics) > 30 else topics,
            title[:20] if title else "Unknown",
            f"{max_conf:.2f}"
        )

    console.print(table)
    console.print(f"\n[dim]使用命令编辑文档后，删除 .json 文件可标记为已复核[/dim]")


@app.command()
def rebuild(
    topic: str = typer.Argument(..., help="要重建的主题"),
):
    """
    重建指定主题的索引
    """
    console.print(f"[bold cyan]重建主题索引: {topic}[/bold cyan]")

    # 获取向量库
    vector_store = get_vector_store(store_type=config.indexing.vector_store)

    # 检查主题是否存在
    if topic not in config.topics:
        console.print(f"[bold red]错误: 主题 '{topic}' 不存在[/bold red]")
        console.print(f"[dim]可用主题: {', '.join(config.topics.keys())}[/dim]")
        raise typer.Exit(1)

    # TODO: 实现重建流程
    console.print("[bold yellow]重建功能待完整集成[/bold yellow]")


@app.command()
def search(
    query: str = typer.Argument(..., help="搜索查询"),
    topic: Optional[str] = typer.Option(None, "--topic", "-t", help="指定主题"),
    limit: int = typer.Option(5, "--limit", "-n", help="返回结果数量"),
):
    """
    搜索向量库（调试用）
    """
    console.print(f"[bold cyan]搜索: {query}[/bold cyan]")

    # 获取向量库
    vector_store = get_vector_store(store_type=config.indexing.vector_store)

    # TODO: 实现搜索功能
    console.print("[bold yellow]搜索功能待完整集成[/bold yellow]")


if __name__ == "__main__":
    app()
