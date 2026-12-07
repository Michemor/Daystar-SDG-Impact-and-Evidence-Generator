import logging
import re
from urllib.parse import urljoin
from bs4 import BeautifulSoup
from .utils import fetch_url, generate_fingerprint

logger = logging.getLogger(__name__)

class AcademicScraper:
    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (compatible; DaystarBot/1.0; +http://daystar.ac.ke)'
        }

    def scrape_department_page(self, url, department_name):
        """
        Scrapes a department's research/project page and extracts links.
        """
        html = fetch_url(url)
        if not html:
            return []

        soup = BeautifulSoup(html, 'html.parser')
        projects = []
        
        # Heuristic: Find links used in list items or research grids
        # This is a generic scraper; in production, we'd have site-specific adapters.
        possible_links = soup.find_all('a', href=True)
        
        for link in possible_links:
            href = link['href']
            text = link.get_text(strip=True)
            
            # Simple heuristic to filter out navigation links
            if len(text) > 10 and not any(x in href for x in ['login', 'contact', 'about']):
                full_url = urljoin(url, href)
                
                projects.append({
                    'title': text,
                    'url': full_url,
                    'department': department_name,
                    'fingerprint': generate_fingerprint(text + full_url)
                })
                
        return projects

    def extract_details(self, url):
        """
        Deep extraction of a specific project/publication page.
        """
        html = fetch_url(url)
        if not html:
            return None
            
        soup = BeautifulSoup(html, 'html.parser')
        metadata = {
            'url': url,
            'title': self._extract_title(soup),
            'abstract': self._extract_abstract(soup),
            'raw_text': soup.get_text(separator=' ', strip=True)[:10000] # Limit size
        }
        return metadata

    def _extract_title(self, soup):
        if soup.find('h1'):
            return soup.find('h1').get_text(strip=True)
        return soup.title.string if soup.title else 'Unknown Title'

    def _extract_abstract(self, soup):
        # Look for typical abstract containers
        meta_desc = soup.find('meta', attrs={'name': 'description'})
        if meta_desc:
            return meta_desc['content']
            
        for header in soup.find_all(['h2', 'h3']):
            if 'abstract' in header.get_text(strip=True).lower():
                # Find the next paragraph
                sibling = header.find_next('p')
                if sibling:
                    return sibling.get_text(strip=True)
        return ""
