"""
Web scraper module for extracting content from URLs
"""
import asyncio
import hashlib
import json
import re
import time
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import List, Optional, Dict, Any
from urllib.parse import urlparse, urljoin

import aiohttp
import requests
from bs4 import BeautifulSoup
from tenacity import retry, stop_after_attempt, wait_exponential

from ..config import ScraperConfig, default_config


@dataclass
class ScrapedContent:
    """Container for scraped content"""
    url: str
    title: str
    content: str
    html: str
    metadata: Dict[str, Any] = field(default_factory=dict)
    links: List[str] = field(default_factory=list)
    images: List[str] = field(default_factory=list)
    scraped_at: datetime = field(default_factory=datetime.now)
    success: bool = True
    error: Optional[str] = None

    def to_dict(self) -> dict:
        """Convert to dictionary for serialization"""
        return {
            "url": self.url,
            "title": self.title,
            "content": self.content,
            "metadata": self.metadata,
            "links": self.links,
            "images": self.images,
            "scraped_at": self.scraped_at.isoformat(),
            "success": self.success,
            "error": self.error,
        }

    @property
    def domain(self) -> str:
        """Extract domain from URL"""
        parsed = urlparse(self.url)
        return parsed.netloc

    @property
    def content_hash(self) -> str:
        """Generate hash of content for deduplication"""
        return hashlib.md5(self.content.encode()).hexdigest()


class WebScraper:
    """Main web scraper class"""

    def __init__(self, config: Optional[ScraperConfig] = None):
        self.config = config or default_config.scraper
        self.session = None
        self._last_request_time = 0

    def _get_headers(self) -> dict:
        """Get request headers"""
        headers = self.config.headers.copy()
        headers["User-Agent"] = self.config.user_agent
        return headers

    def _respect_rate_limit(self):
        """Ensure minimum delay between requests"""
        elapsed = time.time() - self._last_request_time
        if elapsed < self.config.delay_between_requests:
            time.sleep(self.config.delay_between_requests - elapsed)
        self._last_request_time = time.time()

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10)
    )
    def fetch_url(self, url: str) -> requests.Response:
        """Fetch URL with retry logic"""
        self._respect_rate_limit()
        response = requests.get(
            url,
            headers=self._get_headers(),
            timeout=self.config.timeout,
            allow_redirects=True
        )
        response.raise_for_status()
        return response

    def extract_metadata(self, soup: BeautifulSoup, url: str) -> Dict[str, Any]:
        """Extract metadata from HTML"""
        metadata = {
            "url": url,
            "domain": urlparse(url).netloc,
        }

        # Title
        title_tag = soup.find("title")
        if title_tag:
            metadata["title"] = title_tag.get_text(strip=True)

        # Meta tags
        for meta in soup.find_all("meta"):
            name = meta.get("name", meta.get("property", "")).lower()
            content = meta.get("content", "")

            if name in ["description", "og:description"]:
                metadata["description"] = content
            elif name in ["author", "og:author"]:
                metadata["author"] = content
            elif name in ["keywords"]:
                metadata["keywords"] = [k.strip() for k in content.split(",")]
            elif name in ["og:title"]:
                metadata["og_title"] = content
            elif name in ["og:image"]:
                metadata["og_image"] = content
            elif name in ["article:published_time", "datePublished"]:
                metadata["published_date"] = content
            elif name in ["article:modified_time", "dateModified"]:
                metadata["modified_date"] = content

        # Canonical URL
        canonical = soup.find("link", rel="canonical")
        if canonical:
            metadata["canonical_url"] = canonical.get("href")

        # Language
        html_tag = soup.find("html")
        if html_tag and html_tag.get("lang"):
            metadata["language"] = html_tag.get("lang")

        return metadata

    def extract_links(self, soup: BeautifulSoup, base_url: str) -> List[str]:
        """Extract all links from the page"""
        links = []
        for anchor in soup.find_all("a", href=True):
            href = anchor["href"]
            # Convert relative URLs to absolute
            absolute_url = urljoin(base_url, href)
            # Filter out non-http links
            if absolute_url.startswith(("http://", "https://")):
                links.append(absolute_url)
        return list(set(links))  # Remove duplicates

    def extract_images(self, soup: BeautifulSoup, base_url: str) -> List[str]:
        """Extract all image URLs from the page"""
        images = []
        for img in soup.find_all("img", src=True):
            src = img["src"]
            absolute_url = urljoin(base_url, src)
            if absolute_url.startswith(("http://", "https://")):
                images.append(absolute_url)
        return list(set(images))

    def extract_title(self, soup: BeautifulSoup) -> str:
        """Extract the best title from the page"""
        # Try various sources in order of preference
        # 1. og:title
        og_title = soup.find("meta", property="og:title")
        if og_title and og_title.get("content"):
            return og_title["content"].strip()

        # 2. <title> tag
        title_tag = soup.find("title")
        if title_tag:
            return title_tag.get_text(strip=True)

        # 3. First <h1>
        h1 = soup.find("h1")
        if h1:
            return h1.get_text(strip=True)

        # 4. First heading of any level
        for level in range(2, 7):
            heading = soup.find(f"h{level}")
            if heading:
                return heading.get_text(strip=True)

        return "Untitled"

    def extract_main_content(self, soup: BeautifulSoup) -> str:
        """Extract main content from HTML"""
        # Remove unwanted elements
        for element in soup.find_all([
            "script", "style", "nav", "header", "footer",
            "aside", "form", "iframe", "noscript"
        ]):
            element.decompose()

        # Remove common ad/tracking elements
        for selector in [
            "[class*='ad-']", "[class*='advertisement']",
            "[class*='social']", "[class*='share']",
            "[class*='comment']", "[class*='sidebar']",
            "[id*='ad-']", "[id*='advertisement']"
        ]:
            for element in soup.select(selector):
                element.decompose()

        # Try to find main content area
        main_content = None

        # Priority: article > main > [role="main"] > .content > #content
        for selector in ["article", "main", "[role='main']", ".content", "#content", ".post", ".entry"]:
            main_content = soup.select_one(selector)
            if main_content:
                break

        if main_content:
            return main_content.get_text(separator="\n", strip=True)

        # Fallback to body
        body = soup.find("body")
        if body:
            return body.get_text(separator="\n", strip=True)

        return soup.get_text(separator="\n", strip=True)

    def scrape(self, url: str) -> ScrapedContent:
        """Scrape a single URL"""
        try:
            response = self.fetch_url(url)
            html = response.text
            soup = BeautifulSoup(html, "lxml")

            title = self.extract_title(soup)
            content = self.extract_main_content(soup)

            # Check minimum content length
            if len(content) < self.config.min_content_length:
                return ScrapedContent(
                    url=url,
                    title=title,
                    content=content,
                    html=html,
                    success=False,
                    error=f"Content too short ({len(content)} chars)"
                )

            scraped = ScrapedContent(
                url=url,
                title=title,
                content=content,
                html=html,
            )

            if self.config.extract_metadata:
                scraped.metadata = self.extract_metadata(soup, url)

            if self.config.extract_links:
                scraped.links = self.extract_links(soup, url)

            if self.config.extract_images:
                scraped.images = self.extract_images(soup, url)

            return scraped

        except requests.exceptions.RequestException as e:
            return ScrapedContent(
                url=url,
                title="Error",
                content="",
                html="",
                success=False,
                error=str(e)
            )
        except Exception as e:
            return ScrapedContent(
                url=url,
                title="Error",
                content="",
                html="",
                success=False,
                error=f"Unexpected error: {str(e)}"
            )

    def scrape_multiple(self, urls: List[str], show_progress: bool = True) -> List[ScrapedContent]:
        """Scrape multiple URLs sequentially"""
        results = []

        if show_progress:
            from tqdm import tqdm
            urls = tqdm(urls, desc="Scraping URLs")

        for url in urls:
            result = self.scrape(url)
            results.append(result)

        return results


class AsyncWebScraper(WebScraper):
    """Async version of web scraper for faster batch processing"""

    def __init__(self, config: Optional[ScraperConfig] = None):
        super().__init__(config)
        self.semaphore = asyncio.Semaphore(self.config.max_concurrent_requests)

    async def fetch_url_async(self, session: aiohttp.ClientSession, url: str) -> tuple:
        """Fetch URL asynchronously"""
        async with self.semaphore:
            try:
                await asyncio.sleep(self.config.delay_between_requests)
                async with session.get(
                    url,
                    headers=self._get_headers(),
                    timeout=aiohttp.ClientTimeout(total=self.config.timeout)
                ) as response:
                    html = await response.text()
                    return url, html, None
            except Exception as e:
                return url, None, str(e)

    async def scrape_async(self, url: str, session: aiohttp.ClientSession) -> ScrapedContent:
        """Scrape a single URL asynchronously"""
        url, html, error = await self.fetch_url_async(session, url)

        if error:
            return ScrapedContent(
                url=url,
                title="Error",
                content="",
                html="",
                success=False,
                error=error
            )

        try:
            soup = BeautifulSoup(html, "lxml")
            title = self.extract_title(soup)
            content = self.extract_main_content(soup)

            scraped = ScrapedContent(
                url=url,
                title=title,
                content=content,
                html=html,
            )

            if self.config.extract_metadata:
                scraped.metadata = self.extract_metadata(soup, url)

            if self.config.extract_links:
                scraped.links = self.extract_links(soup, url)

            if self.config.extract_images:
                scraped.images = self.extract_images(soup, url)

            return scraped

        except Exception as e:
            return ScrapedContent(
                url=url,
                title="Error",
                content="",
                html="",
                success=False,
                error=str(e)
            )

    async def scrape_multiple_async(self, urls: List[str]) -> List[ScrapedContent]:
        """Scrape multiple URLs concurrently"""
        async with aiohttp.ClientSession() as session:
            tasks = [self.scrape_async(url, session) for url in urls]
            results = await asyncio.gather(*tasks)
            return results

    def scrape_batch(self, urls: List[str]) -> List[ScrapedContent]:
        """Convenience method to run async scraping"""
        return asyncio.run(self.scrape_multiple_async(urls))
