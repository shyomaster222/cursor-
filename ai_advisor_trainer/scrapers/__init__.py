"""
Scrapers module for AI Advisor Training Tool
"""
from .web_scraper import WebScraper, AsyncWebScraper, ScrapedContent
from .sitemap_scraper import SitemapScraper, DocumentationScraper
from .annas_archive import (
    AnnasArchiveClient,
    AnnasArchiveAsync,
    SearchResult,
    SearchResponse,
    FileType,
    ContentType,
    Source,
)

__all__ = [
    "WebScraper",
    "AsyncWebScraper",
    "ScrapedContent",
    "SitemapScraper",
    "DocumentationScraper",
    # Anna's Archive
    "AnnasArchiveClient",
    "AnnasArchiveAsync",
    "SearchResult",
    "SearchResponse",
    "FileType",
    "ContentType",
    "Source",
]
