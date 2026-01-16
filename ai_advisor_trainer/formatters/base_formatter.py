"""
Base formatter class for output generation
"""
import os
import re
import json
from abc import ABC, abstractmethod
from datetime import datetime
from pathlib import Path
from typing import List, Optional, Dict, Any

from ..processors.content_processor import ProcessedContent
from ..config import OutputConfig, default_config


class BaseFormatter(ABC):
    """Abstract base class for output formatters"""

    def __init__(self, config: Optional[OutputConfig] = None):
        self.config = config or default_config.output

    def sanitize_filename(self, filename: str) -> str:
        """Create a safe filename from a string"""
        # Remove or replace invalid characters
        filename = re.sub(r'[<>:"/\\|?*]', "", filename)
        filename = re.sub(r"\s+", "_", filename)
        filename = filename.strip("._")

        # Truncate if too long
        if self.config.max_filename_length:
            filename = filename[:self.config.max_filename_length]

        return filename or "untitled"

    def get_output_path(
        self,
        content: ProcessedContent,
        extension: str,
        subfolder: Optional[str] = None
    ) -> Path:
        """Generate output file path"""
        output_dir = self.config.output_dir

        # Create subfolder by domain if configured
        if self.config.organize_by_domain:
            domain = content.original.domain
            domain = self.sanitize_filename(domain)
            output_dir = output_dir / domain

        if subfolder:
            output_dir = output_dir / subfolder

        output_dir.mkdir(parents=True, exist_ok=True)

        # Generate filename
        if self.config.use_title_as_filename:
            filename = self.sanitize_filename(content.original.title)
        else:
            # Use URL hash
            filename = content.original.content_hash[:12]

        return output_dir / f"{filename}.{extension}"

    @abstractmethod
    def format_single(self, content: ProcessedContent) -> str:
        """Format a single piece of content"""
        pass

    @abstractmethod
    def save_single(self, content: ProcessedContent, output_path: Optional[Path] = None) -> Path:
        """Save a single piece of content to file"""
        pass

    @abstractmethod
    def save_batch(self, contents: List[ProcessedContent], output_dir: Optional[Path] = None) -> List[Path]:
        """Save multiple pieces of content"""
        pass

    def create_index(self, contents: List[ProcessedContent], output_dir: Path) -> Path:
        """Create an index file for the saved content"""
        index_path = output_dir / "index.md"

        lines = [
            "# Content Index",
            "",
            f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            f"Total documents: {len(contents)}",
            "",
            "## Documents",
            "",
        ]

        for content in contents:
            if content.original.success:
                title = content.original.title
                url = content.original.url
                words = content.word_count
                lines.append(f"- [{title}]({url}) - {words} words")

        with open(index_path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))

        return index_path
