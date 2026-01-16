"""
AI Advisor Training Tool

A comprehensive tool for scraping and downloading web content
for AI knowledge bases like Perplexity Spaces and Claude Projects.
"""

__version__ = "1.1.0"
__author__ = "AI Advisor Training Tool"

from .scrapers import WebScraper, AsyncWebScraper, SitemapScraper, DocumentationScraper, ScrapedContent
from .scrapers import AnnasArchiveClient, AnnasArchiveAsync, SearchResult, SearchResponse, FileType, ContentType, Source
from .processors import ContentProcessor, TrafilaturaProcessor, ProcessedContent
from .processors import DocumentProcessor, DocumentContent
from .formatters import (
    MarkdownFormatter,
    PerplexityFormatter,
    ClaudeProjectFormatter,
    JSONFormatter,
)
from .config import AppConfig, ScraperConfig, ProcessorConfig, OutputConfig

__all__ = [
    # Scrapers
    "WebScraper",
    "AsyncWebScraper",
    "SitemapScraper",
    "DocumentationScraper",
    "ScrapedContent",
    # Anna's Archive
    "AnnasArchiveClient",
    "AnnasArchiveAsync",
    "SearchResult",
    "SearchResponse",
    "FileType",
    "ContentType",
    "Source",
    # Processors
    "ContentProcessor",
    "TrafilaturaProcessor",
    "ProcessedContent",
    "DocumentProcessor",
    "DocumentContent",
    # Formatters
    "MarkdownFormatter",
    "PerplexityFormatter",
    "ClaudeProjectFormatter",
    "JSONFormatter",
    # Config
    "AppConfig",
    "ScraperConfig",
    "ProcessorConfig",
    "OutputConfig",
]
