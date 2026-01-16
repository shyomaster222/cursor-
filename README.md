# AI Advisor Training Tool

A comprehensive tool for downloading and scraping web content to create knowledge bases for AI tools like **Perplexity Spaces** and **Claude Projects**.

## Features

- **Web Scraping**: Extract content from any URL with intelligent content detection
- **Site-wide Scraping**: Download entire websites using sitemaps or crawling
- **Documentation Scraper**: Optimized scraping for documentation sites
- **Anna's Archive Integration**: Search and download books, papers, and documents
- **Document Processing**: Extract text from PDFs, EPUBs, and other formats
- **Multiple Output Formats**:
  - Markdown (for Perplexity Spaces)
  - Plain text with metadata (for Claude Projects)
  - JSON/JSONL (for programmatic access)
- **Content Processing**: Clean HTML, extract main content, convert to markdown
- **Async Support**: Fast batch scraping with configurable rate limiting
- **Chunking**: Automatically split large documents for token-limited systems

## Installation

### From Source

```bash
# Clone the repository
git clone https://github.com/yourusername/ai-advisor-trainer.git
cd ai-advisor-trainer

# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install the package
pip install -e .
```

### Quick Install

```bash
pip install -r requirements.txt
pip install -e .
```

## Quick Start

### Scrape a Single URL

```bash
ai-trainer scrape https://example.com/article -f markdown
```

### Scrape Multiple URLs

```bash
ai-trainer scrape url1 url2 url3 -f claude -o ./knowledge_base
```

### Scrape an Entire Website

```bash
ai-trainer site https://docs.example.com --max-pages 100
```

### Scrape Documentation

```bash
ai-trainer docs https://docs.python.org --name "Python Documentation"
```

### Batch Scraping from File

```bash
# Create a file with URLs (one per line)
echo "https://example.com/page1
https://example.com/page2
https://example.com/page3" > urls.txt

# Scrape all URLs
ai-trainer batch urls.txt -f perplexity
```

## Commands

### `scrape` - Scrape Individual URLs

```bash
ai-trainer scrape [OPTIONS] URLS...

Options:
  -o, --output PATH     Output directory (default: ./output)
  -f, --format FORMAT   Output format: markdown, perplexity, claude, json, all
  --async / --no-async  Use async scraping (default: async)
  --delay FLOAT         Delay between requests in seconds (default: 1.0)
```

### `site` - Scrape Entire Websites

```bash
ai-trainer site [OPTIONS] URL

Options:
  -o, --output PATH     Output directory
  -f, --format FORMAT   Output format
  --max-pages INT       Maximum pages to scrape (default: 100)
  --crawl / --no-crawl  Crawl by following links (default: no)
  --pattern TEXT        URL pattern filter (regex)
  --name TEXT           Name for the knowledge base
```

### `docs` - Scrape Documentation Sites

```bash
ai-trainer docs [OPTIONS] URL

Options:
  -o, --output PATH           Output directory
  -f, --format FORMAT         Output format
  --max-pages INT             Maximum pages (default: 200)
  --include-api / --no-api    Include API docs (default: yes)
  --name TEXT                 Knowledge base name
```

### `batch` - Batch Scrape from File

```bash
ai-trainer batch [OPTIONS] INPUT_FILE

Options:
  -o, --output PATH     Output directory
  -f, --format FORMAT   Output format
  --delay FLOAT         Delay between requests
```

### `discover` - Discover URLs Without Scraping

```bash
ai-trainer discover URL

# Example
ai-trainer discover https://docs.example.com
```

## Anna's Archive Commands

Search and download books, papers, and documents from Anna's Archive.

### `archive search` - Search for Books/Documents

```bash
ai-trainer archive search [OPTIONS] QUERY

Options:
  -t, --type TYPE       File type: pdf, epub, mobi, any (default: any)
  -s, --source SOURCE   Source: libgen, zlib, any (default: any)
  -l, --language LANG   Language code (e.g., 'en', 'es')
  --max-results INT     Maximum results to show (default: 20)
  --json-output         Output as JSON

# Examples
ai-trainer archive search "machine learning"
ai-trainer archive search "python programming" -t pdf -l en
ai-trainer archive search "deep learning" --max-results 50
```

### `archive download` - Download a Document

```bash
ai-trainer archive download [OPTIONS] MD5_OR_URL

Options:
  -o, --output PATH       Output directory (default: ./downloads)
  --filename TEXT         Custom filename
  --process / --no-process  Process for knowledge base (default: no)
  -f, --format FORMAT     Output format: markdown, claude, json

# Examples
ai-trainer archive download abc123def456
ai-trainer archive download abc123 --process -f claude
```

### `archive info` - Get Document Details

```bash
ai-trainer archive info MD5_OR_URL

# Example
ai-trainer archive info abc123def456
```

### `archive build-kb` - Build Knowledge Base from Books

```bash
ai-trainer archive build-kb [OPTIONS] QUERY

Options:
  -o, --output PATH     Output directory (default: ./knowledge_base)
  --max-books INT       Maximum books to download (default: 5)
  -t, --type TYPE       Preferred file type: pdf, epub, any
  -f, --format FORMAT   Output format: markdown, claude, json, all
  --name TEXT           Name for the knowledge base

# Examples
ai-trainer archive build-kb "machine learning" --max-books 10
ai-trainer archive build-kb "python" -t pdf -f claude --name "Python Books"
```

## Output Formats

### Markdown (for Perplexity Spaces)

Clean markdown with YAML frontmatter:

```markdown
---
title: "Article Title"
source: "https://example.com/article"
word_count: 1500
---

# Article Title

> Source: [https://example.com/article](https://example.com/article)

## Content

The article content in clean markdown format...
```

### Claude Projects Format

Plain text with clear metadata headers:

```
============================================================
TITLE: Article Title
SOURCE: https://example.com/article
DOMAIN: example.com
WORD COUNT: 1500
============================================================

SUMMARY:
Brief summary of the content...

CONTENT:

The full article content...
```

### JSON/JSONL

Structured data for programmatic access:

```json
{
  "url": "https://example.com/article",
  "title": "Article Title",
  "text": "Plain text content...",
  "markdown": "# Markdown content...",
  "metadata": {
    "domain": "example.com",
    "word_count": 1500
  }
}
```

## Python API

Use the tool programmatically:

```python
from ai_advisor_trainer import (
    WebScraper,
    AsyncWebScraper,
    SitemapScraper,
    ContentProcessor,
    TrafilaturaProcessor,
    MarkdownFormatter,
    ClaudeProjectFormatter,
    PerplexityFormatter
)

# Simple scraping
scraper = WebScraper()
result = scraper.scrape("https://example.com/article")
print(result.title)
print(result.content)

# Async batch scraping
async_scraper = AsyncWebScraper()
results = async_scraper.scrape_batch([
    "https://example.com/page1",
    "https://example.com/page2",
    "https://example.com/page3",
])

# Process content
processor = TrafilaturaProcessor()
processed = processor.process(result)
print(processed.markdown)
print(processed.word_count)

# Save in different formats
markdown_formatter = MarkdownFormatter()
markdown_formatter.save_single(processed)

claude_formatter = ClaudeProjectFormatter()
claude_formatter.save_single(processed)

# Scrape entire site
site_scraper = SitemapScraper()
pages = site_scraper.scrape_site(
    "https://docs.example.com",
    max_pages=50,
    use_sitemap=True
)

# Create Perplexity Space
perplexity = PerplexityFormatter()
perplexity.save_as_space(processed_pages, "My Knowledge Base")
```

### Anna's Archive API

```python
from ai_advisor_trainer import (
    AnnasArchiveClient,
    FileType,
    Source,
    DocumentProcessor
)

# Initialize client
client = AnnasArchiveClient()

# Search for books
results = client.search(
    "machine learning",
    file_type=FileType.PDF,
    language="en"
)

for book in results.results:
    print(f"{book.title} by {book.author} ({book.file_size})")

# Get document details
details = client.get_details("abc123md5hash")
print(details.description)
print(details.download_urls)

# Download a book
from pathlib import Path
downloaded = client.download(
    "abc123md5hash",
    output_dir=Path("./downloads")
)

# Process downloaded document
processor = DocumentProcessor()
doc = processor.process(downloaded)
print(f"Extracted {doc.word_count} words")
print(doc.markdown)

# Chunk for knowledge base
chunks = processor.chunk_document(doc, chunk_size=4000)
for i, chunk in enumerate(chunks):
    print(f"Chunk {i+1}: {len(chunk)} chars")
```

## Configuration

### Scraper Configuration

```python
from ai_advisor_trainer import ScraperConfig

config = ScraperConfig(
    user_agent="MyBot/1.0",
    timeout=30,
    max_retries=3,
    delay_between_requests=1.0,
    max_concurrent_requests=5,
    extract_links=True,
    extract_metadata=True,
)
```

### Output Configuration

```python
from ai_advisor_trainer import OutputConfig
from pathlib import Path

config = OutputConfig(
    output_dir=Path("./my_knowledge_base"),
    organize_by_domain=True,
    create_index_file=True,
    include_source_urls=True,
    enable_chunking=True,
    chunk_size=4000,
)
```

## Use Cases

### Building a Perplexity Space

```bash
# Scrape documentation and create a combined knowledge base
ai-trainer docs https://react.dev \
  --name "React Documentation" \
  --format perplexity \
  --max-pages 200 \
  -o ./react-space
```

### Building a Claude Project Knowledge Base

```bash
# Scrape multiple sources for a Claude project
ai-trainer batch sources.txt \
  --format claude \
  --delay 2.0 \
  -o ./claude-project
```

### Research Collection

```bash
# Collect articles on a topic
ai-trainer scrape \
  https://example.com/article1 \
  https://example.com/article2 \
  https://example.com/article3 \
  --format all \
  -o ./research
```

## Best Practices

1. **Respect Rate Limits**: Use `--delay` to avoid overwhelming servers
2. **Start Small**: Use `--max-pages` to limit initial scraping
3. **Filter URLs**: Use `--pattern` to focus on relevant content
4. **Check Robots.txt**: The tool respects robots.txt by default
5. **Review Output**: Check scraped content quality before using in AI systems

## File Structure

```
ai_advisor_trainer/
├── __init__.py              # Package initialization
├── cli.py                   # Command-line interface
├── config.py                # Configuration dataclasses
├── scrapers/
│   ├── __init__.py
│   ├── web_scraper.py       # Core web scraping
│   ├── sitemap_scraper.py   # Site-wide scraping
│   └── annas_archive.py     # Anna's Archive API client
├── processors/
│   ├── __init__.py
│   ├── content_processor.py # HTML content cleaning
│   └── document_processor.py # PDF/EPUB processing
├── formatters/
│   ├── __init__.py
│   ├── base_formatter.py    # Base formatter class
│   ├── markdown_formatter.py # Markdown/Perplexity
│   └── claude_formatter.py  # Claude Projects/JSON
└── utils/
    ├── __init__.py
    └── helpers.py           # Utility functions
```

## Dependencies

- `requests` - HTTP requests
- `beautifulsoup4` - HTML parsing
- `lxml` - Fast XML/HTML parser
- `html2text` - HTML to Markdown conversion
- `trafilatura` - Advanced content extraction
- `aiohttp` - Async HTTP
- `click` - CLI framework
- `rich` - Terminal formatting
- `tqdm` - Progress bars

## License

MIT License

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.
