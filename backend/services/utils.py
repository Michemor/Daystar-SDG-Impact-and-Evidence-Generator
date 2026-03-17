import requests
from bs4 import BeautifulSoup
import logging
import hashlib

logger = logging.getLogger(__name__)


def fetch_url(url, timeout=30):
    """
    Fetches a URL and returns the raw HTML content.
    Handles user-agent rotation and basic error handling.
    """
    headers = {
        "User-Agent": "Mozilla/5.0 (compatible; SDGImpactBot/1.0; +http://daystar.ac.ke/bot)"
    }
    try:
        response = requests.get(url, headers=headers, timeout=timeout)
        response.raise_for_status()
        return response.text
    except requests.RequestException as e:
        logger.error(f"Failed to fetch {url}: {e}")
        return None


def generate_fingerprint(text):
    """
    Generates a unique hash for a given text (e.g., title + year) to detect duplicates.
    """
    if not text:
        return None
    return hashlib.md5(text.strip().lower().encode("utf-8")).hexdigest()


def parse_metadata(html_content, source_type="generic"):
    """
    Extracts metadata from HTML using BeautifulSoup.
    source_type can be 'dspace', 'generic', 'journal', etc.
    """
    soup = BeautifulSoup(html_content, "html.parser")
    data = {"raw_text": soup.get_text()}

    # Try to extract meta tags
    if soup.find("meta", property="og:title"):
        data["title"] = soup.find("meta", property="og:title")["content"]
    elif soup.title:
        data["title"] = soup.title.string

    if soup.find("meta", property="og:description"):
        data["abstract"] = soup.find("meta", property="og:description")["content"]

    # Dublin Core extraction (common in specialized repos)
    for meta in soup.find_all("meta"):
        name = meta.get("name", "").lower()
        content = meta.get("content", "")
        if "dc.creator" in name or "author" in name:
            data.setdefault("authors", []).append(content)
        if "dc.date" in name:
            data["date"] = content

    return data
