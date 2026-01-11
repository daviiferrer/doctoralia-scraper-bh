"""
Configuration settings for Doctoralia Scraper.
Centralizes URLS, Selectors, and File Paths.
"""
import os

# URLs
BASE_URL = "https://www.doctoralia.com.br"
SEARCH_URL = "https://www.doctoralia.com.br/pesquisa?q=Oftalmologista&loc=Belo%20Horizonte%2C%20MG&filters%5Bspecializations%5D%5B0%5D=65&page=1"

# Browser Settings
USER_AGENT = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/142.0.0.0 Safari/537.36'
VIEWPORT = {'width': 1920, 'height': 1080}
HEADLESS_PHASE1 = False  # Keep false for potential captcha manual resolution
HEADLESS_PHASE2 = True

# Files
CHECKPOINT_FILE = os.path.join("data", "scraper_checkpoint.json")
OUTPUT_DIR = "data"
LOG_FILE_PREFIX = "doctoralia_scraper"

# CSS Selectors
SELECTORS = {
    'profile': {
        'card': 'div[data-doctor-url]',
        'link': 'data-doctor-url',
        'name': 'data-doctor-name'
    },
    'data': {
        'name': ['h1[itemprop="name"]', 'h1.doctor-name', 'h1'],
        'address': ['.address-full-text', '[itemprop="streetAddress"]', '.address-text', '.places-section address'],
        'phone_btn': ['button[data-id="show-phone-number-modal"]', 'a.show-phone-number', 'button.show-phone', 'a[data-event-label="show-phone"]'],
        'phone_text': ['.phone-number-revealed', '.phone-number', 'a[href^="tel:"]'],
        'modal': 'div.modal.modal-z-index-stacked.show',
        'modal_close': 'button.close'
    }
}
