"""
Pytest test suite for Web Scraping Tool
"""

import pytest
from main import (
    DataValidator, SimpleScraper, WebScraperPipeline,
    ScrapedData, ScraperConfig
)


class TestDataValidator:
    """Test data validation functions"""
    
    def test_valid_url(self):
        """Test valid URL validation"""
        valid_urls = [
            'https://example.com',
            'http://www.example.com',
            'https://example.com/path/to/page'
        ]
        for url in valid_urls:
            assert DataValidator.validate_url(url)
    
    def test_invalid_url(self):
        """Test invalid URL detection"""
        invalid_urls = [
            'not a url',
            'htp://example.com',
            'example.com',
            ''
        ]
        for url in invalid_urls:
            assert not DataValidator.validate_url(url)
    
    def test_clean_text(self):
        """Test text cleaning"""
        dirty_text = "  This   is   dirty   text  "
        clean = DataValidator.clean_text(dirty_text)
        assert 'This is dirty text' in clean
        assert '   ' not in clean
    
    def test_valid_email(self):
        """Test email validation"""
        valid_emails = [
            'test@example.com',
            'user.name@example.co.uk',
            'name+tag@example.com'
        ]
        for email in valid_emails:
            assert DataValidator.validate_email(email)
    
    def test_invalid_email(self):
        """Test invalid email detection"""
        invalid_emails = [
            'not_an_email',
            '@example.com',
            'test@',
            'test @example.com'
        ]
        for email in invalid_emails:
            assert not DataValidator.validate_email(email)
    
    def test_extract_metadata(self):
        """Test metadata extraction"""
        content = "This is a test content with http://example.com link"
        metadata = DataValidator.extract_metadata(content)
        
        assert 'length' in metadata
        assert 'word_count' in metadata
        assert 'has_links' in metadata
        assert metadata['has_links'] is True


class TestScraperConfig:
    """Test scraper configuration"""
    
    def test_default_config(self):
        """Test default configuration"""
        config = ScraperConfig()
        assert config.timeout == 10
        assert config.max_retries == 3
        assert config.retry_delay == 2
        assert config.verify_ssl is True
    
    def test_custom_config(self):
        """Test custom configuration"""
        config = ScraperConfig(timeout=20, max_retries=5)
        assert config.timeout == 20
        assert config.max_retries == 5


class TestSimpleScraper:
    """Test simple scraper functionality"""
    
    @pytest.fixture
    def scraper(self):
        """Create scraper instance"""
        config = ScraperConfig()
        return SimpleScraper(config)
    
    def test_scraper_initialization(self, scraper):
        """Test scraper initialization"""
        assert scraper.config is not None
        assert scraper.session is not None
    
    def test_parse_html(self, scraper):
        """Test HTML parsing"""
        html = """
        <html>
        <head><title>Test Page</title></head>
        <body><p>This is test content</p></body>
        </html>
        """
        
        result = scraper.parse(html, 'https://example.com')
        
        assert result.url == 'https://example.com'
        assert 'Test Page' in result.title
        assert 'test content' in result.content.lower()
        assert result.success is True
    
    def test_parse_html_no_title(self, scraper):
        """Test parsing HTML without title"""
        html = "<html><body><p>Content</p></body></html>"
        result = scraper.parse(html, 'https://example.com')
        
        assert 'No title found' in result.title
        assert 'Content' in result.content


class TestWebScraperPipeline:
    """Test scraping pipeline"""
    
    @pytest.fixture
    def pipeline(self):
        """Create pipeline instance"""
        return WebScraperPipeline()
    
    def test_pipeline_initialization(self, pipeline):
        """Test pipeline initialization"""
        assert pipeline.results == []
        assert pipeline.statistics['total_urls'] == 0
        assert pipeline.statistics['successful'] == 0
    
    def test_pipeline_statistics(self, pipeline):
        """Test statistics tracking"""
        stats = pipeline.get_statistics()
        
        assert 'total_urls' in stats
        assert 'successful' in stats
        assert 'failed' in stats
        assert 'duration' in stats
    
    def test_empty_export(self, pipeline, tmp_path):
        """Test exporting empty results"""
        csv_file = tmp_path / "empty.csv"
        pipeline.export_to_csv(str(csv_file))
        # Should not crash with empty results
        assert True


class TestScrapedData:
    """Test ScrapedData structure"""
    
    def test_scraped_data_creation(self):
        """Test creating ScrapedData instance"""
        data = ScrapedData(
            url='https://example.com',
            title='Example',
            content='Content here'
        )
        
        assert data.url == 'https://example.com'
        assert data.title == 'Example'
        assert data.success is True
        assert data.error is None
    
    def test_scraped_data_with_error(self):
        """Test ScrapedData with error"""
        data = ScrapedData(
            url='https://example.com',
            title='',
            content='',
            success=False,
            error='Connection timeout'
        )
        
        assert data.success is False
        assert data.error == 'Connection timeout'


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
