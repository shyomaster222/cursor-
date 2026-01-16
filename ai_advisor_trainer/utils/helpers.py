"""
Utility functions for AI Advisor Training Tool
"""
import hashlib
import re
import unicodedata
from pathlib import Path
from typing import List, Optional
from urllib.parse import urlparse


def normalize_url(url: str) -> str:
    """Normalize a URL for consistent comparison"""
    parsed = urlparse(url)

    # Lowercase scheme and host
    scheme = parsed.scheme.lower()
    netloc = parsed.netloc.lower()

    # Remove trailing slash from path
    path = parsed.path.rstrip("/") or "/"

    # Rebuild URL
    normalized = f"{scheme}://{netloc}{path}"

    if parsed.query:
        normalized += f"?{parsed.query}"

    return normalized


def url_to_filename(url: str, max_length: int = 100) -> str:
    """Convert a URL to a safe filename"""
    parsed = urlparse(url)

    # Start with the path
    filename = parsed.path.strip("/").replace("/", "_")

    if not filename:
        filename = parsed.netloc

    # Remove invalid characters
    filename = re.sub(r'[<>:"/\\|?*]', "", filename)
    filename = re.sub(r"\s+", "_", filename)

    # Truncate
    if len(filename) > max_length:
        # Keep extension if present
        parts = filename.rsplit(".", 1)
        if len(parts) == 2 and len(parts[1]) <= 5:
            ext = parts[1]
            filename = parts[0][:max_length - len(ext) - 1] + "." + ext
        else:
            filename = filename[:max_length]

    return filename or "untitled"


def content_hash(content: str) -> str:
    """Generate a hash of content for deduplication"""
    return hashlib.md5(content.encode()).hexdigest()


def estimate_tokens(text: str) -> int:
    """
    Rough estimate of token count for text

    Based on ~4 characters per token average for English text.
    """
    return len(text) // 4


def chunk_text(
    text: str,
    max_tokens: int = 4000,
    overlap_tokens: int = 200
) -> List[str]:
    """
    Split text into chunks based on estimated token count

    Args:
        text: Text to chunk
        max_tokens: Maximum tokens per chunk
        overlap_tokens: Tokens to overlap between chunks

    Returns:
        List of text chunks
    """
    # Convert tokens to characters (rough estimate)
    max_chars = max_tokens * 4
    overlap_chars = overlap_tokens * 4

    if len(text) <= max_chars:
        return [text]

    chunks = []
    start = 0

    while start < len(text):
        end = start + max_chars

        # Try to break at paragraph boundary
        if end < len(text):
            # Look for paragraph break
            break_point = text.rfind("\n\n", start + max_chars // 2, end)
            if break_point != -1:
                end = break_point + 2

        chunks.append(text[start:end].strip())
        start = end - overlap_chars

    return chunks


def clean_text(text: str) -> str:
    """Clean and normalize text"""
    # Unicode normalization
    text = unicodedata.normalize("NFKC", text)

    # Normalize whitespace
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)

    # Remove control characters (except newlines)
    text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f]", "", text)

    return text.strip()


def extract_domain(url: str) -> str:
    """Extract domain from URL"""
    parsed = urlparse(url)
    return parsed.netloc


def is_valid_url(url: str) -> bool:
    """Check if a string is a valid URL"""
    try:
        result = urlparse(url)
        return all([result.scheme, result.netloc])
    except:
        return False


def format_file_size(size_bytes: int) -> str:
    """Format file size in human-readable format"""
    for unit in ["B", "KB", "MB", "GB"]:
        if size_bytes < 1024:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024
    return f"{size_bytes:.1f} TB"


def get_file_extension(url: str) -> Optional[str]:
    """Get file extension from URL"""
    parsed = urlparse(url)
    path = parsed.path

    if "." in path:
        return path.rsplit(".", 1)[1].lower()

    return None


def merge_dicts(base: dict, override: dict) -> dict:
    """Deep merge two dictionaries"""
    result = base.copy()

    for key, value in override.items():
        if key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = merge_dicts(result[key], value)
        else:
            result[key] = value

    return result


def create_slug(text: str, max_length: int = 50) -> str:
    """Create a URL-safe slug from text"""
    # Lowercase and normalize
    text = text.lower()
    text = unicodedata.normalize("NFKD", text)

    # Remove non-ASCII
    text = text.encode("ascii", "ignore").decode("ascii")

    # Replace spaces and special chars with hyphens
    text = re.sub(r"[^a-z0-9]+", "-", text)

    # Remove leading/trailing hyphens
    text = text.strip("-")

    # Truncate
    if len(text) > max_length:
        text = text[:max_length].rsplit("-", 1)[0]

    return text or "untitled"
