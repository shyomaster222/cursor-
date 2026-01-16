"""
Claude Projects formatter for creating knowledge base files
"""
import json
from datetime import datetime
from pathlib import Path
from typing import List, Optional, Dict, Any

from .base_formatter import BaseFormatter
from ..processors.content_processor import ProcessedContent
from ..config import OutputConfig


class ClaudeProjectFormatter(BaseFormatter):
    """
    Formatter optimized for Claude Projects knowledge bases

    Claude Projects work best with:
    - Plain text or Markdown files
    - Clear structure and headings
    - Proper source attribution
    - Chunked content for large documents (to stay within context limits)
    - Multiple smaller files rather than one large file
    """

    def __init__(self, config: Optional[OutputConfig] = None):
        super().__init__(config)
        self.max_file_size = 100000  # ~100KB recommended max per file

    def format_single(self, content: ProcessedContent) -> str:
        """Format content optimized for Claude Projects"""
        lines = []

        # Clear header with source info
        lines.append("=" * 60)
        lines.append(f"TITLE: {content.original.title}")
        lines.append(f"SOURCE: {content.original.url}")
        lines.append(f"DOMAIN: {content.original.domain}")

        if content.original.metadata.get("author"):
            lines.append(f"AUTHOR: {content.original.metadata['author']}")

        if content.original.metadata.get("published_date"):
            lines.append(f"DATE: {content.original.metadata['published_date']}")

        lines.append(f"WORD COUNT: {content.word_count}")
        lines.append("=" * 60)
        lines.append("")

        # Description/Summary
        if content.summary:
            lines.append("SUMMARY:")
            lines.append(content.summary)
            lines.append("")

        # Main content in markdown format
        lines.append("CONTENT:")
        lines.append("")
        lines.append(content.markdown)

        return "\n".join(lines)

    def format_as_chunks(
        self,
        content: ProcessedContent,
        chunk_size: int = 4000
    ) -> List[str]:
        """
        Format content as multiple chunks for large documents

        Returns list of formatted chunks with proper headers
        """
        from ..processors.content_processor import ContentProcessor

        processor = ContentProcessor()
        chunks = processor.chunk_content(
            content.markdown,
            chunk_size=chunk_size,
            overlap=200,
            preserve_paragraphs=True
        )

        formatted_chunks = []
        total_chunks = len(chunks)

        for i, chunk in enumerate(chunks, 1):
            lines = []

            lines.append("=" * 60)
            lines.append(f"TITLE: {content.original.title} (Part {i}/{total_chunks})")
            lines.append(f"SOURCE: {content.original.url}")
            lines.append(f"CHUNK: {i} of {total_chunks}")
            lines.append("=" * 60)
            lines.append("")
            lines.append(chunk)

            formatted_chunks.append("\n".join(lines))

        return formatted_chunks

    def save_single(
        self,
        content: ProcessedContent,
        output_path: Optional[Path] = None
    ) -> Path:
        """Save content as a single file"""
        if output_path is None:
            output_path = self.get_output_path(content, "txt", subfolder="claude")

        formatted = self.format_single(content)

        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(formatted)

        return output_path

    def save_chunked(
        self,
        content: ProcessedContent,
        output_dir: Optional[Path] = None,
        chunk_size: int = 4000
    ) -> List[Path]:
        """Save content as multiple chunked files"""
        if output_dir is None:
            output_dir = self.config.output_dir / "claude" / self.sanitize_filename(content.original.domain)

        output_dir.mkdir(parents=True, exist_ok=True)

        chunks = self.format_as_chunks(content, chunk_size)
        saved_paths = []

        base_name = self.sanitize_filename(content.original.title)

        for i, chunk in enumerate(chunks, 1):
            filename = f"{base_name}_part{i:03d}.txt"
            file_path = output_dir / filename

            with open(file_path, "w", encoding="utf-8") as f:
                f.write(chunk)

            saved_paths.append(file_path)

        return saved_paths

    def save_batch(
        self,
        contents: List[ProcessedContent],
        output_dir: Optional[Path] = None
    ) -> List[Path]:
        """Save multiple contents, chunking large files automatically"""
        saved_paths = []

        if output_dir is None:
            output_dir = self.config.output_dir / "claude"

        for content in contents:
            if not content.original.success:
                continue

            # Check if content needs chunking
            formatted = self.format_single(content)

            if len(formatted) > self.max_file_size:
                # Save as chunks
                paths = self.save_chunked(content, output_dir)
                saved_paths.extend(paths)
            else:
                # Save as single file
                filename = self.sanitize_filename(content.original.title) + ".txt"
                file_path = output_dir / filename
                output_dir.mkdir(parents=True, exist_ok=True)

                with open(file_path, "w", encoding="utf-8") as f:
                    f.write(formatted)

                saved_paths.append(file_path)

        # Create index
        if self.config.create_index_file and saved_paths:
            self.create_index(contents, output_dir)

        return saved_paths

    def create_project_manifest(
        self,
        contents: List[ProcessedContent],
        project_name: str,
        output_dir: Path
    ) -> Path:
        """
        Create a manifest file describing the knowledge base

        This can be used as project instructions or context.
        """
        manifest_path = output_dir / "MANIFEST.txt"

        lines = [
            "=" * 60,
            f"CLAUDE PROJECT KNOWLEDGE BASE: {project_name}",
            "=" * 60,
            "",
            f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            f"Total Documents: {len([c for c in contents if c.original.success])}",
            f"Total Words: {sum(c.word_count for c in contents if c.original.success)}",
            "",
            "DOCUMENT SOURCES:",
            "-" * 40,
        ]

        for content in contents:
            if content.original.success:
                lines.append(f"- {content.original.title}")
                lines.append(f"  URL: {content.original.url}")
                lines.append(f"  Words: {content.word_count}")
                lines.append("")

        lines.extend([
            "-" * 40,
            "",
            "USAGE INSTRUCTIONS:",
            "This knowledge base contains scraped content from the above sources.",
            "Use this information to provide accurate, well-sourced responses.",
            "Always cite the source URL when referencing specific information.",
        ])

        with open(manifest_path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))

        return manifest_path


class JSONFormatter(BaseFormatter):
    """
    JSON formatter for structured data export

    Useful for:
    - Programmatic access
    - Database imports
    - Custom processing pipelines
    """

    def format_single(self, content: ProcessedContent) -> str:
        """Format content as JSON"""
        data = content.to_dict()
        return json.dumps(data, indent=self.config.json_indent, ensure_ascii=False)

    def save_single(
        self,
        content: ProcessedContent,
        output_path: Optional[Path] = None
    ) -> Path:
        """Save content as JSON file"""
        if output_path is None:
            output_path = self.get_output_path(content, "json")

        formatted = self.format_single(content)

        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(formatted)

        return output_path

    def save_batch(
        self,
        contents: List[ProcessedContent],
        output_dir: Optional[Path] = None
    ) -> List[Path]:
        """Save all content as a single JSONL file"""
        if output_dir is None:
            output_dir = self.config.output_dir

        output_dir.mkdir(parents=True, exist_ok=True)

        # Save as JSONL (one JSON object per line)
        jsonl_path = output_dir / "knowledge_base.jsonl"

        with open(jsonl_path, "w", encoding="utf-8") as f:
            for content in contents:
                if content.original.success:
                    data = content.to_dict()
                    f.write(json.dumps(data, ensure_ascii=False) + "\n")

        # Also save as single JSON array
        json_path = output_dir / "knowledge_base.json"
        all_data = [c.to_dict() for c in contents if c.original.success]

        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(all_data, f, indent=2, ensure_ascii=False)

        return [jsonl_path, json_path]

    def save_as_dataset(
        self,
        contents: List[ProcessedContent],
        output_path: Optional[Path] = None,
        include_metadata: bool = True
    ) -> Path:
        """
        Save as a training dataset format

        Format suitable for fine-tuning or RAG systems.
        """
        if output_path is None:
            output_path = self.config.output_dir / "dataset.jsonl"

        output_path.parent.mkdir(parents=True, exist_ok=True)

        with open(output_path, "w", encoding="utf-8") as f:
            for content in contents:
                if not content.original.success:
                    continue

                entry = {
                    "text": content.markdown,
                    "title": content.original.title,
                    "url": content.original.url,
                }

                if include_metadata:
                    entry["metadata"] = {
                        "domain": content.original.domain,
                        "word_count": content.word_count,
                        "scraped_at": content.original.scraped_at.isoformat(),
                    }

                f.write(json.dumps(entry, ensure_ascii=False) + "\n")

        return output_path
