"""
Markdown formatter for Perplexity Spaces and general use
"""
import json
from datetime import datetime
from pathlib import Path
from typing import List, Optional

from .base_formatter import BaseFormatter
from ..processors.content_processor import ProcessedContent
from ..config import OutputConfig


class MarkdownFormatter(BaseFormatter):
    """
    Formatter for Markdown output

    Ideal for:
    - Perplexity Spaces
    - General knowledge bases
    - Documentation systems
    """

    def format_single(self, content: ProcessedContent) -> str:
        """Format content as Markdown with metadata header"""
        lines = []

        # YAML frontmatter
        lines.append("---")
        lines.append(f"title: \"{content.original.title}\"")
        lines.append(f"source: \"{content.original.url}\"")

        if content.original.metadata.get("author"):
            lines.append(f"author: \"{content.original.metadata['author']}\"")

        if content.original.metadata.get("published_date"):
            lines.append(f"date: \"{content.original.metadata['published_date']}\"")

        if self.config.include_timestamps:
            lines.append(f"scraped_at: \"{content.original.scraped_at.isoformat()}\"")

        lines.append(f"word_count: {content.word_count}")
        lines.append(f"reading_time: {content.reading_time_minutes} min")
        lines.append("---")
        lines.append("")

        # Title
        lines.append(f"# {content.original.title}")
        lines.append("")

        # Source link
        if self.config.include_source_urls:
            lines.append(f"> Source: [{content.original.url}]({content.original.url})")
            lines.append("")

        # Summary if available
        if content.summary:
            lines.append("## Summary")
            lines.append("")
            lines.append(content.summary)
            lines.append("")

        # Main content
        lines.append("## Content")
        lines.append("")
        lines.append(content.markdown)

        return "\n".join(lines)

    def save_single(
        self,
        content: ProcessedContent,
        output_path: Optional[Path] = None
    ) -> Path:
        """Save content as Markdown file"""
        if output_path is None:
            output_path = self.get_output_path(content, "md")

        formatted = self.format_single(content)

        with open(output_path, "w", encoding="utf-8") as f:
            f.write(formatted)

        return output_path

    def save_batch(
        self,
        contents: List[ProcessedContent],
        output_dir: Optional[Path] = None
    ) -> List[Path]:
        """Save multiple contents as Markdown files"""
        saved_paths = []

        for content in contents:
            if not content.original.success:
                continue

            if output_dir:
                filename = self.sanitize_filename(content.original.title) + ".md"
                output_path = output_dir / filename
                output_dir.mkdir(parents=True, exist_ok=True)
            else:
                output_path = None

            path = self.save_single(content, output_path)
            saved_paths.append(path)

        # Create index if configured
        if self.config.create_index_file and saved_paths:
            index_dir = saved_paths[0].parent
            self.create_index(contents, index_dir)

        return saved_paths


class PerplexityFormatter(MarkdownFormatter):
    """
    Specialized formatter optimized for Perplexity Spaces

    Perplexity Spaces work best with:
    - Clean, well-structured Markdown
    - Clear hierarchical headings
    - Source attribution
    - Concise content chunks
    """

    def format_single(self, content: ProcessedContent) -> str:
        """Format optimized for Perplexity Spaces"""
        lines = []

        # Title as H1
        lines.append(f"# {content.original.title}")
        lines.append("")

        # Source and metadata block
        lines.append("**Source Information:**")
        lines.append(f"- URL: {content.original.url}")
        lines.append(f"- Domain: {content.original.domain}")

        if content.original.metadata.get("author"):
            lines.append(f"- Author: {content.original.metadata['author']}")

        if content.original.metadata.get("published_date"):
            lines.append(f"- Published: {content.original.metadata['published_date']}")

        lines.append("")

        # Key points / Summary
        if content.summary:
            lines.append("## Key Points")
            lines.append("")
            lines.append(content.summary)
            lines.append("")

        # Table of contents from headings
        if content.headings:
            lines.append("## Table of Contents")
            lines.append("")
            for heading in content.headings:
                indent = "  " * (heading["level"] - 1)
                lines.append(f"{indent}- {heading['text']}")
            lines.append("")

        # Main content
        lines.append("## Full Content")
        lines.append("")
        lines.append(content.markdown)

        return "\n".join(lines)

    def format_for_space(
        self,
        contents: List[ProcessedContent],
        space_name: str = "Knowledge Base"
    ) -> str:
        """
        Format multiple documents as a single file for a Perplexity Space

        This creates a comprehensive document with all sources combined.
        """
        lines = []

        # Header
        lines.append(f"# {space_name}")
        lines.append("")
        lines.append(f"*Last updated: {datetime.now().strftime('%Y-%m-%d')}*")
        lines.append(f"*Contains {len(contents)} documents*")
        lines.append("")

        # Table of contents
        lines.append("## Documents in this Collection")
        lines.append("")
        for i, content in enumerate(contents, 1):
            if content.original.success:
                lines.append(f"{i}. [{content.original.title}](#{self.sanitize_filename(content.original.title).lower()})")
        lines.append("")
        lines.append("---")
        lines.append("")

        # Each document
        for content in contents:
            if not content.original.success:
                continue

            anchor = self.sanitize_filename(content.original.title).lower()
            lines.append(f"<a name=\"{anchor}\"></a>")
            lines.append("")

            # Document section
            lines.append(f"## {content.original.title}")
            lines.append("")
            lines.append(f"*Source: [{content.original.domain}]({content.original.url})*")
            lines.append("")

            # Content
            lines.append(content.markdown)
            lines.append("")
            lines.append("---")
            lines.append("")

        return "\n".join(lines)

    def save_as_space(
        self,
        contents: List[ProcessedContent],
        space_name: str,
        output_path: Optional[Path] = None
    ) -> Path:
        """Save all content as a single Perplexity Space file"""
        if output_path is None:
            output_path = self.config.output_dir / f"{self.sanitize_filename(space_name)}.md"

        formatted = self.format_for_space(contents, space_name)

        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(formatted)

        return output_path
