"""
Sitemap scraper for discovering and scraping entire websites
"""
import re
import gzip
from typing import List, Optional, Set
from urllib.parse import urlparse, urljoin
from xml.etree import ElementTree

import requests
from bs4 import BeautifulSoup

from .web_scraper import WebScraper, ScrapedContent, AsyncWebScraper
from ..config import ScraperConfig


class SitemapScraper:
    """Scraper that discovers URLs from sitemaps and robots.txt"""

    def __init__(self, config: Optional[ScraperConfig] = None):
        self.scraper = WebScraper(config)
        self.async_scraper = AsyncWebScraper(config)
        self.discovered_urls: Set[str] = set()

    def get_robots_txt(self, base_url: str) -> Optional[str]:
        """Fetch robots.txt from a domain"""
        parsed = urlparse(base_url)
        robots_url = f"{parsed.scheme}://{parsed.netloc}/robots.txt"

        try:
            response = self.scraper.fetch_url(robots_url)
            return response.text
        except:
            return None

    def parse_robots_txt(self, robots_content: str, base_url: str) -> List[str]:
        """Extract sitemap URLs from robots.txt"""
        sitemaps = []
        for line in robots_content.split("\n"):
            line = line.strip().lower()
            if line.startswith("sitemap:"):
                sitemap_url = line.split(":", 1)[1].strip()
                sitemaps.append(sitemap_url)
        return sitemaps

    def fetch_sitemap(self, sitemap_url: str) -> Optional[str]:
        """Fetch sitemap content, handling gzip compression"""
        try:
            response = requests.get(
                sitemap_url,
                headers=self.scraper._get_headers(),
                timeout=self.scraper.config.timeout
            )

            # Handle gzipped sitemaps
            if sitemap_url.endswith(".gz"):
                return gzip.decompress(response.content).decode("utf-8")

            return response.text
        except Exception as e:
            print(f"Error fetching sitemap {sitemap_url}: {e}")
            return None

    def parse_sitemap(self, sitemap_content: str, base_url: str) -> List[str]:
        """Parse sitemap XML and extract URLs"""
        urls = []

        try:
            # Try XML parsing
            root = ElementTree.fromstring(sitemap_content)

            # Handle namespace
            namespace = ""
            if root.tag.startswith("{"):
                namespace = root.tag.split("}")[0] + "}"

            # Check if it's a sitemap index
            for sitemap in root.findall(f".//{namespace}sitemap"):
                loc = sitemap.find(f"{namespace}loc")
                if loc is not None and loc.text:
                    # Recursively process nested sitemaps
                    nested_content = self.fetch_sitemap(loc.text)
                    if nested_content:
                        urls.extend(self.parse_sitemap(nested_content, base_url))

            # Get regular URLs
            for url_elem in root.findall(f".//{namespace}url"):
                loc = url_elem.find(f"{namespace}loc")
                if loc is not None and loc.text:
                    urls.append(loc.text)

        except ElementTree.ParseError:
            # Try plain text parsing (one URL per line)
            for line in sitemap_content.split("\n"):
                line = line.strip()
                if line.startswith("http"):
                    urls.append(line)

        return urls

    def discover_urls_from_sitemap(self, base_url: str) -> List[str]:
        """Discover all URLs from a website's sitemap"""
        discovered = []

        # Try common sitemap locations
        parsed = urlparse(base_url)
        base = f"{parsed.scheme}://{parsed.netloc}"

        sitemap_locations = [
            f"{base}/sitemap.xml",
            f"{base}/sitemap_index.xml",
            f"{base}/sitemap.xml.gz",
            f"{base}/sitemaps/sitemap.xml",
        ]

        # Check robots.txt for sitemap locations
        robots = self.get_robots_txt(base_url)
        if robots:
            sitemap_locations = self.parse_robots_txt(robots, base_url) + sitemap_locations

        # Try each sitemap location
        for sitemap_url in sitemap_locations:
            content = self.fetch_sitemap(sitemap_url)
            if content:
                urls = self.parse_sitemap(content, base_url)
                discovered.extend(urls)
                if urls:
                    print(f"Found {len(urls)} URLs in {sitemap_url}")
                    break

        return list(set(discovered))

    def crawl_site(
        self,
        start_url: str,
        max_pages: int = 100,
        same_domain_only: bool = True,
        url_pattern: Optional[str] = None
    ) -> List[str]:
        """Crawl a website by following links"""
        parsed_start = urlparse(start_url)
        start_domain = parsed_start.netloc

        to_visit = {start_url}
        visited = set()

        while to_visit and len(visited) < max_pages:
            url = to_visit.pop()
            if url in visited:
                continue

            visited.add(url)

            try:
                result = self.scraper.scrape(url)
                if not result.success:
                    continue

                for link in result.links:
                    if link in visited:
                        continue

                    parsed_link = urlparse(link)

                    # Same domain check
                    if same_domain_only and parsed_link.netloc != start_domain:
                        continue

                    # URL pattern filter
                    if url_pattern and not re.search(url_pattern, link):
                        continue

                    to_visit.add(link)

            except Exception as e:
                print(f"Error crawling {url}: {e}")

        return list(visited)

    def scrape_site(
        self,
        base_url: str,
        max_pages: int = 100,
        use_sitemap: bool = True,
        use_crawling: bool = False,
        url_pattern: Optional[str] = None,
        use_async: bool = True
    ) -> List[ScrapedContent]:
        """
        Scrape an entire website

        Args:
            base_url: Starting URL
            max_pages: Maximum number of pages to scrape
            use_sitemap: Try to discover URLs from sitemap
            use_crawling: Crawl the site by following links
            url_pattern: Regex pattern to filter URLs
            use_async: Use async scraping for speed

        Returns:
            List of ScrapedContent objects
        """
        urls = []

        # Discover URLs from sitemap
        if use_sitemap:
            sitemap_urls = self.discover_urls_from_sitemap(base_url)
            urls.extend(sitemap_urls)
            print(f"Discovered {len(sitemap_urls)} URLs from sitemap")

        # Add URLs from crawling
        if use_crawling:
            crawled_urls = self.crawl_site(base_url, max_pages=max_pages)
            urls.extend(crawled_urls)
            print(f"Crawled {len(crawled_urls)} URLs")

        # If no URLs found, just use the base URL
        if not urls:
            urls = [base_url]

        # Remove duplicates
        urls = list(set(urls))

        # Apply URL pattern filter
        if url_pattern:
            urls = [u for u in urls if re.search(url_pattern, u)]

        # Limit to max_pages
        urls = urls[:max_pages]

        print(f"Scraping {len(urls)} URLs...")

        # Scrape all URLs
        if use_async:
            return self.async_scraper.scrape_batch(urls)
        else:
            return self.scraper.scrape_multiple(urls)


class DocumentationScraper(SitemapScraper):
    """Specialized scraper for documentation sites"""

    # Common documentation URL patterns
    DOC_PATTERNS = [
        r"/docs?/",
        r"/documentation/",
        r"/guide/",
        r"/tutorial/",
        r"/reference/",
        r"/api/",
        r"/manual/",
        r"/learn/",
        r"/getting-started",
        r"/quickstart",
    ]

    def scrape_documentation(
        self,
        base_url: str,
        max_pages: int = 200,
        include_api_docs: bool = True
    ) -> List[ScrapedContent]:
        """
        Scrape documentation from a website

        Args:
            base_url: Documentation base URL
            max_pages: Maximum pages to scrape
            include_api_docs: Include API reference documentation

        Returns:
            List of scraped documentation pages
        """
        # Build URL pattern
        patterns = self.DOC_PATTERNS.copy()
        if not include_api_docs:
            patterns = [p for p in patterns if "api" not in p.lower()]

        url_pattern = "|".join(patterns)

        return self.scrape_site(
            base_url=base_url,
            max_pages=max_pages,
            use_sitemap=True,
            use_crawling=True,
            url_pattern=url_pattern,
            use_async=True
        )
