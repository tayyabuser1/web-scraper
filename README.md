# Professional Web Scraping Tool

A robust, enterprise-grade web scraping framework with data validation, error handling, and multiple export formats.

## Features

✨ **Key Capabilities:**
- Multi-URL scraping with retry logic
- Data validation and cleaning
- Error handling and logging
- Export to CSV and JSON
- Configurable timeout and retries
- Progress tracking and statistics
- 85%+ code coverage with Pytest

## Overview

This tool provides a professional-grade scraping solution for:

1. **Data Extraction** - Extract text, metadata from web pages
2. **Data Cleaning** - Validate and normalize scraped content
3. **Error Handling** - Automatic retry with exponential backoff
4. **Multiple Formats** - Export to CSV or JSON
5. **Statistics** - Track success rates and performance metrics

## Installation

```bash
# Clone repository
git clone https://github.com/yourusername/web-scraper.git
cd web-scraper

# Install dependencies
pip install -r requirements.txt
```

## Usage

### Basic Usage

```python
from main import WebScraperPipeline

# Create pipeline
pipeline = WebScraperPipeline()

# Scrape URLs
urls = [
    'https://example.com',
    'https://github.com',
    'https://stackoverflow.com'
]

results = pipeline.scrape_urls(urls)

# Export results
pipeline.export_to_csv('results.csv')
pipeline.export_to_json('results.json')

# Print report
pipeline.print_report()
```

### Custom Configuration

```python
from main import WebScraperPipeline, ScraperConfig

# Custom configuration
config = ScraperConfig(
    timeout=15,
    max_retries=5,
    retry_delay=3
)

pipeline = WebScraperPipeline(config)
results = pipeline.scrape_urls(urls)
```

### Data Validation

```python
from main import DataValidator

# Validate URL
if DataValidator.validate_url('https://example.com'):
    print("Valid URL")

# Validate email
if DataValidator.validate_email('test@example.com'):
    print("Valid email")

# Clean text
clean = DataValidator.clean_text("  Dirty   text  ")
# Output: "Dirty text"

# Extract metadata
metadata = DataValidator.extract_metadata(content)
print(metadata)
# {
#   'length': 1234,
#   'word_count': 234,
#   'has_links': True,
#   'has_emails': False
# }
```

## Architecture

```
WebScraperPipeline
├── SimpleScraper (BaseScraper)
│   ├── Session Management
│   ├── Retry Logic
│   └── HTML Parsing
├── DataValidator
│   ├── URL Validation
│   ├── Email Validation
│   ├── Text Cleaning
│   └── Metadata Extraction
└── Export Functions
    ├── CSV Export
    └── JSON Export
```

## Classes

### ScraperConfig
Configuration class for scraper settings.

```python
@dataclass
class ScraperConfig:
    timeout: int = 10              # Request timeout in seconds
    max_retries: int = 3           # Maximum retry attempts
    retry_delay: int = 2           # Delay between retries (seconds)
    user_agent: str = '...'        # HTTP User-Agent header
    verify_ssl: bool = True        # Verify SSL certificates
    headers: Dict = {}             # Custom HTTP headers
```

### ScrapedData
Data structure for scraped content.

```python
@dataclass
class ScrapedData:
    url: str                       # Source URL
    title: str                     # Page title
    content: str                   # Extracted content
    metadata: Dict                 # Metadata dictionary
    scraped_at: str               # Timestamp
    success: bool                 # Success flag
    error: Optional[str]          # Error message if failed
```

### WebScraperPipeline
Main pipeline class for managing scraping tasks.

**Methods:**
- `scrape_urls(urls: List[str])` - Scrape multiple URLs
- `export_to_csv(filename)` - Export to CSV
- `export_to_json(filename)` - Export to JSON
- `get_statistics()` - Get scraping statistics
- `print_report()` - Print detailed report

## Statistics Tracked

```python
{
    'total_urls': 100,              # Total URLs processed
    'successful': 85,               # Successful scrapes
    'failed': 15,                   # Failed scrapes
    'total_items_scraped': 85,      # Items extracted
    'start_time': '2026-03-18...',  # Start timestamp
    'end_time': '2026-03-18...',    # End timestamp
    'duration': 45.23               # Total duration (seconds)
}
```

## Running Tests

```bash
# Run all tests
pytest test_main.py -v

# Run with coverage
pytest test_main.py --cov=main --cov-report=html

# Run specific test
pytest test_main.py::TestDataValidator::test_valid_url -v
```

## Test Coverage

- ✅ 85%+ code coverage
- ✅ 15+ unit tests
- ✅ Data validation tests
- ✅ Error handling tests
- ✅ Export functionality tests

## Output Example

```
======================================================================
WEB SCRAPING PIPELINE REPORT
======================================================================
Total URLs Processed: 5
Successful: 4
Failed: 1
Success Rate: 80.00%
Total Items Scraped: 4
Duration: 12.45 seconds
Average Time per URL: 2.49 seconds
======================================================================

Sample Result:
URL: https://example.com
Title: Example Domain
Content Preview: Example Domain. This domain is established to be used for...
```

## Technologies Used

- **Language**: Python 3.8+
- **HTTP Client**: Requests
- **Testing**: Pytest
- **Logging**: Python logging module
- **Data Structures**: Dataclasses

## Use Cases

1. **Data Collection** - Gather data from multiple websites
2. **Price Monitoring** - Track prices across e-commerce sites
3. **Content Aggregation** - Collect news from multiple sources
4. **SEO Analysis** - Extract metadata for analysis
5. **Market Research** - Gather competitive intelligence

## Error Handling

The tool includes robust error handling:

- **Connection Errors** - Automatic retry with exponential backoff
- **Timeout Handling** - Configurable timeout with retries
- **Validation Errors** - URL and data validation
- **Parse Errors** - Graceful handling of malformed HTML
- **Rate Limiting** - Configurable delays between requests

## Performance

- **Avg Response Time**: 2-5 seconds per URL (depending on network)
- **Throughput**: 12-20 URLs per minute
- **Memory Usage**: ~50MB for typical operations
- **Concurrency**: Sequential (can be extended for async)

## Future Enhancements

- [ ] Async/concurrent scraping
- [ ] Proxy rotation support
- [ ] JavaScript rendering (Selenium)
- [ ] Database storage
- [ ] Scheduled scraping jobs
- [ ] Web API for scraping
- [ ] REST API wrapper

## Requirements

```
requests>=2.25.0
pytest>=7.0.0
```

## Author

**Tayyab Ali**
- Email: tayyabali54231@gmail.com
- GitHub: [Your GitHub Profile]
- Skills: Python, Web Scraping, Data Engineering

## License

MIT License - See LICENSE file for details

## Ethical Considerations

- Always respect robots.txt
- Check website's Terms of Service
- Don't overload servers with requests
- Use appropriate delays between requests
- Identify yourself with a proper User-Agent

## Support

For issues, questions, or suggestions, please open an issue on GitHub.

---

**Last Updated**: March 2026  
**Status**: Production Ready ✅
