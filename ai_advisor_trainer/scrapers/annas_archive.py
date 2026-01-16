"""
Anna's Archive API Client

A module for searching and downloading content from Anna's Archive
for building AI knowledge bases.

Anna's Archive is a search engine that indexes books, papers, and documents
from various sources including Library Genesis, Sci-Hub, and Z-Library.
"""
import asyncio
import hashlib
import json
import re
import time
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import List, Optional, Dict, Any, Generator
from urllib.parse import urlencode, urljoin, quote_plus

import aiohttp
import requests
from bs4 import BeautifulSoup
from tenacity import retry, stop_after_attempt, wait_exponential

from ..config import ScraperConfig, default_config


class FileType(Enum):
    """Supported file types on Anna's Archive"""
    PDF = "pdf"
    EPUB = "epub"
    MOBI = "mobi"
    AZW3 = "azw3"
    FB2 = "fb2"
    DJVU = "djvu"
    TXT = "txt"
    RTF = "rtf"
    DOC = "doc"
    DOCX = "docx"
    CBR = "cbr"
    CBZ = "cbz"
    ANY = ""


class ContentType(Enum):
    """Content types for searching"""
    BOOK = "book"
    PAPER = "paper"
    MAGAZINE = "magazine"
    COMIC = "comic"
    TEXTBOOK = "textbook"
    FICTION = "fiction"
    NONFICTION = "nonfiction"
    ANY = ""


class Source(Enum):
    """Source libraries"""
    LIBGEN = "lgrs"
    LIBGEN_FICTION = "lgli"
    ZLIB = "zlib"
    SCIHUB = "scihub"
    OPENLIB = "ol"
    ANY = ""


@dataclass
class SearchResult:
    """Container for a single search result"""
    id: str
    title: str
    author: str
    publisher: str = ""
    year: str = ""
    language: str = ""
    file_type: str = ""
    file_size: str = ""
    file_size_bytes: int = 0
    pages: int = 0
    isbn: str = ""
    md5: str = ""
    source: str = ""
    cover_url: str = ""
    detail_url: str = ""
    download_urls: List[str] = field(default_factory=list)
    description: str = ""
    subjects: List[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        """Convert to dictionary"""
        return {
            "id": self.id,
            "title": self.title,
            "author": self.author,
            "publisher": self.publisher,
            "year": self.year,
            "language": self.language,
            "file_type": self.file_type,
            "file_size": self.file_size,
            "file_size_bytes": self.file_size_bytes,
            "pages": self.pages,
            "isbn": self.isbn,
            "md5": self.md5,
            "source": self.source,
            "cover_url": self.cover_url,
            "detail_url": self.detail_url,
            "download_urls": self.download_urls,
            "description": self.description,
            "subjects": self.subjects,
        }

    @property
    def filename(self) -> str:
        """Generate a filename for this result"""
        # Clean title and author for filename
        clean_title = re.sub(r'[<>:"/\\|?*]', '', self.title)[:100]
        clean_author = re.sub(r'[<>:"/\\|?*]', '', self.author)[:50]

        if clean_author:
            base = f"{clean_author} - {clean_title}"
        else:
            base = clean_title

        ext = self.file_type.lower() if self.file_type else "pdf"
        return f"{base}.{ext}"


@dataclass
class SearchResponse:
    """Container for search response"""
    query: str
    total_results: int
    page: int
    results: List[SearchResult]
    has_more: bool = False
    search_time: float = 0.0

    def to_dict(self) -> dict:
        """Convert to dictionary"""
        return {
            "query": self.query,
            "total_results": self.total_results,
            "page": self.page,
            "results": [r.to_dict() for r in self.results],
            "has_more": self.has_more,
            "search_time": self.search_time,
        }


class AnnasArchiveClient:
    """
    Client for interacting with Anna's Archive

    Anna's Archive provides access to books and documents from multiple sources.
    This client supports searching, retrieving details, and downloading content.

    Example:
        client = AnnasArchiveClient()
        results = client.search("machine learning", file_type=FileType.PDF)
        for result in results.results:
            print(f"{result.title} by {result.author}")
    """

    BASE_URL = "https://annas-archive.org"
    SEARCH_URL = f"{BASE_URL}/search"

    # Alternative mirrors (may change)
    MIRRORS = [
        "https://annas-archive.org",
        "https://annas-archive.se",
        "https://annas-archive.li",
    ]

    def __init__(
        self,
        config: Optional[ScraperConfig] = None,
        base_url: Optional[str] = None,
        timeout: int = 30,
        max_retries: int = 3,
    ):
        self.config = config or default_config.scraper
        self.base_url = base_url or self.BASE_URL
        self.timeout = timeout
        self.max_retries = max_retries
        self._last_request_time = 0
        self._session = None

        # Rate limiting
        self.min_request_interval = 2.0  # Minimum seconds between requests

    def _get_headers(self) -> dict:
        """Get request headers"""
        return {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.5",
            "Accept-Encoding": "gzip, deflate, br",
            "Connection": "keep-alive",
            "Upgrade-Insecure-Requests": "1",
        }

    def _respect_rate_limit(self):
        """Ensure minimum delay between requests"""
        elapsed = time.time() - self._last_request_time
        if elapsed < self.min_request_interval:
            time.sleep(self.min_request_interval - elapsed)
        self._last_request_time = time.time()

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10)
    )
    def _make_request(self, url: str, params: Optional[dict] = None) -> requests.Response:
        """Make HTTP request with retry logic"""
        self._respect_rate_limit()

        response = requests.get(
            url,
            params=params,
            headers=self._get_headers(),
            timeout=self.timeout,
            allow_redirects=True,
        )
        response.raise_for_status()
        return response

    def _parse_file_size(self, size_str: str) -> int:
        """Parse file size string to bytes"""
        if not size_str:
            return 0

        size_str = size_str.upper().strip()

        multipliers = {
            'B': 1,
            'KB': 1024,
            'MB': 1024 ** 2,
            'GB': 1024 ** 3,
        }

        for suffix, multiplier in multipliers.items():
            if suffix in size_str:
                try:
                    number = float(re.sub(r'[^\d.]', '', size_str))
                    return int(number * multiplier)
                except ValueError:
                    return 0

        return 0

    def _parse_search_result(self, element: BeautifulSoup) -> Optional[SearchResult]:
        """Parse a single search result from HTML"""
        try:
            # Extract the link and ID
            link_elem = element.find("a", href=True)
            if not link_elem:
                return None

            detail_url = link_elem.get("href", "")
            if not detail_url.startswith("http"):
                detail_url = urljoin(self.base_url, detail_url)

            # Extract ID from URL (e.g., /md5/abc123)
            result_id = ""
            md5 = ""
            if "/md5/" in detail_url:
                md5 = detail_url.split("/md5/")[-1].split("/")[0].split("?")[0]
                result_id = md5

            # Title
            title_elem = element.find("h3") or element.find(class_=re.compile(r"title", re.I))
            title = title_elem.get_text(strip=True) if title_elem else "Unknown Title"

            # Author
            author = ""
            author_elem = element.find(class_=re.compile(r"author", re.I))
            if author_elem:
                author = author_elem.get_text(strip=True)
            else:
                # Try to find author in text
                text_content = element.get_text()
                author_match = re.search(r"by\s+([^,\n]+)", text_content, re.I)
                if author_match:
                    author = author_match.group(1).strip()

            # File info
            file_type = ""
            file_size = ""
            info_text = element.get_text()

            # Extract file type
            type_match = re.search(r"\b(pdf|epub|mobi|azw3|djvu|fb2|txt|doc|docx)\b", info_text, re.I)
            if type_match:
                file_type = type_match.group(1).upper()

            # Extract file size
            size_match = re.search(r"(\d+(?:\.\d+)?\s*(?:KB|MB|GB|B))", info_text, re.I)
            if size_match:
                file_size = size_match.group(1)

            # Year
            year = ""
            year_match = re.search(r"\b(19\d{2}|20\d{2})\b", info_text)
            if year_match:
                year = year_match.group(1)

            # Language
            language = ""
            lang_elem = element.find(class_=re.compile(r"lang", re.I))
            if lang_elem:
                language = lang_elem.get_text(strip=True)

            # Cover image
            cover_url = ""
            img_elem = element.find("img")
            if img_elem:
                cover_url = img_elem.get("src", "")
                if cover_url and not cover_url.startswith("http"):
                    cover_url = urljoin(self.base_url, cover_url)

            return SearchResult(
                id=result_id,
                title=title,
                author=author,
                year=year,
                language=language,
                file_type=file_type,
                file_size=file_size,
                file_size_bytes=self._parse_file_size(file_size),
                md5=md5,
                detail_url=detail_url,
                cover_url=cover_url,
            )

        except Exception as e:
            print(f"Error parsing search result: {e}")
            return None

    def search(
        self,
        query: str,
        page: int = 1,
        file_type: FileType = FileType.ANY,
        content_type: ContentType = ContentType.ANY,
        source: Source = Source.ANY,
        language: str = "",
        sort: str = "",
    ) -> SearchResponse:
        """
        Search Anna's Archive

        Args:
            query: Search query string
            page: Page number (1-indexed)
            file_type: Filter by file type (PDF, EPUB, etc.)
            content_type: Filter by content type (book, paper, etc.)
            source: Filter by source library
            language: Filter by language code (e.g., "en", "es")
            sort: Sort order ("newest", "oldest", "largest", "smallest")

        Returns:
            SearchResponse with results

        Example:
            results = client.search("python programming", file_type=FileType.PDF)
            for book in results.results:
                print(f"{book.title} - {book.file_size}")
        """
        start_time = time.time()

        # Build search URL
        params = {"q": query}

        if file_type != FileType.ANY:
            params["ext"] = file_type.value

        if source != Source.ANY:
            params["src"] = source.value

        if language:
            params["lang"] = language

        if sort:
            params["sort"] = sort

        if page > 1:
            params["page"] = page

        try:
            response = self._make_request(self.SEARCH_URL, params)
            soup = BeautifulSoup(response.text, "lxml")

            # Find search results container
            results = []

            # Try different selectors for results
            result_containers = (
                soup.select("main a[href*='/md5/']") or
                soup.select("div[class*='result']") or
                soup.select("article") or
                soup.select("li[class*='search']")
            )

            for container in result_containers:
                # Get parent element that contains full result info
                parent = container
                if container.name == "a":
                    parent = container.find_parent("div") or container

                result = self._parse_search_result(parent)
                if result and result.title != "Unknown Title":
                    results.append(result)

            # Try to get total results count
            total_results = len(results)
            total_elem = soup.find(string=re.compile(r"(\d+)\s*results?", re.I))
            if total_elem:
                match = re.search(r"(\d[\d,]*)", str(total_elem))
                if match:
                    total_results = int(match.group(1).replace(",", ""))

            # Check if there are more pages
            has_more = bool(soup.find("a", href=re.compile(r"page=\d+")))

            search_time = time.time() - start_time

            return SearchResponse(
                query=query,
                total_results=total_results,
                page=page,
                results=results,
                has_more=has_more,
                search_time=search_time,
            )

        except Exception as e:
            print(f"Search error: {e}")
            return SearchResponse(
                query=query,
                total_results=0,
                page=page,
                results=[],
                has_more=False,
                search_time=time.time() - start_time,
            )

    def search_all(
        self,
        query: str,
        max_pages: int = 5,
        **kwargs
    ) -> Generator[SearchResult, None, None]:
        """
        Search and yield all results across multiple pages

        Args:
            query: Search query
            max_pages: Maximum pages to fetch
            **kwargs: Additional search parameters

        Yields:
            SearchResult objects
        """
        for page in range(1, max_pages + 1):
            response = self.search(query, page=page, **kwargs)

            for result in response.results:
                yield result

            if not response.has_more:
                break

    def get_details(self, md5_or_url: str) -> Optional[SearchResult]:
        """
        Get detailed information for a specific item

        Args:
            md5_or_url: MD5 hash or detail URL

        Returns:
            SearchResult with full details including download URLs
        """
        if md5_or_url.startswith("http"):
            url = md5_or_url
        else:
            url = f"{self.base_url}/md5/{md5_or_url}"

        try:
            response = self._make_request(url)
            soup = BeautifulSoup(response.text, "lxml")

            # Extract title
            title = ""
            title_elem = soup.find("h1") or soup.find(class_=re.compile(r"title", re.I))
            if title_elem:
                title = title_elem.get_text(strip=True)

            # Extract author
            author = ""
            author_elem = soup.find(string=re.compile(r"Author", re.I))
            if author_elem:
                parent = author_elem.find_parent()
                if parent:
                    author = parent.get_text().replace("Author:", "").strip()

            # Extract description
            description = ""
            desc_elem = soup.find(class_=re.compile(r"description", re.I))
            if desc_elem:
                description = desc_elem.get_text(strip=True)

            # Extract download links
            download_urls = []
            for link in soup.find_all("a", href=True):
                href = link.get("href", "")
                text = link.get_text(strip=True).lower()

                # Look for download links
                if any(kw in text for kw in ["download", "get", "mirror"]):
                    if not href.startswith("http"):
                        href = urljoin(self.base_url, href)
                    download_urls.append(href)

                # Also check for direct file links
                if any(ext in href.lower() for ext in [".pdf", ".epub", ".mobi"]):
                    if not href.startswith("http"):
                        href = urljoin(self.base_url, href)
                    download_urls.append(href)

            # Extract other metadata
            metadata = {}
            for row in soup.find_all(["tr", "div"], class_=re.compile(r"row|meta", re.I)):
                text = row.get_text(separator=": ", strip=True)
                if ":" in text:
                    key, value = text.split(":", 1)
                    metadata[key.strip().lower()] = value.strip()

            # Extract MD5 from URL
            md5 = ""
            if "/md5/" in url:
                md5 = url.split("/md5/")[-1].split("/")[0].split("?")[0]

            return SearchResult(
                id=md5,
                title=title,
                author=author,
                publisher=metadata.get("publisher", ""),
                year=metadata.get("year", ""),
                language=metadata.get("language", ""),
                file_type=metadata.get("format", metadata.get("extension", "")),
                file_size=metadata.get("size", metadata.get("file size", "")),
                pages=int(metadata.get("pages", 0) or 0),
                isbn=metadata.get("isbn", ""),
                md5=md5,
                detail_url=url,
                download_urls=list(set(download_urls)),  # Remove duplicates
                description=description,
            )

        except Exception as e:
            print(f"Error getting details: {e}")
            return None

    def get_download_links(self, md5_or_url: str) -> List[str]:
        """
        Get download links for an item

        Args:
            md5_or_url: MD5 hash or detail URL

        Returns:
            List of download URLs
        """
        details = self.get_details(md5_or_url)
        if details:
            return details.download_urls
        return []

    def download(
        self,
        md5_or_url: str,
        output_dir: Path,
        filename: Optional[str] = None,
        progress_callback: Optional[callable] = None,
    ) -> Optional[Path]:
        """
        Download a file from Anna's Archive

        Args:
            md5_or_url: MD5 hash or detail URL
            output_dir: Directory to save the file
            filename: Optional custom filename
            progress_callback: Optional callback(bytes_downloaded, total_bytes)

        Returns:
            Path to downloaded file, or None if failed
        """
        # Get details and download links
        details = self.get_details(md5_or_url)
        if not details or not details.download_urls:
            print("No download links found")
            return None

        # Determine filename
        if not filename:
            filename = details.filename

        output_path = Path(output_dir) / filename
        output_dir.mkdir(parents=True, exist_ok=True)

        # Try each download link
        for download_url in details.download_urls:
            try:
                print(f"Trying: {download_url}")

                self._respect_rate_limit()

                response = requests.get(
                    download_url,
                    headers=self._get_headers(),
                    timeout=self.timeout * 2,
                    stream=True,
                    allow_redirects=True,
                )

                if response.status_code == 200:
                    total_size = int(response.headers.get("content-length", 0))
                    downloaded = 0

                    with open(output_path, "wb") as f:
                        for chunk in response.iter_content(chunk_size=8192):
                            if chunk:
                                f.write(chunk)
                                downloaded += len(chunk)

                                if progress_callback:
                                    progress_callback(downloaded, total_size)

                    print(f"Downloaded: {output_path}")
                    return output_path

            except Exception as e:
                print(f"Download failed from {download_url}: {e}")
                continue

        print("All download attempts failed")
        return None


class AnnasArchiveAsync(AnnasArchiveClient):
    """Async version of Anna's Archive client"""

    async def _make_request_async(
        self,
        session: aiohttp.ClientSession,
        url: str,
        params: Optional[dict] = None
    ) -> str:
        """Make async HTTP request"""
        await asyncio.sleep(self.min_request_interval)

        async with session.get(
            url,
            params=params,
            headers=self._get_headers(),
            timeout=aiohttp.ClientTimeout(total=self.timeout),
        ) as response:
            response.raise_for_status()
            return await response.text()

    async def search_async(
        self,
        query: str,
        **kwargs
    ) -> SearchResponse:
        """Async search method"""
        async with aiohttp.ClientSession() as session:
            params = {"q": query}

            file_type = kwargs.get("file_type", FileType.ANY)
            if file_type != FileType.ANY:
                params["ext"] = file_type.value

            source = kwargs.get("source", Source.ANY)
            if source != Source.ANY:
                params["src"] = source.value

            if kwargs.get("language"):
                params["lang"] = kwargs["language"]

            if kwargs.get("page", 1) > 1:
                params["page"] = kwargs["page"]

            start_time = time.time()

            try:
                html = await self._make_request_async(session, self.SEARCH_URL, params)
                soup = BeautifulSoup(html, "lxml")

                results = []
                result_containers = (
                    soup.select("main a[href*='/md5/']") or
                    soup.select("div[class*='result']")
                )

                for container in result_containers:
                    parent = container.find_parent("div") or container
                    result = self._parse_search_result(parent)
                    if result and result.title != "Unknown Title":
                        results.append(result)

                return SearchResponse(
                    query=query,
                    total_results=len(results),
                    page=kwargs.get("page", 1),
                    results=results,
                    has_more=bool(soup.find("a", href=re.compile(r"page=\d+"))),
                    search_time=time.time() - start_time,
                )

            except Exception as e:
                print(f"Async search error: {e}")
                return SearchResponse(
                    query=query,
                    total_results=0,
                    page=kwargs.get("page", 1),
                    results=[],
                    search_time=time.time() - start_time,
                )

    async def download_async(
        self,
        md5_or_url: str,
        output_dir: Path,
        filename: Optional[str] = None,
    ) -> Optional[Path]:
        """Async download method"""
        details = self.get_details(md5_or_url)
        if not details or not details.download_urls:
            return None

        if not filename:
            filename = details.filename

        output_path = Path(output_dir) / filename
        output_dir.mkdir(parents=True, exist_ok=True)

        async with aiohttp.ClientSession() as session:
            for download_url in details.download_urls:
                try:
                    await asyncio.sleep(self.min_request_interval)

                    async with session.get(
                        download_url,
                        headers=self._get_headers(),
                        timeout=aiohttp.ClientTimeout(total=self.timeout * 2),
                    ) as response:
                        if response.status == 200:
                            with open(output_path, "wb") as f:
                                async for chunk in response.content.iter_chunked(8192):
                                    f.write(chunk)

                            return output_path

                except Exception as e:
                    print(f"Async download failed: {e}")
                    continue

        return None
