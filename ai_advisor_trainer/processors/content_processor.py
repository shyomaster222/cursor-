"""
Content processor for cleaning and transforming scraped content
"""
import re
import unicodedata
from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any
from bs4 import BeautifulSoup
import html2text
from markdownify import markdownify

from ..config import ProcessorConfig, default_config
from ..scrapers.web_scraper import ScrapedContent


@dataclass
class ProcessedContent:
    """Container for processed content"""
    original: ScrapedContent
    text: str
    markdown: str
    summary: str = ""
    word_count: int = 0
    reading_time_minutes: int = 0
    headings: List[Dict[str, Any]] = field(default_factory=list)
    chunks: List[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        """Convert to dictionary"""
        return {
            "url": self.original.url,
            "title": self.original.title,
            "text": self.text,
            "markdown": self.markdown,
            "summary": self.summary,
            "word_count": self.word_count,
            "reading_time_minutes": self.reading_time_minutes,
            "headings": self.headings,
            "metadata": self.original.metadata,
            "scraped_at": self.original.scraped_at.isoformat(),
        }


class ContentProcessor:
    """Process and clean scraped content"""

    def __init__(self, config: Optional[ProcessorConfig] = None):
        self.config = config or default_config.processor

        # Configure html2text
        self.h2t = html2text.HTML2Text()
        self.h2t.ignore_links = False
        self.h2t.ignore_images = True
        self.h2t.ignore_emphasis = False
        self.h2t.body_width = 0  # No wrapping
        self.h2t.skip_internal_links = True
        self.h2t.inline_links = True
        self.h2t.protect_links = True

    def clean_html(self, html: str) -> str:
        """Clean HTML by removing unwanted elements"""
        soup = BeautifulSoup(html, "lxml")

        # Remove script and style elements
        if self.config.remove_scripts:
            for script in soup.find_all("script"):
                script.decompose()

        if self.config.remove_styles:
            for style in soup.find_all("style"):
                style.decompose()

        # Remove comments
        if self.config.remove_comments:
            from bs4 import Comment
            for comment in soup.find_all(string=lambda text: isinstance(text, Comment)):
                comment.extract()

        # Remove forms
        if self.config.remove_forms:
            for form in soup.find_all("form"):
                form.decompose()

        # Remove navigation elements
        if self.config.remove_navigation:
            for nav in soup.find_all(["nav", "header", "footer"]):
                nav.decompose()
            for element in soup.find_all(class_=re.compile(r"nav|menu|header|footer", re.I)):
                element.decompose()

        # Remove ad-related elements
        if self.config.remove_ads:
            ad_patterns = [
                r"ad-", r"ads-", r"advertisement", r"sponsored",
                r"promo", r"banner", r"widget", r"social-share"
            ]
            for pattern in ad_patterns:
                for element in soup.find_all(class_=re.compile(pattern, re.I)):
                    element.decompose()
                for element in soup.find_all(id=re.compile(pattern, re.I)):
                    element.decompose()

        return str(soup)

    def normalize_text(self, text: str) -> str:
        """Normalize text content"""
        # Unicode normalization
        text = unicodedata.normalize("NFKC", text)

        # Normalize whitespace
        if self.config.normalize_whitespace:
            # Replace multiple spaces with single space
            text = re.sub(r"[ \t]+", " ", text)
            # Normalize line endings
            text = text.replace("\r\n", "\n").replace("\r", "\n")
            # Remove trailing whitespace from lines
            text = "\n".join(line.rstrip() for line in text.split("\n"))

        # Remove empty lines
        if self.config.remove_empty_lines:
            # Keep at most 2 consecutive newlines
            text = re.sub(r"\n{3,}", "\n\n", text)

        return text.strip()

    def html_to_markdown(self, html: str) -> str:
        """Convert HTML to Markdown"""
        # Clean HTML first
        cleaned_html = self.clean_html(html)

        # Convert to markdown using html2text
        markdown = self.h2t.handle(cleaned_html)

        # Normalize the result
        markdown = self.normalize_text(markdown)

        return markdown

    def html_to_plain_text(self, html: str) -> str:
        """Convert HTML to plain text"""
        cleaned_html = self.clean_html(html)
        soup = BeautifulSoup(cleaned_html, "lxml")

        # Get text with proper spacing
        text = soup.get_text(separator="\n", strip=True)

        return self.normalize_text(text)

    def extract_headings(self, html: str) -> List[Dict[str, Any]]:
        """Extract heading structure from HTML"""
        soup = BeautifulSoup(html, "lxml")
        headings = []

        for level in range(1, 7):
            for heading in soup.find_all(f"h{level}"):
                headings.append({
                    "level": level,
                    "text": heading.get_text(strip=True),
                    "id": heading.get("id", ""),
                })

        return headings

    def calculate_reading_time(self, text: str, words_per_minute: int = 200) -> int:
        """Calculate estimated reading time in minutes"""
        word_count = len(text.split())
        return max(1, round(word_count / words_per_minute))

    def create_summary(self, text: str, max_sentences: int = 3) -> str:
        """Create a simple extractive summary from text"""
        # Split into sentences
        sentences = re.split(r"(?<=[.!?])\s+", text)

        # Filter out very short sentences
        sentences = [s for s in sentences if len(s.split()) > 5]

        # Take first N sentences as summary
        summary_sentences = sentences[:max_sentences]

        return " ".join(summary_sentences)

    def chunk_content(
        self,
        text: str,
        chunk_size: int = 4000,
        overlap: int = 200,
        preserve_paragraphs: bool = True
    ) -> List[str]:
        """
        Split content into chunks for knowledge bases with token limits

        Args:
            text: Text to chunk
            chunk_size: Maximum characters per chunk
            overlap: Characters to overlap between chunks
            preserve_paragraphs: Try to keep paragraphs intact

        Returns:
            List of text chunks
        """
        if len(text) <= chunk_size:
            return [text]

        chunks = []

        if preserve_paragraphs:
            paragraphs = text.split("\n\n")
            current_chunk = []
            current_length = 0

            for para in paragraphs:
                para_length = len(para)

                if current_length + para_length > chunk_size and current_chunk:
                    # Save current chunk
                    chunk_text = "\n\n".join(current_chunk)
                    chunks.append(chunk_text)

                    # Start new chunk with overlap
                    # Include last paragraph of previous chunk
                    if current_chunk:
                        overlap_text = current_chunk[-1]
                        if len(overlap_text) <= overlap:
                            current_chunk = [overlap_text]
                            current_length = len(overlap_text)
                        else:
                            current_chunk = []
                            current_length = 0
                    else:
                        current_chunk = []
                        current_length = 0

                current_chunk.append(para)
                current_length += para_length + 2  # +2 for \n\n

            # Don't forget the last chunk
            if current_chunk:
                chunks.append("\n\n".join(current_chunk))

        else:
            # Simple character-based chunking
            start = 0
            while start < len(text):
                end = start + chunk_size

                # Try to break at a sentence boundary
                if end < len(text):
                    # Look for sentence end within last 200 chars
                    search_start = max(end - 200, start)
                    match = re.search(r"[.!?]\s+", text[search_start:end])
                    if match:
                        end = search_start + match.end()

                chunks.append(text[start:end].strip())
                start = end - overlap

        return chunks

    def process(self, scraped: ScrapedContent) -> ProcessedContent:
        """
        Process scraped content

        Args:
            scraped: ScrapedContent object

        Returns:
            ProcessedContent object
        """
        if not scraped.success:
            return ProcessedContent(
                original=scraped,
                text="",
                markdown="",
            )

        # Convert to plain text and markdown
        plain_text = self.html_to_plain_text(scraped.html)
        markdown = self.html_to_markdown(scraped.html)

        # Calculate stats
        word_count = len(plain_text.split())
        reading_time = self.calculate_reading_time(plain_text)

        # Extract structure
        headings = self.extract_headings(scraped.html)

        # Create summary
        summary = self.create_summary(plain_text)

        return ProcessedContent(
            original=scraped,
            text=plain_text,
            markdown=markdown,
            summary=summary,
            word_count=word_count,
            reading_time_minutes=reading_time,
            headings=headings,
        )

    def process_batch(
        self,
        scraped_list: List[ScrapedContent],
        show_progress: bool = True
    ) -> List[ProcessedContent]:
        """Process multiple scraped contents"""
        results = []

        if show_progress:
            from tqdm import tqdm
            scraped_list = tqdm(scraped_list, desc="Processing content")

        for scraped in scraped_list:
            processed = self.process(scraped)
            results.append(processed)

        return results


class TrafilaturaProcessor(ContentProcessor):
    """
    Advanced content processor using trafilatura for better extraction
    """

    def __init__(self, config: Optional[ProcessorConfig] = None):
        super().__init__(config)

        try:
            import trafilatura
            self.trafilatura = trafilatura
        except ImportError:
            self.trafilatura = None
            print("Warning: trafilatura not installed. Using fallback extraction.")

    def extract_content(self, html: str, url: str = "") -> tuple:
        """
        Extract main content using trafilatura

        Returns:
            Tuple of (text, markdown)
        """
        if not self.trafilatura:
            return self.html_to_plain_text(html), self.html_to_markdown(html)

        # Use trafilatura for extraction
        text = self.trafilatura.extract(
            html,
            url=url,
            include_links=True,
            include_images=False,
            include_tables=True,
            include_comments=False,
            output_format="txt",
        )

        markdown = self.trafilatura.extract(
            html,
            url=url,
            include_links=True,
            include_images=False,
            include_tables=True,
            include_comments=False,
            output_format="markdown",
        )

        return text or "", markdown or ""

    def process(self, scraped: ScrapedContent) -> ProcessedContent:
        """Process using trafilatura for better extraction"""
        if not scraped.success:
            return ProcessedContent(
                original=scraped,
                text="",
                markdown="",
            )

        # Use trafilatura for extraction
        plain_text, markdown = self.extract_content(scraped.html, scraped.url)

        # Fallback to basic processing if trafilatura returns empty
        if not plain_text:
            plain_text = self.html_to_plain_text(scraped.html)
        if not markdown:
            markdown = self.html_to_markdown(scraped.html)

        # Normalize results
        plain_text = self.normalize_text(plain_text)
        markdown = self.normalize_text(markdown)

        # Calculate stats
        word_count = len(plain_text.split())
        reading_time = self.calculate_reading_time(plain_text)

        # Extract structure
        headings = self.extract_headings(scraped.html)

        # Create summary
        summary = self.create_summary(plain_text)

        return ProcessedContent(
            original=scraped,
            text=plain_text,
            markdown=markdown,
            summary=summary,
            word_count=word_count,
            reading_time_minutes=reading_time,
            headings=headings,
        )
