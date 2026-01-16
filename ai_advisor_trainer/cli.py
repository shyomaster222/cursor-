"""
Command Line Interface for AI Advisor Training Tool
"""
import sys
from pathlib import Path
from typing import List, Optional

import click
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TaskProgressColumn
from rich.table import Table
from rich.panel import Panel
from rich import print as rprint

from .scrapers import WebScraper, AsyncWebScraper, SitemapScraper, DocumentationScraper
from .scrapers import AnnasArchiveClient, FileType, Source
from .processors import ContentProcessor, TrafilaturaProcessor, DocumentProcessor
from .formatters import (
    MarkdownFormatter,
    PerplexityFormatter,
    ClaudeProjectFormatter,
    JSONFormatter,
)
from .config import AppConfig, ScraperConfig, ProcessorConfig, OutputConfig

console = Console()


def validate_urls(ctx, param, value):
    """Validate URL inputs"""
    import validators

    urls = list(value)
    valid_urls = []

    for url in urls:
        if validators.url(url):
            valid_urls.append(url)
        else:
            console.print(f"[yellow]Warning: Invalid URL skipped: {url}[/yellow]")

    if not valid_urls:
        raise click.BadParameter("No valid URLs provided")

    return valid_urls


@click.group()
@click.version_option(version="1.0.0", prog_name="AI Advisor Trainer")
def cli():
    """
    AI Advisor Training Tool

    Download and scrape web content for AI knowledge bases like
    Perplexity Spaces and Claude Projects.
    """
    pass


@cli.command()
@click.argument("urls", nargs=-1, required=True, callback=validate_urls)
@click.option(
    "--output", "-o",
    type=click.Path(),
    default="./output",
    help="Output directory for saved files"
)
@click.option(
    "--format", "-f",
    type=click.Choice(["markdown", "perplexity", "claude", "json", "all"]),
    default="markdown",
    help="Output format"
)
@click.option(
    "--async", "use_async",
    is_flag=True,
    default=True,
    help="Use async scraping for faster downloads"
)
@click.option(
    "--delay",
    type=float,
    default=1.0,
    help="Delay between requests in seconds"
)
def scrape(urls: tuple, output: str, format: str, use_async: bool, delay: float):
    """
    Scrape content from one or more URLs

    Examples:

        ai-trainer scrape https://example.com/article

        ai-trainer scrape url1 url2 url3 -f claude -o ./knowledge_base
    """
    output_path = Path(output)
    output_path.mkdir(parents=True, exist_ok=True)

    # Configure scraper
    scraper_config = ScraperConfig(delay_between_requests=delay)

    console.print(Panel.fit(
        f"[bold blue]AI Advisor Training Tool[/bold blue]\n"
        f"Scraping {len(urls)} URL(s)",
        title="Starting"
    ))

    # Scrape URLs
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        TaskProgressColumn(),
        console=console,
    ) as progress:
        task = progress.add_task("[cyan]Scraping...", total=len(urls))

        if use_async and len(urls) > 1:
            scraper = AsyncWebScraper(scraper_config)
            scraped = scraper.scrape_batch(list(urls))
            progress.update(task, completed=len(urls))
        else:
            scraper = WebScraper(scraper_config)
            scraped = []
            for url in urls:
                result = scraper.scrape(url)
                scraped.append(result)
                progress.update(task, advance=1)

    # Process content
    console.print("[cyan]Processing content...[/cyan]")
    processor = TrafilaturaProcessor()
    processed = processor.process_batch(scraped, show_progress=False)

    # Display results table
    table = Table(title="Scraped Content")
    table.add_column("Title", style="cyan", max_width=40)
    table.add_column("URL", style="dim", max_width=30)
    table.add_column("Words", justify="right", style="green")
    table.add_column("Status", style="bold")

    success_count = 0
    for p in processed:
        status = "[green]Success" if p.original.success else f"[red]Failed: {p.original.error}"
        if p.original.success:
            success_count += 1
        table.add_row(
            p.original.title[:40],
            p.original.url[:30],
            str(p.word_count),
            status
        )

    console.print(table)

    # Save output
    output_config = OutputConfig(output_dir=output_path)
    saved_files = save_content(processed, format, output_config)

    console.print(f"\n[green]Successfully scraped {success_count}/{len(urls)} URLs[/green]")
    console.print(f"[green]Saved {len(saved_files)} files to {output_path}[/green]")


@cli.command()
@click.argument("url")
@click.option(
    "--output", "-o",
    type=click.Path(),
    default="./output",
    help="Output directory"
)
@click.option(
    "--format", "-f",
    type=click.Choice(["markdown", "perplexity", "claude", "json", "all"]),
    default="claude",
    help="Output format"
)
@click.option(
    "--max-pages",
    type=int,
    default=100,
    help="Maximum number of pages to scrape"
)
@click.option(
    "--crawl/--no-crawl",
    default=False,
    help="Crawl the site by following links"
)
@click.option(
    "--pattern",
    type=str,
    default=None,
    help="URL pattern filter (regex)"
)
@click.option(
    "--name",
    type=str,
    default=None,
    help="Name for the knowledge base"
)
def site(url: str, output: str, format: str, max_pages: int, crawl: bool, pattern: str, name: str):
    """
    Scrape an entire website using sitemap

    Examples:

        ai-trainer site https://docs.example.com

        ai-trainer site https://example.com --crawl --max-pages 50

        ai-trainer site https://docs.example.com --pattern '/api/' --format claude
    """
    output_path = Path(output)

    console.print(Panel.fit(
        f"[bold blue]Site Scraper[/bold blue]\n"
        f"Target: {url}\n"
        f"Max pages: {max_pages}",
        title="Starting"
    ))

    scraper = SitemapScraper()

    with console.status("[bold green]Discovering URLs from sitemap..."):
        scraped = scraper.scrape_site(
            base_url=url,
            max_pages=max_pages,
            use_sitemap=True,
            use_crawling=crawl,
            url_pattern=pattern,
            use_async=True
        )

    console.print(f"[cyan]Scraped {len(scraped)} pages[/cyan]")

    # Process
    console.print("[cyan]Processing content...[/cyan]")
    processor = TrafilaturaProcessor()
    processed = processor.process_batch(scraped, show_progress=False)

    success_count = sum(1 for p in processed if p.original.success)
    total_words = sum(p.word_count for p in processed if p.original.success)

    console.print(f"[green]Successfully processed {success_count} pages[/green]")
    console.print(f"[green]Total words: {total_words:,}[/green]")

    # Save
    output_config = OutputConfig(output_dir=output_path)

    if name and format in ["perplexity", "all"]:
        formatter = PerplexityFormatter(output_config)
        space_path = formatter.save_as_space(processed, name)
        console.print(f"[green]Saved Perplexity Space: {space_path}[/green]")

    saved_files = save_content(processed, format, output_config)
    console.print(f"[green]Saved {len(saved_files)} files to {output_path}[/green]")


@cli.command()
@click.argument("url")
@click.option(
    "--output", "-o",
    type=click.Path(),
    default="./output",
    help="Output directory"
)
@click.option(
    "--format", "-f",
    type=click.Choice(["markdown", "perplexity", "claude", "json", "all"]),
    default="claude",
    help="Output format"
)
@click.option(
    "--max-pages",
    type=int,
    default=200,
    help="Maximum pages to scrape"
)
@click.option(
    "--include-api/--no-api",
    default=True,
    help="Include API reference documentation"
)
@click.option(
    "--name",
    type=str,
    default=None,
    help="Name for the documentation knowledge base"
)
def docs(url: str, output: str, format: str, max_pages: int, include_api: bool, name: str):
    """
    Scrape documentation sites (optimized for docs)

    Examples:

        ai-trainer docs https://docs.python.org

        ai-trainer docs https://react.dev --name "React Documentation"

        ai-trainer docs https://api.example.com --no-api --format perplexity
    """
    output_path = Path(output)

    if not name:
        from urllib.parse import urlparse
        name = f"{urlparse(url).netloc} Documentation"

    console.print(Panel.fit(
        f"[bold blue]Documentation Scraper[/bold blue]\n"
        f"Target: {url}\n"
        f"Knowledge Base: {name}",
        title="Starting"
    ))

    scraper = DocumentationScraper()

    with console.status("[bold green]Scraping documentation..."):
        scraped = scraper.scrape_documentation(
            base_url=url,
            max_pages=max_pages,
            include_api_docs=include_api
        )

    console.print(f"[cyan]Scraped {len(scraped)} pages[/cyan]")

    # Process
    processor = TrafilaturaProcessor()
    processed = processor.process_batch(scraped, show_progress=False)

    success_count = sum(1 for p in processed if p.original.success)
    console.print(f"[green]Successfully processed {success_count} documentation pages[/green]")

    # Save
    output_config = OutputConfig(output_dir=output_path)
    saved_files = save_content(processed, format, output_config)

    # Create manifest for Claude Projects
    if format in ["claude", "all"]:
        formatter = ClaudeProjectFormatter(output_config)
        manifest = formatter.create_project_manifest(processed, name, output_path / "claude")
        console.print(f"[green]Created manifest: {manifest}[/green]")

    console.print(f"[green]Saved {len(saved_files)} files to {output_path}[/green]")


@cli.command()
@click.argument("input_file", type=click.Path(exists=True))
@click.option(
    "--output", "-o",
    type=click.Path(),
    default="./output",
    help="Output directory"
)
@click.option(
    "--format", "-f",
    type=click.Choice(["markdown", "perplexity", "claude", "json", "all"]),
    default="claude",
    help="Output format"
)
@click.option(
    "--delay",
    type=float,
    default=1.0,
    help="Delay between requests"
)
def batch(input_file: str, output: str, format: str, delay: float):
    """
    Scrape URLs from a file (one URL per line)

    Examples:

        ai-trainer batch urls.txt -f perplexity

        ai-trainer batch links.txt --delay 2.0 -o ./knowledge_base
    """
    # Read URLs from file
    with open(input_file, "r") as f:
        urls = [line.strip() for line in f if line.strip() and not line.startswith("#")]

    if not urls:
        console.print("[red]No URLs found in file[/red]")
        return

    console.print(f"[cyan]Found {len(urls)} URLs in {input_file}[/cyan]")

    # Validate URLs
    import validators
    valid_urls = [u for u in urls if validators.url(u)]
    console.print(f"[cyan]Valid URLs: {len(valid_urls)}[/cyan]")

    if not valid_urls:
        console.print("[red]No valid URLs to process[/red]")
        return

    output_path = Path(output)
    scraper_config = ScraperConfig(delay_between_requests=delay)

    # Scrape
    scraper = AsyncWebScraper(scraper_config)

    with console.status(f"[bold green]Scraping {len(valid_urls)} URLs..."):
        scraped = scraper.scrape_batch(valid_urls)

    # Process
    processor = TrafilaturaProcessor()
    processed = processor.process_batch(scraped, show_progress=False)

    success_count = sum(1 for p in processed if p.original.success)
    console.print(f"[green]Successfully scraped {success_count}/{len(valid_urls)} URLs[/green]")

    # Save
    output_config = OutputConfig(output_dir=output_path)
    saved_files = save_content(processed, format, output_config)
    console.print(f"[green]Saved {len(saved_files)} files to {output_path}[/green]")


@cli.command()
@click.argument("url")
@click.option("--depth", type=int, default=2, help="Maximum depth to discover")
def discover(url: str, depth: int):
    """
    Discover URLs from a website without scraping

    Useful for planning what to scrape.

    Examples:

        ai-trainer discover https://docs.example.com
    """
    scraper = SitemapScraper()

    console.print(f"[cyan]Discovering URLs from {url}...[/cyan]")

    with console.status("[bold green]Checking sitemap..."):
        urls = scraper.discover_urls_from_sitemap(url)

    if urls:
        console.print(f"\n[green]Found {len(urls)} URLs in sitemap[/green]\n")

        # Show first 20
        for i, discovered_url in enumerate(urls[:20], 1):
            console.print(f"  {i}. {discovered_url}")

        if len(urls) > 20:
            console.print(f"\n  ... and {len(urls) - 20} more")

        # Save to file
        output_file = "discovered_urls.txt"
        with open(output_file, "w") as f:
            f.write("\n".join(urls))
        console.print(f"\n[green]Full list saved to {output_file}[/green]")
    else:
        console.print("[yellow]No URLs found in sitemap. Try using --crawl option with 'site' command.[/yellow]")


def save_content(processed: list, format: str, output_config: OutputConfig) -> List[Path]:
    """Helper to save content in specified format(s)"""
    saved_files = []

    formatters = {
        "markdown": MarkdownFormatter,
        "perplexity": PerplexityFormatter,
        "claude": ClaudeProjectFormatter,
        "json": JSONFormatter,
    }

    if format == "all":
        formats_to_use = ["markdown", "claude", "json"]
    else:
        formats_to_use = [format]

    for fmt in formats_to_use:
        formatter_class = formatters[fmt]
        formatter = formatter_class(output_config)
        paths = formatter.save_batch(processed)
        saved_files.extend(paths)

    return saved_files


# ============================================================================
# Anna's Archive Commands
# ============================================================================

@cli.group()
def archive():
    """
    Anna's Archive commands for books and documents

    Search and download books, papers, and documents from Anna's Archive
    for building knowledge bases.
    """
    pass


@archive.command("search")
@click.argument("query")
@click.option(
    "--type", "-t",
    type=click.Choice(["pdf", "epub", "mobi", "any"]),
    default="any",
    help="Filter by file type"
)
@click.option(
    "--source", "-s",
    type=click.Choice(["libgen", "zlib", "any"]),
    default="any",
    help="Filter by source library"
)
@click.option(
    "--language", "-l",
    type=str,
    default="",
    help="Filter by language (e.g., 'en', 'es')"
)
@click.option(
    "--max-results",
    type=int,
    default=20,
    help="Maximum results to show"
)
@click.option(
    "--json-output",
    is_flag=True,
    help="Output results as JSON"
)
def archive_search(query: str, type: str, source: str, language: str, max_results: int, json_output: bool):
    """
    Search Anna's Archive for books and documents

    Examples:

        ai-trainer archive search "machine learning"

        ai-trainer archive search "python programming" -t pdf -l en

        ai-trainer archive search "deep learning" --max-results 50
    """
    console.print(Panel.fit(
        f"[bold blue]Anna's Archive Search[/bold blue]\n"
        f"Query: {query}",
        title="Searching"
    ))

    # Map options to enums
    file_type_map = {
        "pdf": FileType.PDF,
        "epub": FileType.EPUB,
        "mobi": FileType.MOBI,
        "any": FileType.ANY,
    }
    source_map = {
        "libgen": Source.LIBGEN,
        "zlib": Source.ZLIB,
        "any": Source.ANY,
    }

    client = AnnasArchiveClient()

    with console.status("[bold green]Searching Anna's Archive..."):
        response = client.search(
            query=query,
            file_type=file_type_map.get(type, FileType.ANY),
            source=source_map.get(source, Source.ANY),
            language=language,
        )

    if json_output:
        import json
        console.print(json.dumps(response.to_dict(), indent=2))
        return

    if not response.results:
        console.print("[yellow]No results found[/yellow]")
        return

    console.print(f"\n[green]Found {response.total_results} results[/green] (showing {min(len(response.results), max_results)})\n")

    # Display results table
    table = Table(title="Search Results")
    table.add_column("#", style="dim", width=4)
    table.add_column("Title", style="cyan", max_width=45)
    table.add_column("Author", style="green", max_width=25)
    table.add_column("Type", style="yellow", width=6)
    table.add_column("Size", style="magenta", width=10)
    table.add_column("Year", style="dim", width=6)

    for i, result in enumerate(response.results[:max_results], 1):
        table.add_row(
            str(i),
            result.title[:45] if result.title else "Unknown",
            result.author[:25] if result.author else "Unknown",
            result.file_type or "?",
            result.file_size or "?",
            result.year or "?"
        )

    console.print(table)

    # Save results for reference
    output_file = "search_results.json"
    import json
    with open(output_file, "w") as f:
        json.dump(response.to_dict(), f, indent=2)
    console.print(f"\n[dim]Results saved to {output_file}[/dim]")


@archive.command("download")
@click.argument("md5_or_url")
@click.option(
    "--output", "-o",
    type=click.Path(),
    default="./downloads",
    help="Output directory"
)
@click.option(
    "--filename",
    type=str,
    default=None,
    help="Custom filename for download"
)
@click.option(
    "--process/--no-process",
    default=False,
    help="Process downloaded file for knowledge base"
)
@click.option(
    "--format", "-f",
    type=click.Choice(["markdown", "claude", "json"]),
    default="claude",
    help="Output format for processed content"
)
def archive_download(md5_or_url: str, output: str, filename: str, process: bool, format: str):
    """
    Download a book/document from Anna's Archive

    Examples:

        ai-trainer archive download abc123def456

        ai-trainer archive download https://annas-archive.org/md5/abc123 -o ./books

        ai-trainer archive download abc123 --process -f claude
    """
    output_path = Path(output)
    output_path.mkdir(parents=True, exist_ok=True)

    console.print(Panel.fit(
        f"[bold blue]Anna's Archive Download[/bold blue]\n"
        f"Target: {md5_or_url[:50]}...",
        title="Downloading"
    ))

    client = AnnasArchiveClient()

    # Get details first
    with console.status("[bold green]Getting download links..."):
        details = client.get_details(md5_or_url)

    if not details:
        console.print("[red]Could not find document[/red]")
        return

    console.print(f"[cyan]Title:[/cyan] {details.title}")
    console.print(f"[cyan]Author:[/cyan] {details.author}")
    console.print(f"[cyan]Type:[/cyan] {details.file_type}")
    console.print(f"[cyan]Download links found:[/cyan] {len(details.download_urls)}")

    if not details.download_urls:
        console.print("[red]No download links available[/red]")
        return

    # Download
    downloaded_path = None
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        TaskProgressColumn(),
        console=console,
    ) as progress:
        task = progress.add_task("[cyan]Downloading...", total=100)

        def progress_callback(downloaded, total):
            if total > 0:
                progress.update(task, completed=int(downloaded / total * 100))

        downloaded_path = client.download(
            md5_or_url,
            output_path,
            filename=filename,
            progress_callback=progress_callback
        )

    if downloaded_path:
        console.print(f"\n[green]Downloaded:[/green] {downloaded_path}")

        # Process if requested
        if process:
            console.print("\n[cyan]Processing document for knowledge base...[/cyan]")

            doc_processor = DocumentProcessor()
            processed = doc_processor.process(downloaded_path)

            if processed.success:
                console.print(f"[green]Processed:[/green] {processed.word_count} words extracted")

                # Save in requested format
                processed_output = output_path / "processed"
                processed_output.mkdir(exist_ok=True)

                if format == "markdown":
                    out_file = processed_output / f"{processed.title}.md"
                    out_file.write_text(processed.markdown)
                elif format == "claude":
                    out_file = processed_output / f"{processed.title}.txt"
                    content = f"""============================================================
TITLE: {processed.title}
AUTHOR: {processed.author}
SOURCE: Anna's Archive
FILE: {processed.file_path.name}
WORD COUNT: {processed.word_count}
============================================================

{processed.content}
"""
                    out_file.write_text(content)
                else:  # json
                    import json
                    out_file = processed_output / f"{processed.title}.json"
                    out_file.write_text(json.dumps(processed.to_dict(), indent=2))

                console.print(f"[green]Saved processed content:[/green] {out_file}")
            else:
                console.print(f"[yellow]Processing failed:[/yellow] {processed.error}")
    else:
        console.print("[red]Download failed[/red]")


@archive.command("info")
@click.argument("md5_or_url")
def archive_info(md5_or_url: str):
    """
    Get detailed information about a document

    Examples:

        ai-trainer archive info abc123def456

        ai-trainer archive info https://annas-archive.org/md5/abc123
    """
    client = AnnasArchiveClient()

    with console.status("[bold green]Fetching details..."):
        details = client.get_details(md5_or_url)

    if not details:
        console.print("[red]Could not find document[/red]")
        return

    # Display details
    console.print(Panel.fit(
        f"[bold cyan]{details.title}[/bold cyan]",
        title="Document Details"
    ))

    info_table = Table(show_header=False, box=None)
    info_table.add_column("Field", style="bold")
    info_table.add_column("Value")

    info_table.add_row("Title", details.title)
    info_table.add_row("Author", details.author or "Unknown")
    info_table.add_row("Publisher", details.publisher or "Unknown")
    info_table.add_row("Year", details.year or "Unknown")
    info_table.add_row("Language", details.language or "Unknown")
    info_table.add_row("Format", details.file_type or "Unknown")
    info_table.add_row("Size", details.file_size or "Unknown")
    info_table.add_row("Pages", str(details.pages) if details.pages else "Unknown")
    info_table.add_row("ISBN", details.isbn or "Unknown")
    info_table.add_row("MD5", details.md5 or "Unknown")

    console.print(info_table)

    if details.description:
        console.print("\n[bold]Description:[/bold]")
        console.print(details.description[:500] + "..." if len(details.description) > 500 else details.description)

    if details.download_urls:
        console.print(f"\n[bold]Download Links:[/bold] {len(details.download_urls)} available")
        for i, url in enumerate(details.download_urls[:5], 1):
            console.print(f"  {i}. {url[:80]}...")


@archive.command("build-kb")
@click.argument("query")
@click.option(
    "--output", "-o",
    type=click.Path(),
    default="./knowledge_base",
    help="Output directory"
)
@click.option(
    "--max-books",
    type=int,
    default=5,
    help="Maximum books to download"
)
@click.option(
    "--type", "-t",
    type=click.Choice(["pdf", "epub", "any"]),
    default="pdf",
    help="Preferred file type"
)
@click.option(
    "--format", "-f",
    type=click.Choice(["markdown", "claude", "json", "all"]),
    default="claude",
    help="Output format for knowledge base"
)
@click.option(
    "--name",
    type=str,
    default=None,
    help="Name for the knowledge base"
)
def archive_build_kb(query: str, output: str, max_books: int, type: str, format: str, name: str):
    """
    Build a knowledge base from Anna's Archive search results

    Searches, downloads, and processes multiple books into a knowledge base.

    Examples:

        ai-trainer archive build-kb "machine learning" --max-books 10

        ai-trainer archive build-kb "python" -t pdf -f claude --name "Python Books"
    """
    output_path = Path(output)
    output_path.mkdir(parents=True, exist_ok=True)

    kb_name = name or f"{query} Knowledge Base"

    console.print(Panel.fit(
        f"[bold blue]Building Knowledge Base[/bold blue]\n"
        f"Query: {query}\n"
        f"Max books: {max_books}\n"
        f"Name: {kb_name}",
        title="Anna's Archive KB Builder"
    ))

    # Map file type
    file_type_map = {
        "pdf": FileType.PDF,
        "epub": FileType.EPUB,
        "any": FileType.ANY,
    }

    client = AnnasArchiveClient()
    doc_processor = DocumentProcessor()

    # Search
    console.print("\n[cyan]Step 1: Searching...[/cyan]")
    with console.status("[bold green]Searching Anna's Archive..."):
        response = client.search(
            query=query,
            file_type=file_type_map.get(type, FileType.ANY),
        )

    if not response.results:
        console.print("[red]No results found[/red]")
        return

    console.print(f"[green]Found {len(response.results)} results[/green]")

    # Download and process
    console.print(f"\n[cyan]Step 2: Downloading top {max_books} books...[/cyan]")

    downloads_dir = output_path / "downloads"
    downloads_dir.mkdir(exist_ok=True)

    processed_docs = []
    for i, result in enumerate(response.results[:max_books], 1):
        console.print(f"\n[bold]({i}/{max_books})[/bold] {result.title[:50]}...")

        # Download
        downloaded_path = client.download(
            result.md5 or result.detail_url,
            downloads_dir
        )

        if downloaded_path:
            console.print(f"  [green]Downloaded[/green]")

            # Process
            processed = doc_processor.process(downloaded_path)
            if processed.success:
                console.print(f"  [green]Processed[/green]: {processed.word_count} words")
                processed_docs.append(processed)
            else:
                console.print(f"  [yellow]Processing failed[/yellow]: {processed.error}")
        else:
            console.print(f"  [red]Download failed[/red]")

    if not processed_docs:
        console.print("\n[red]No documents were successfully processed[/red]")
        return

    # Save knowledge base
    console.print(f"\n[cyan]Step 3: Creating knowledge base...[/cyan]")

    kb_dir = output_path / "knowledge_base"
    kb_dir.mkdir(exist_ok=True)

    formats_to_save = ["markdown", "claude", "json"] if format == "all" else [format]

    for fmt in formats_to_save:
        fmt_dir = kb_dir / fmt
        fmt_dir.mkdir(exist_ok=True)

        for doc in processed_docs:
            if fmt == "markdown":
                out_file = fmt_dir / f"{doc.title[:50]}.md"
                out_file.write_text(doc.markdown)
            elif fmt == "claude":
                out_file = fmt_dir / f"{doc.title[:50]}.txt"
                content = f"""============================================================
TITLE: {doc.title}
AUTHOR: {doc.author}
SOURCE: Anna's Archive
WORDS: {doc.word_count}
============================================================

{doc.content}
"""
                out_file.write_text(content)
            else:  # json
                import json
                out_file = fmt_dir / f"{doc.title[:50]}.json"
                out_file.write_text(json.dumps(doc.to_dict(), indent=2, default=str))

    # Create manifest
    manifest_path = kb_dir / "MANIFEST.md"
    manifest_lines = [
        f"# {kb_name}",
        "",
        f"Generated from Anna's Archive search: \"{query}\"",
        f"",
        f"## Statistics",
        f"- Total documents: {len(processed_docs)}",
        f"- Total words: {sum(d.word_count for d in processed_docs):,}",
        "",
        "## Documents",
        "",
    ]
    for doc in processed_docs:
        manifest_lines.append(f"### {doc.title}")
        manifest_lines.append(f"- Author: {doc.author or 'Unknown'}")
        manifest_lines.append(f"- Words: {doc.word_count:,}")
        manifest_lines.append(f"- File: {doc.file_path.name}")
        manifest_lines.append("")

    manifest_path.write_text("\n".join(manifest_lines))

    console.print(f"\n[green]Knowledge base created successfully![/green]")
    console.print(f"[green]Location:[/green] {kb_dir}")
    console.print(f"[green]Documents:[/green] {len(processed_docs)}")
    console.print(f"[green]Total words:[/green] {sum(d.word_count for d in processed_docs):,}")


def main():
    """Main entry point"""
    cli()


if __name__ == "__main__":
    main()
