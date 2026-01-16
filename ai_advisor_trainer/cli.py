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
from .processors import ContentProcessor, TrafilaturaProcessor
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


def main():
    """Main entry point"""
    cli()


if __name__ == "__main__":
    main()
