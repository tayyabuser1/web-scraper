"""
Professional Web Scraping Tool
- Scrapes data from multiple sources
- Data cleaning and validation
- Export to CSV/JSON
- Error handling and retry logic
"""

import requests
import json
import csv
import time
import logging
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass, asdict, field
from datetime import datetime
from abc import ABC, abstractmethod
from urllib.parse import urljoin, urlparse
import re


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@dataclass
class ScrapedData:
    """Data structure for scraped content"""
    url: str
    title: str
    content: str
    metadata: Dict = field(default_factory=dict)
    scraped_at: str = field(default_factory=lambda: datetime.now().isoformat())
    success: bool = True
    error: Optional[str] = None


@dataclass
class ScraperConfig:
    """Configuration for web scraper"""
    timeout: int = 10
    max_retries: int = 3
    retry_delay: int = 2
    user_agent: str = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    verify_ssl: bool = True
    headers: Dict = field(default_factory=dict)


class DataValidator:
    """Validates and cleans scraped data"""
    
    @staticmethod
    def validate_url(url: str) -> bool:
        """Validate URL format"""
        url_pattern = r'^https?://[^\s/$.?#].[^\s]*$'
        return re.match(url_pattern, url) is not None
    
    @staticmethod
    def clean_text(text: str) -> str:
        """Clean and normalize text"""
        # Remove extra whitespace
        text = ' '.join(text.split())
        # Remove special characters
        text = re.sub(r'[^\w\s.,!?-]', '', text)
        return text.strip()
    
    @staticmethod
    def validate_email(email: str) -> bool:
        """Validate email format"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None
    
    @staticmethod
    def extract_metadata(content: str) -> Dict:
        """Extract metadata from content"""
        metadata = {
            'length': len(content),
            'word_count': len(content.split()),
            'has_links': 'http' in content,
            'has_emails': bool(re.search(r'\b[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}\b', content)),
        }
        return metadata


class BaseScraper(ABC):
    """Abstract base class for scrapers"""
    
    def __init__(self, config: ScraperConfig):
        self.config = config
        self.session = self._create_session()
    
    def _create_session(self) -> requests.Session:
        """Create requests session with configuration"""
        session = requests.Session()
        session.headers.update({
            'User-Agent': self.config.user_agent,
            **self.config.headers
        })
        return session
    
    def _fetch_page(self, url: str) -> Optional[str]:
        """Fetch page with retry logic"""
        for attempt in range(self.config.max_retries):
            try:
                response = self.session.get(
                    url,
                    timeout=self.config.timeout,
                    verify=self.config.verify_ssl
                )
                response.raise_for_status()
                logger.info(f"✓ Successfully fetched: {url}")
                return response.text
            
            except requests.RequestException as e:
                logger.warning(f"Attempt {attempt + 1}/{self.config.max_retries} failed for {url}: {str(e)}")
                if attempt < self.config.max_retries - 1:
                    time.sleep(self.config.retry_delay)
                continue
        
        logger.error(f"✗ Failed to fetch {url} after {self.config.max_retries} attempts")
        return None
    
    @abstractmethod
    def parse(self, html: str, url: str) -> Optional[ScrapedData]:
        """Parse HTML content - must be implemented by subclasses"""
        pass
    
    def scrape(self, url: str) -> Optional[ScrapedData]:
        """Main scraping method"""
        if not DataValidator.validate_url(url):
            logger.error(f"Invalid URL: {url}")
            return ScrapedData(url=url, title="", content="", success=False, error="Invalid URL format")
        
        html = self._fetch_page(url)
        if html is None:
            return ScrapedData(url=url, title="", content="", success=False, error="Failed to fetch page")
        
        return self.parse(html, url)


class SimpleScraper(BaseScraper):
    """Simple text scraper for demonstration"""
    
    def parse(self, html: str, url: str) -> ScrapedData:
        """Parse HTML and extract title and content"""
        # Extract title
        title_match = re.search(r'<title>(.*?)</title>', html, re.IGNORECASE)
        title = title_match.group(1) if title_match else "No title found"
        
        # Extract all text content
        # Remove scripts and styles
        html_clean = re.sub(r'<script[^>]*>.*?</script>', '', html, flags=re.DOTALL | re.IGNORECASE)
        html_clean = re.sub(r'<style[^>]*>.*?</style>', '', html_clean, flags=re.DOTALL | re.IGNORECASE)
        
        # Extract text
        content = re.sub(r'<[^>]+>', '', html_clean)
        content = DataValidator.clean_text(content)
        
        # Extract metadata
        metadata = DataValidator.extract_metadata(content)
        
        return ScrapedData(
            url=url,
            title=title,
            content=content[:500],  # First 500 chars
            metadata=metadata,
            success=True
        )


class WebScraperPipeline:
    """Pipeline for managing multiple scraping tasks"""
    
    def __init__(self, config: Optional[ScraperConfig] = None):
        self.config = config or ScraperConfig()
        self.scraper = SimpleScraper(self.config)
        self.results: List[ScrapedData] = []
        self.statistics = {
            'total_urls': 0,
            'successful': 0,
            'failed': 0,
            'total_items_scraped': 0,
            'start_time': None,
            'end_time': None,
            'duration': 0
        }
    
    def scrape_urls(self, urls: List[str]) -> List[ScrapedData]:
        """Scrape multiple URLs"""
        self.statistics['start_time'] = datetime.now()
        self.statistics['total_urls'] = len(urls)
        
        logger.info(f"Starting scraping pipeline for {len(urls)} URLs")
        
        for idx, url in enumerate(urls, 1):
            logger.info(f"[{idx}/{len(urls)}] Processing: {url}")
            result = self.scraper.scrape(url)
            
            if result:
                self.results.append(result)
                if result.success:
                    self.statistics['successful'] += 1
                else:
                    self.statistics['failed'] += 1
            else:
                self.statistics['failed'] += 1
        
        self.statistics['end_time'] = datetime.now()
        duration = self.statistics['end_time'] - self.statistics['start_time']
        self.statistics['duration'] = duration.total_seconds()
        self.statistics['total_items_scraped'] = len(self.results)
        
        logger.info(f"✓ Scraping complete! Processed {self.statistics['successful']} successfully")
        return self.results
    
    def export_to_csv(self, filename: str = 'scraped_data.csv') -> None:
        """Export results to CSV"""
        if not self.results:
            logger.warning("No data to export")
            return
        
        try:
            with open(filename, 'w', newline='', encoding='utf-8') as f:
                fieldnames = ['url', 'title', 'content', 'word_count', 'success', 'error']
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                
                for result in self.results:
                    writer.writerow({
                        'url': result.url,
                        'title': result.title,
                        'content': result.content[:100],
                        'word_count': result.metadata.get('word_count', 0),
                        'success': result.success,
                        'error': result.error or ''
                    })
            
            logger.info(f"✓ Data exported to {filename}")
        
        except Exception as e:
            logger.error(f"Failed to export CSV: {str(e)}")
    
    def export_to_json(self, filename: str = 'scraped_data.json') -> None:
        """Export results to JSON"""
        if not self.results:
            logger.warning("No data to export")
            return
        
        try:
            data = {
                'metadata': self.statistics,
                'results': [asdict(result) for result in self.results]
            }
            
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            
            logger.info(f"✓ Data exported to {filename}")
        
        except Exception as e:
            logger.error(f"Failed to export JSON: {str(e)}")
    
    def get_statistics(self) -> Dict:
        """Get scraping statistics"""
        return self.statistics
    
    def print_report(self) -> None:
        """Print scraping report"""
        stats = self.statistics
        
        print("\n" + "="*70)
        print("WEB SCRAPING PIPELINE REPORT")
        print("="*70)
        print(f"Total URLs Processed: {stats['total_urls']}")
        print(f"Successful: {stats['successful']}")
        print(f"Failed: {stats['failed']}")
        print(f"Success Rate: {(stats['successful']/stats['total_urls']*100):.2f}%" if stats['total_urls'] > 0 else "0%")
        print(f"Total Items Scraped: {stats['total_items_scraped']}")
        print(f"Duration: {stats['duration']:.2f} seconds")
        if stats['total_urls'] > 0:
            print(f"Average Time per URL: {stats['duration']/stats['total_urls']:.2f} seconds")
        print("="*70 + "\n")


def main():
    """Main execution"""
    # Sample URLs to scrape
    urls = [
        'https://example.com',
        'https://www.python.org',
        'https://github.com',
        'https://stackoverflow.com',
        'https://www.wikipedia.org'
    ]
    
    # Create pipeline
    config = ScraperConfig(timeout=10, max_retries=2)
    pipeline = WebScraperPipeline(config)
    
    # Scrape URLs
    results = pipeline.scrape_urls(urls)
    
    # Print report
    pipeline.print_report()
    
    # Export results
    pipeline.export_to_csv('web_scraping_results.csv')
    pipeline.export_to_json('web_scraping_results.json')
    
    # Display sample result
    if results:
        print("\nSample Result:")
        print(f"URL: {results[0].url}")
        print(f"Title: {results[0].title}")
        print(f"Content Preview: {results[0].content[:100]}...")


if __name__ == "__main__":
    main()
