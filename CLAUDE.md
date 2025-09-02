# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a Y Combinator companies scraper that extracts company information and job listings from the YC company directory. The project includes multiple scraping approaches with different performance characteristics.

## Key Commands

### Environment Setup
```bash
# Setup virtual environment and dependencies
python run_scraper.py  # Recommended: Interactive setup script

# Manual setup
python3 -m venv venv
source venv/bin/activate  # macOS/Linux
# or venv\Scripts\activate  # Windows
pip install -r requirements.txt
```

### Running Scrapers
```bash
# Full scraper (recommended) - scrapes all 1000+ companies
python ycombinator_scraper_full.py

# Concurrent scraper - configurable threading
python ycombinator_scraper_concurrent.py

# Interactive launcher with menu options
python run_scraper.py
```

### Data Analysis
```bash
# Check generated Excel files
python check_excel.py

# Generate detailed reports
python generate_report.py
```

## Architecture

### Core Scraper Classes
- **YCombinatorFullScraper**: Full-featured scraper for all companies
- **YCombinatorConcurrentScraper**: Configurable multi-threaded version

Both scrapers use:
- Selenium WebDriver for dynamic content handling
- Multi-threading with configurable worker counts (5-15 threads recommended)
- ChromeDriver with automatic management via webdriver-manager
- Data export to Excel with multiple worksheets

### Key Configuration Points
- `max_workers`: Thread count (line ~585 in scraper files, default 10)
- `headless`: Browser visibility mode (True for background operation)
- `max_companies`: Optional limit for testing (modify scrape_all() calls)

### Data Flow
1. Main thread loads YC companies directory
2. Worker threads scrape individual company pages in parallel
3. Job listings extracted from company career pages
4. Data consolidated into Excel with sheets: companies, jobs, statistics

### Output Structure
- **Company Info**: Name, URL, description, location, YC batch
- **Job Listings**: Position title, salary, location, requirements
- **Statistics**: Summary metrics and analysis

## Performance Tuning

### Thread Configuration
- 5-10 workers: Safe for most systems
- 10-15 workers: Optimal performance/stability balance
- 15+ workers: Risk of rate limiting/blocking

### Memory Management
- Full scraping of 1000+ companies requires ~1-2GB RAM
- Use max_companies parameter for testing/smaller datasets
- Monitor for memory leaks during long runs

### Rate Limiting
- Built-in delays between requests
- Automatic retry logic for failed requests
- Respectful scraping practices implemented

## File Structure

### Main Scripts
- `run_scraper.py`: Interactive launcher and environment setup
- `ycombinator_scraper_full.py`: Primary full-scale scraper
- `ycombinator_scraper_concurrent.py`: Alternative concurrent implementation

### Utilities
- `check_excel.py`: Excel file content analysis
- `generate_report.py`: Detailed data reporting
- `requirements.txt`: Python dependencies

### Output
- Excel files: `ycombinator_companies_*.xlsx`
- Format includes timestamp in filename
- Multiple worksheets with structured data

## Dependencies

Core requirements:
- selenium>=4.0.0: WebDriver automation
- webdriver-manager>=3.8.0: Automatic ChromeDriver management
- pandas>=1.5.0: Data manipulation
- openpyxl>=3.0.0: Excel file generation
- beautifulsoup4>=4.11.0: HTML parsing
- requests>=2.28.0: HTTP requests

## Development Notes

### Browser Requirements
- Requires Chrome browser installation
- ChromeDriver managed automatically
- Headless mode available for server environments

### Error Handling
- Comprehensive exception handling for network issues
- Automatic retries for transient failures
- Graceful degradation when company pages unavailable

### Logging
- INFO level logging enabled by default
- Thread-safe logging with timestamps
- Progress indicators for long-running operations