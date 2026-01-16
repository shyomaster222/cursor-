"""
Document processor for handling downloaded books and documents

Processes PDFs, EPUBs, and other document formats for AI knowledge bases.
"""
import io
import re
import zipfile
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import List, Optional, Dict, Any
from xml.etree import ElementTree

from bs4 import BeautifulSoup


@dataclass
class DocumentContent:
    """Container for processed document content"""
    file_path: Path
    title: str
    author: str = ""
    content: str = ""
    markdown: str = ""
    chapters: List[Dict[str, Any]] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    word_count: int = 0
    page_count: int = 0
    file_type: str = ""
    processed_at: datetime = field(default_factory=datetime.now)
    success: bool = True
    error: Optional[str] = None

    def to_dict(self) -> dict:
        """Convert to dictionary"""
        return {
            "file_path": str(self.file_path),
            "title": self.title,
            "author": self.author,
            "content": self.content,
            "markdown": self.markdown,
            "chapters": self.chapters,
            "metadata": self.metadata,
            "word_count": self.word_count,
            "page_count": self.page_count,
            "file_type": self.file_type,
            "processed_at": self.processed_at.isoformat(),
            "success": self.success,
            "error": self.error,
        }


class DocumentProcessor:
    """
    Process various document formats for AI knowledge bases

    Supports:
    - PDF (requires PyPDF2)
    - EPUB
    - Plain text
    - HTML
    """

    def __init__(self):
        self._pdf_available = False
        self._docx_available = False

        try:
            import PyPDF2
            self._pdf_available = True
            self.PyPDF2 = PyPDF2
        except ImportError:
            pass

        try:
            import docx
            self._docx_available = True
            self.docx = docx
        except ImportError:
            pass

    def process(self, file_path: Path) -> DocumentContent:
        """
        Process a document file

        Args:
            file_path: Path to the document

        Returns:
            DocumentContent with extracted text and metadata
        """
        file_path = Path(file_path)

        if not file_path.exists():
            return DocumentContent(
                file_path=file_path,
                title=file_path.stem,
                success=False,
                error="File not found"
            )

        suffix = file_path.suffix.lower()
        file_type = suffix.lstrip(".")

        try:
            if suffix == ".pdf":
                return self._process_pdf(file_path)
            elif suffix == ".epub":
                return self._process_epub(file_path)
            elif suffix in [".txt", ".md", ".markdown"]:
                return self._process_text(file_path)
            elif suffix in [".html", ".htm"]:
                return self._process_html(file_path)
            elif suffix == ".docx":
                return self._process_docx(file_path)
            else:
                return DocumentContent(
                    file_path=file_path,
                    title=file_path.stem,
                    file_type=file_type,
                    success=False,
                    error=f"Unsupported file type: {suffix}"
                )
        except Exception as e:
            return DocumentContent(
                file_path=file_path,
                title=file_path.stem,
                file_type=file_type,
                success=False,
                error=str(e)
            )

    def _process_pdf(self, file_path: Path) -> DocumentContent:
        """Process PDF file"""
        if not self._pdf_available:
            return DocumentContent(
                file_path=file_path,
                title=file_path.stem,
                file_type="pdf",
                success=False,
                error="PyPDF2 not installed. Install with: pip install PyPDF2"
            )

        content_parts = []
        metadata = {}
        page_count = 0

        with open(file_path, "rb") as f:
            reader = self.PyPDF2.PdfReader(f)
            page_count = len(reader.pages)

            # Extract metadata
            if reader.metadata:
                metadata = {
                    "title": reader.metadata.get("/Title", ""),
                    "author": reader.metadata.get("/Author", ""),
                    "subject": reader.metadata.get("/Subject", ""),
                    "creator": reader.metadata.get("/Creator", ""),
                    "producer": reader.metadata.get("/Producer", ""),
                }

            # Extract text from all pages
            for i, page in enumerate(reader.pages):
                try:
                    text = page.extract_text()
                    if text:
                        content_parts.append(f"--- Page {i + 1} ---\n{text}")
                except Exception as e:
                    content_parts.append(f"--- Page {i + 1} --- [Error: {e}]")

        content = "\n\n".join(content_parts)
        title = metadata.get("title") or file_path.stem
        author = metadata.get("author", "")

        # Create markdown version
        markdown = self._text_to_markdown(content, title, author)

        return DocumentContent(
            file_path=file_path,
            title=title,
            author=author,
            content=content,
            markdown=markdown,
            metadata=metadata,
            word_count=len(content.split()),
            page_count=page_count,
            file_type="pdf",
        )

    def _process_epub(self, file_path: Path) -> DocumentContent:
        """Process EPUB file"""
        chapters = []
        content_parts = []
        metadata = {}

        with zipfile.ZipFile(file_path, "r") as epub:
            # Find and parse the OPF file (contains metadata)
            opf_path = None
            for name in epub.namelist():
                if name.endswith(".opf"):
                    opf_path = name
                    break

            if opf_path:
                opf_content = epub.read(opf_path).decode("utf-8")
                metadata = self._parse_epub_opf(opf_content)

            # Find and parse content files
            for name in epub.namelist():
                if name.endswith((".xhtml", ".html", ".htm")):
                    try:
                        html_content = epub.read(name).decode("utf-8")
                        soup = BeautifulSoup(html_content, "lxml")

                        # Get chapter title
                        title_elem = soup.find(["h1", "h2", "h3", "title"])
                        chapter_title = title_elem.get_text(strip=True) if title_elem else name

                        # Get text content
                        body = soup.find("body")
                        if body:
                            text = body.get_text(separator="\n", strip=True)
                            if text:
                                chapters.append({
                                    "title": chapter_title,
                                    "content": text,
                                    "file": name,
                                })
                                content_parts.append(f"## {chapter_title}\n\n{text}")
                    except Exception as e:
                        print(f"Error processing {name}: {e}")

        content = "\n\n".join(content_parts)
        title = metadata.get("title") or file_path.stem
        author = metadata.get("author", "")

        # Create markdown version
        markdown = self._text_to_markdown(content, title, author)

        return DocumentContent(
            file_path=file_path,
            title=title,
            author=author,
            content=content,
            markdown=markdown,
            chapters=chapters,
            metadata=metadata,
            word_count=len(content.split()),
            page_count=len(chapters),
            file_type="epub",
        )

    def _parse_epub_opf(self, opf_content: str) -> Dict[str, Any]:
        """Parse EPUB OPF file for metadata"""
        metadata = {}

        try:
            root = ElementTree.fromstring(opf_content)

            # Handle namespace
            ns = {"dc": "http://purl.org/dc/elements/1.1/"}

            # Try to extract common metadata
            for tag, key in [
                ("title", "title"),
                ("creator", "author"),
                ("publisher", "publisher"),
                ("date", "date"),
                ("language", "language"),
                ("identifier", "identifier"),
                ("description", "description"),
                ("subject", "subject"),
            ]:
                elem = root.find(f".//{{{ns['dc']}}}{tag}")
                if elem is not None and elem.text:
                    metadata[key] = elem.text

        except Exception as e:
            print(f"Error parsing OPF: {e}")

        return metadata

    def _process_text(self, file_path: Path) -> DocumentContent:
        """Process plain text or markdown file"""
        content = file_path.read_text(encoding="utf-8", errors="ignore")
        title = file_path.stem

        # If it's markdown, use as-is; otherwise convert
        if file_path.suffix.lower() in [".md", ".markdown"]:
            markdown = content
        else:
            markdown = self._text_to_markdown(content, title)

        return DocumentContent(
            file_path=file_path,
            title=title,
            content=content,
            markdown=markdown,
            word_count=len(content.split()),
            file_type=file_path.suffix.lstrip("."),
        )

    def _process_html(self, file_path: Path) -> DocumentContent:
        """Process HTML file"""
        html_content = file_path.read_text(encoding="utf-8", errors="ignore")
        soup = BeautifulSoup(html_content, "lxml")

        # Extract title
        title_elem = soup.find("title")
        title = title_elem.get_text(strip=True) if title_elem else file_path.stem

        # Extract text
        for tag in soup.find_all(["script", "style", "nav", "footer"]):
            tag.decompose()

        body = soup.find("body") or soup
        content = body.get_text(separator="\n", strip=True)

        # Convert to markdown
        import html2text
        h2t = html2text.HTML2Text()
        h2t.ignore_links = False
        h2t.ignore_images = True
        markdown = h2t.handle(str(body))

        return DocumentContent(
            file_path=file_path,
            title=title,
            content=content,
            markdown=markdown,
            word_count=len(content.split()),
            file_type="html",
        )

    def _process_docx(self, file_path: Path) -> DocumentContent:
        """Process DOCX file"""
        if not self._docx_available:
            return DocumentContent(
                file_path=file_path,
                title=file_path.stem,
                file_type="docx",
                success=False,
                error="python-docx not installed. Install with: pip install python-docx"
            )

        doc = self.docx.Document(file_path)

        # Extract text
        content_parts = []
        for para in doc.paragraphs:
            if para.text.strip():
                content_parts.append(para.text)

        content = "\n\n".join(content_parts)
        title = file_path.stem

        # Try to get title from document properties
        if doc.core_properties.title:
            title = doc.core_properties.title

        author = doc.core_properties.author or ""

        metadata = {
            "title": title,
            "author": author,
            "created": str(doc.core_properties.created) if doc.core_properties.created else "",
            "modified": str(doc.core_properties.modified) if doc.core_properties.modified else "",
        }

        markdown = self._text_to_markdown(content, title, author)

        return DocumentContent(
            file_path=file_path,
            title=title,
            author=author,
            content=content,
            markdown=markdown,
            metadata=metadata,
            word_count=len(content.split()),
            file_type="docx",
        )

    def _text_to_markdown(
        self,
        content: str,
        title: str,
        author: str = ""
    ) -> str:
        """Convert plain text to markdown format"""
        lines = [f"# {title}", ""]

        if author:
            lines.extend([f"**Author:** {author}", ""])

        lines.extend(["---", "", content])

        return "\n".join(lines)

    def process_batch(
        self,
        file_paths: List[Path],
        show_progress: bool = True
    ) -> List[DocumentContent]:
        """Process multiple documents"""
        results = []

        if show_progress:
            from tqdm import tqdm
            file_paths = tqdm(file_paths, desc="Processing documents")

        for file_path in file_paths:
            result = self.process(file_path)
            results.append(result)

        return results

    def chunk_document(
        self,
        doc: DocumentContent,
        chunk_size: int = 4000,
        overlap: int = 200
    ) -> List[str]:
        """
        Split document into chunks suitable for knowledge bases

        Args:
            doc: DocumentContent to chunk
            chunk_size: Maximum characters per chunk
            overlap: Character overlap between chunks

        Returns:
            List of text chunks
        """
        text = doc.markdown or doc.content

        if len(text) <= chunk_size:
            return [text]

        chunks = []

        # Try to split by chapters first
        if doc.chapters:
            current_chunk = []
            current_length = 0

            for chapter in doc.chapters:
                chapter_text = f"## {chapter['title']}\n\n{chapter['content']}"

                if current_length + len(chapter_text) > chunk_size and current_chunk:
                    chunks.append("\n\n".join(current_chunk))
                    current_chunk = []
                    current_length = 0

                current_chunk.append(chapter_text)
                current_length += len(chapter_text)

            if current_chunk:
                chunks.append("\n\n".join(current_chunk))

        else:
            # Split by paragraphs
            paragraphs = text.split("\n\n")
            current_chunk = []
            current_length = 0

            for para in paragraphs:
                if current_length + len(para) > chunk_size and current_chunk:
                    chunk_text = "\n\n".join(current_chunk)
                    chunks.append(chunk_text)

                    # Keep last paragraph for overlap
                    if current_chunk and len(current_chunk[-1]) <= overlap:
                        current_chunk = [current_chunk[-1]]
                        current_length = len(current_chunk[0])
                    else:
                        current_chunk = []
                        current_length = 0

                current_chunk.append(para)
                current_length += len(para)

            if current_chunk:
                chunks.append("\n\n".join(current_chunk))

        return chunks
