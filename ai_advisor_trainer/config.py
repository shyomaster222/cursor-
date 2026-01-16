"""
Configuration settings for AI Advisor Training Tool
"""
import os
from pathlib import Path
from dataclasses import dataclass, field
from typing import Optional

# Base directories
BASE_DIR = Path(__file__).parent.parent
OUTPUT_DIR = BASE_DIR / "output"
CACHE_DIR = BASE_DIR / ".cache"

# Create directories if they don't exist
OUTPUT_DIR.mkdir(exist_ok=True)
CACHE_DIR.mkdir(exist_ok=True)


@dataclass
class ScraperConfig:
    """Configuration for web scraping"""
    user_agent: str = "AI-Advisor-Trainer/1.0 (Knowledge Base Builder)"
    timeout: int = 30
    max_retries: int = 3
    retry_delay: float = 2.0
    respect_robots_txt: bool = True
    delay_between_requests: float = 1.0
    max_concurrent_requests: int = 5

    # Content extraction settings
    extract_images: bool = False
    extract_links: bool = True
    extract_metadata: bool = True
    min_content_length: int = 100

    # Headers
    headers: dict = field(default_factory=lambda: {
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.5",
        "Accept-Encoding": "gzip, deflate",
        "Connection": "keep-alive",
    })


@dataclass
class ProcessorConfig:
    """Configuration for content processing"""
    remove_scripts: bool = True
    remove_styles: bool = True
    remove_comments: bool = True
    remove_forms: bool = True
    remove_navigation: bool = True
    remove_ads: bool = True

    # Text processing
    normalize_whitespace: bool = True
    remove_empty_lines: bool = True
    max_line_length: int = 0  # 0 = no limit

    # Markdown conversion
    strip_html_tags: bool = True
    preserve_code_blocks: bool = True
    preserve_tables: bool = True
    preserve_lists: bool = True


@dataclass
class OutputConfig:
    """Configuration for output formatting"""
    output_dir: Path = OUTPUT_DIR

    # File naming
    use_title_as_filename: bool = True
    max_filename_length: int = 100
    sanitize_filenames: bool = True

    # Content organization
    organize_by_domain: bool = True
    create_index_file: bool = True
    include_source_urls: bool = True
    include_timestamps: bool = True

    # Format-specific settings
    markdown_line_width: int = 80
    json_indent: int = 2

    # Chunking for large content
    enable_chunking: bool = False
    chunk_size: int = 4000  # characters per chunk
    chunk_overlap: int = 200


@dataclass
class AppConfig:
    """Main application configuration"""
    scraper: ScraperConfig = field(default_factory=ScraperConfig)
    processor: ProcessorConfig = field(default_factory=ProcessorConfig)
    output: OutputConfig = field(default_factory=OutputConfig)

    # Logging
    log_level: str = "INFO"
    log_file: Optional[Path] = None

    # Cache settings
    enable_cache: bool = True
    cache_dir: Path = CACHE_DIR
    cache_expiry_hours: int = 24


# Default configuration instance
default_config = AppConfig()
