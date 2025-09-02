# Y Combinator Companies Scraper 🚀

A Python web scraper that extracts company information and job listings from Y Combinator's company directory. Efficiently scrapes 1000+ YC companies with multi-threaded processing and exports data to Excel format.

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)
![Selenium](https://img.shields.io/badge/Selenium-4.0+-orange.svg)

## ✨ Features

- 🔍 **Comprehensive Data Extraction**: Company info, job listings, location, batch details
- ⚡ **Multi-threaded Processing**: Configurable workers (5-15 threads) for optimal performance
- 📊 **Excel Export**: Structured output with multiple worksheets (companies, jobs, statistics)
- 🤖 **Automated Setup**: One-click environment setup with dependency management
- 🔄 **Robust Error Handling**: Automatic retries and graceful failure handling
- 📈 **Progress Tracking**: Real-time logging and progress indicators
- 🌐 **Headless Operation**: Background processing with optional GUI mode

## 🚀 Quick Start

### Prerequisites
- Python 3.8 or higher
- Chrome browser
- Stable internet connection

### Installation & Usage

#### Option 1: One-Click Setup (Recommended)
```bash
python run_scraper.py
```
This interactive script will:
- Set up virtual environment automatically
- Install all dependencies
- Provide menu options for different scraping modes

#### Option 2: Manual Setup
```bash
# Clone the repository
git clone https://github.com/yourusername/yc-companies-scraper.git
cd yc-companies-scraper

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate  # macOS/Linux
# or
venv\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt

# Run the scraper
python ycombinator_scraper_full.py
```

## 📊 Usage Examples

### Full Company Scraping
```bash
# Scrape all 1000+ YC companies
python ycombinator_scraper_full.py
```

### Concurrent Processing
```bash
# Use concurrent scraper with custom settings
python ycombinator_scraper_concurrent.py
```

### Data Analysis
```bash
# Check generated Excel files
python check_excel.py

# Generate detailed reports
python generate_report.py
```

## 📁 Output Structure

The scraper generates Excel files with the following worksheets:

- **📋 Company Information**: Name, URL, description, location, YC batch
- **💼 Job Listings**: Position title, salary range, location, requirements
- **📈 Statistics**: Summary metrics and hiring analytics

Example output filename: `ycombinator_companies_full_20250902_143022.xlsx`

## ⚙️ Configuration

### Performance Tuning
Modify thread count in the scraper files (line ~585):
```python
scraper = YCombinatorFullScraper(max_workers=10, headless=True)
```

**Recommended Settings:**
- **5-10 workers**: Safe for most systems
- **10-15 workers**: Optimal performance/stability balance
- **15+ workers**: Risk of rate limiting

### Memory Usage
- Full scraping: ~1-2GB RAM required
- Use `max_companies` parameter for testing smaller datasets

## 🛠️ Technology Stack

- **Web Automation**: Selenium WebDriver
- **HTTP Requests**: requests, BeautifulSoup4
- **Data Processing**: pandas
- **Excel Export**: openpyxl
- **Concurrency**: ThreadPoolExecutor
- **Driver Management**: webdriver-manager

## 📋 Requirements

```
requests>=2.28.0
pandas>=1.5.0
beautifulsoup4>=4.11.0
openpyxl>=3.0.0
lxml>=4.9.0
selenium>=4.0.0
webdriver-manager>=3.8.0
```

## 🚨 Important Notes

### Compliance & Ethics
- **Respectful Scraping**: Built-in rate limiting and delays
- **Terms of Service**: Please review YC's robots.txt and terms before use
- **Research Purpose**: Intended for educational and research use only
- **No Commercial Use**: Respect the data and use responsibly

### Rate Limiting
- Automatic delays between requests
- Respectful scraping practices implemented
- Monitor for changes in website structure

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## ⚠️ Disclaimer

This tool is for educational and research purposes only. Users are responsible for:
- Complying with Y Combinator's terms of service
- Respecting rate limits and server resources
- Using scraped data ethically and legally
- Not overloading the target website

The authors assume no responsibility for misuse of this software.

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Y Combinator for maintaining their company directory
- The open-source Python community
- Contributors and users who provide feedback

---

**⭐ Star this repository if you found it useful!**

For issues, questions, or contributions, please open an issue on GitHub.