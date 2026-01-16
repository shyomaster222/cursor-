"""
AI Advisor Training Tool

A comprehensive tool for scraping and downloading web content
for AI knowledge bases like Perplexity Spaces and Claude Projects.
"""

__version__ = "1.0.0"
__author__ = "AI Advisor Training Tool"

from .scrapers import WebScraper, AsyncWebScraper, SitemapScraper, DocumentationScraper, ScrapedContent
from .processors import ContentProcessor, TrafilaturaProcessor, ProcessedContent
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
    # Processors
    "ContentProcessor",
    "TrafilaturaProcessor",
    "ProcessedContent",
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
