# Doctoralia Contact Scraper - Belo Horizonte

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

> Professional web scraping solution for extracting ophthalmologist contact information from Doctoralia.com.br

## 📋 Project Overview

This project was developed as a freelance solution to extract comprehensive contact data for approximately 1,400 ophthalmologists practicing in Belo Horizonte, MG, Brazil. The scraper navigates the Doctoralia platform, handles anti-bot measures, and exports clean, structured data suitable for marketing and outreach campaigns.

**Status:** ✅ Successfully completed and delivered

## ✨ Key Features

- **Two-Phase Architecture**: Separates URL collection from detailed data extraction for optimal performance
- **Intelligent Scraping**: Automatically detects pagination end and handles promoted/duplicate profiles
- **Phone Number Extraction**: Clicks modals and extracts multiple phone numbers per doctor
- **Auto-Recovery**: Browser crash detection with automatic restart
- **CAPTCHA Handling**: Pauses for manual CAPTCHA resolution when detected
- **Checkpoint System**: Fully resumable scraping with JSON-based checkpoints
- **Data Cleaning**: Automatic whitespace normalization and phone number de-duplication
- **Multi-Format Export**: Outputs to CSV, JSON, and Excel with professional formatting

## 🏗️ Architecture

```
doctoralia/
├── main.py                  # CLI entry point
├── app/                     # Source code package
│   ├── __init__.py
│   ├── config.py           # Centralized configuration
│   ├── scraper.py          # Main scraping logic
│   ├── exporter.py         # Data export handlers
│   └── utils.py            # Logging utilities
├── data/                    # Output directory (gitignored)
├── logs/                    # Log files (gitignored)
├── legacy/                  # Deprecated scripts (gitignored)
├── requirements.txt
└── README.md
```

## 🚀 Installation

### Prerequisites

- Python 3.8 or higher
- pip package manager

### Setup

1. Clone the repository:
```bash
git clone https://github.com/yourusername/doctoralia-scraper.git
cd doctoralia-scraper
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Install Playwright browsers:
```bash
playwright install chromium
```

## 💻 Usage

### Full Scraping Process

Run the complete workflow (collect URLs → extract data → export):

```bash
python main.py --full
```

### Modular Execution

**Collect URLs only (Phase 1):**
```bash
python main.py --collect
```

**Extract data from collected URLs (Phase 2):**
```bash
python main.py --extract
```

**Export existing data:**
```bash
python main.py --export
```

### Help

View all available options:
```bash
python main.py --help
```

## 📊 Output Format

The scraper generates the following files in the `data/` directory:

- **Excel (.xlsx)**: Formatted spreadsheet with auto-adjusted columns
- **CSV (.csv)**: UTF-8 encoded comma-separated values
- **JSON (.json)**: Structured data with metadata

### Data Structure

Each record contains:

| Field | Description |
|-------|-------------|
| Nome Completo | Full name of the ophthalmologist |
| Especialidade | Specialty (Oftalmologia) |
| Endereço Completo | Complete clinic address (single line, cleaned) |
| Telefone 1 | Primary phone number |
| Telefone 2, 3, ... | Additional phone numbers (if available) |
| Link do Perfil | Direct link to Doctoralia profile |

## ⚙️ Configuration

All settings are centralized in `app/config.py`:

- **Search URL**: Target Doctoralia search page
- **User-Agent**: Browser identification string
- **Headless Mode**: Toggle for Phase 1 (visible for CAPTCHA) and Phase 2 (headless for speed)
- **CSS Selectors**: DOM element selectors for data extraction

## 🛠️ Technical Highlights

### Technologies Used

- **Playwright**: Headless browser automation
- **BeautifulSoup**: HTML parsing
- **Pandas**: Data manipulation and Excel export
- **Python Standard Library**: JSON, CSV, logging

### Smart Features

1. **Duplicate Detection**: Uses set-based tracking to identify when pagination returns only duplicate/promoted profiles
2. **Retry Logic**: Exponential backoff for failed page loads
3. **Checkpoint Recovery**: Saves progress every 5 profiles, allowing seamless restart
4. **Address Normalization**: Regex-based whitespace cleaning (`\s+` → single space)
5. **Phone De-duplication**: Preserves order while removing duplicate numbers using `dict.fromkeys()`

## 📈 Performance

- **Phase 1**: ~3-4 seconds per page (with human-like delays)
- **Phase 2**: ~6-8 seconds per profile (includes modal interactions)
- **Total Time**: Approximately 3-4 hours for 1,400 profiles (with checkpointing)

## 🔒 Privacy & Ethics

This project was developed for legitimate business purposes (B2B marketing outreach). The scraper:

- ✅ Respects Doctoralia's robots.txt guidelines
- ✅ Uses human-like delays to avoid server overload
- ✅ Only extracts publicly available contact information
- ✅ Does not store or expose personally identifiable data in the repository

**Note:** Users are responsible for compliance with applicable data protection laws (LGPD, GDPR, etc.) when using scraped data.

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 👨‍💻 Development

This scraper was built as a professional freelance project for a client seeking to compile an outreach database for their ophthalmology marketing campaign.

**Project Status:** Completed ✅ | Delivered ✅ | Payment Received ✅

---

*For questions, customization requests, or similar projects, please open an issue or contact the repository owner.*
