import time
import random
import json
import os
import sys
from datetime import datetime, timedelta
from typing import List, Dict
import re
import copy

from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup

from .config import (
    BASE_URL, SEARCH_URL, USER_AGENT, VIEWPORT, 
    HEADLESS_PHASE1, HEADLESS_PHASE2, 
    CHECKPOINT_FILE, SELECTORS
)
from .utils import logger

class DoctoraliaScraper:
    """Main class for Doctoralia Scraping operations."""

    def __init__(self):
        self.profile_links = []
        self.doctors_data = []
        self.checkpoint_data = self.load_checkpoint()

    def load_checkpoint(self) -> dict:
        """Loads previous checkpoint if exists."""
        if os.path.exists(CHECKPOINT_FILE):
            try:
                with open(CHECKPOINT_FILE, 'r', encoding='utf-8') as f:
                    checkpoint = json.load(f)
                    logger.info(f">> Checkpoint found: {len(checkpoint.get('profile_links', []))} URLs collected")
                    return checkpoint
            except Exception as e:
                logger.warning(f"Error loading checkpoint: {e}")
        return {'profile_links': [], 'doctors_data': [], 'last_page': 0}

    def save_checkpoint(self):
        """Saves current progress."""
        try:
            checkpoint = {
                'profile_links': list(set(self.profile_links)),
                'doctors_data': self.doctors_data,
                'last_page': getattr(self, 'current_page', 0),
                'timestamp': datetime.now().isoformat()
            }
            with open(CHECKPOINT_FILE, 'w', encoding='utf-8') as f:
                json.dump(checkpoint, f, ensure_ascii=False, indent=2)
            logger.info(f">> Checkpoint saved: {len(self.profile_links)} URLs, {len(self.doctors_data)} processed")
        except Exception as e:
            logger.error(f"Error saving checkpoint: {e}")

    def clean_data(self):
        """Public method to repair/clean loaded data (phones/addresses)."""
        logger.info("Running data cleaning/repair...")
        if not self.doctors_data:
             self.doctors_data = self.checkpoint_data.get('doctors_data', [])
        
        self._repair_phone_formats()
        self._repair_addresses()
        
        # Sync back to checkpoint data structure
        self.checkpoint_data['doctors_data'] = self.doctors_data
        # Optional: Save immediately to persist fixes
        self.save_checkpoint()


    def phase1_collect_urls(self, max_pages=500) -> List[str]:
        """Phase 1: Collect profile URLs."""
        logger.info("=== PHASE 1: URL Collection ===")
        
        links_unique = set(self.checkpoint_data.get('profile_links', []))
        start_page = self.checkpoint_data.get('last_page', 0) + 1
        
        logger.info(f"Resuming from page {start_page} with {len(links_unique)} URLs already collected")

        with sync_playwright() as p:
            browser = p.chromium.launch(headless=HEADLESS_PHASE1)
            context = browser.new_context(user_agent=USER_AGENT, viewport=VIEWPORT)
            page = context.new_page()

            for page_num in range(start_page, max_pages + 1):
                self.current_page = page_num
                try:
                    separator = '&' if '?' in SEARCH_URL else '?'
                    url = f"{SEARCH_URL}{separator}page={page_num}"
                    
                    logger.info(f"--- Page {page_num}/{max_pages} ---")
                    logger.info(f"URL: {url}")

                    # Navigation with retry
                    for attempt in range(3):
                        try:
                            time.sleep(random.uniform(2.0, 4.0)) # Human delay
                            page.goto(url, wait_until='domcontentloaded', timeout=45000)
                            
                            # Basic captcha detection
                            if "Confirmar que você é humano" in page.content() or "Access denied" in page.title():
                                logger.warning("🚨 CAPTCHA DETECTED! Please resolve it manually in the browser window.")
                                while "Confirmar que você é humano" in page.content() or "Access denied" in page.title():
                                    print('\a')
                                    time.sleep(3)
                            
                            break
                        except Exception as e:
                            logger.warning(f"Error loading page (attempt {attempt+1}): {e}")
                            time.sleep(5)
                    
                    # Extract Data
                    html = page.content()
                    soup = BeautifulSoup(html, 'html.parser')
                    elements = soup.select(SELECTORS['profile']['card'])
                    
                    links_found = []
                    for el in elements:
                        href = el.get(SELECTORS['profile']['link'])
                        if href:
                            clean_href = href.split('#')[0].split('?')[0]
                            if not clean_href.startswith('http'):
                                clean_href = BASE_URL + clean_href
                            links_found.append(clean_href)
                    
                    if not links_found:
                        logger.warning(f"🚫 No links found on page {page_num}. Assuming end of pagination.")
                        break

                    # Check for new unique links to stop if only duplicates (promoted) remain
                    new_links = [l for l in links_found if l not in links_unique]
                    if not new_links:
                         logger.warning(f"🚫 No NEW unique links found on page {page_num}. Stopping.")
                         break

                    links_unique.update(links_found)
                    logger.info(f"✨ Found {len(links_found)} links ({len(new_links)} new). Total unique: {len(links_unique)}")

                    # Checkpoint
                    if page_num % 5 == 0:
                        self.profile_links = list(links_unique)
                        self.save_checkpoint()

                except Exception as e:
                    logger.error(f"Critical error on page {page_num}: {e}")
                    continue

            browser.close()

        self.profile_links = list(links_unique)
        logger.info(f"=== PHASE 1 COMPLETED: {len(self.profile_links)} unique profiles ===\n")
        return self.profile_links

    def phase2_extract_data(self) -> List[Dict]:
        """Phase 2: Extract full data including phones."""
        logger.info("=== PHASE 2: Data Extraction ===")
        
        self.doctors_data = self.checkpoint_data.get('doctors_data', [])
        # Also check and format existing data for multiple phones
        self._repair_phone_formats()
        self._repair_addresses()

        url_list = self.profile_links if self.profile_links else self.checkpoint_data.get('profile_links', [])
        
        # Deduplication
        processed_urls = {d['link'] for d in self.doctors_data}
        urls_pending = [u for u in url_list if u not in processed_urls]

        if not urls_pending:
            logger.info("All profiles already processed.")
            return self.doctors_data

        logger.info(f"Processing {len(urls_pending)} pending profiles...")
        
        urls_queue = urls_pending[:]
        
        while urls_queue:
            try:
                with sync_playwright() as p:
                    browser = p.chromium.launch(headless=HEADLESS_PHASE2)
                    context = browser.new_context(user_agent=USER_AGENT, viewport=VIEWPORT)
                    page = context.new_page()

                    while urls_queue:
                        url = urls_queue[0]
                        logger.info(f"\nProcessing: {url}")
                        
                        try:
                            self._process_single_profile(page, url)
                            urls_queue.pop(0) # Remove on success
                            
                            # Checkpoint
                            if len(self.doctors_data) % 5 == 0:
                                self.save_checkpoint()
                                
                        except Exception as e:
                            if "Target closed" in str(e):
                                raise e # Trigger browser restart
                            logger.error(f"Error processing {url}: {e}")
                            urls_queue.pop(0) # Skip problematic URL to avoid infinite loop
                            
                    browser.close()
            
            except Exception as e:
                logger.warning(f"Browser crashed or closed: {e}. Restarting in 5s...")
                time.sleep(5)
                continue

        return self.doctors_data

    def _process_single_profile(self, page, url):
        """Extracts data from a single profile page."""
        page.goto(url, wait_until='domcontentloaded', timeout=30000)
        
        data = {
            'nome': '',
            'especialidade': 'Oftalmologia',
            'endereco': '',
            'telefone': 'Não disponível',
            'link': url
        }

        # Name
        for sel in SELECTORS['data']['name']:
            el = page.query_selector(sel)
            if el:
                data['nome'] = el.inner_text().strip()
                break
        
        # Address
        for sel in SELECTORS['data']['address']:
            el = page.query_selector(sel)
            if el:
                raw_addr = el.inner_text().strip()
                # Clean whitespace/newlines
                data['endereco'] = re.sub(r'\s+', ' ', raw_addr)
                break
        
        # Phones
        phones = self._extract_phones(page)
        if phones and phones != ["Não disponível"]:
            data['telefone'] = phones[0]
            for i, phone in enumerate(phones[1:], start=2):
                data[f'telefone {i}'] = phone
        
        self.doctors_data.append(data)
        logger.info(f"OK - Extracted: {data['nome']} | Phones: {phones}")

    def _extract_phones(self, page) -> List[str]:
        """Handles phone button clicks and modal extraction."""
        phones = []
        try:
            # Click all phone buttons
            buttons = page.query_selector_all(", ".join(SELECTORS['data']['phone_btn']))
            
            for btn in buttons:
                try:
                    # Try JS click for reliability
                    page.evaluate("(element) => element.click()", btn)
                    time.sleep(1) # Wait for animation/modal
                    
                    # Check for modal
                    modal = page.query_selector(SELECTORS['data']['modal'])
                    if modal:
                        # Extract from modal
                        for sel in SELECTORS['data']['phone_text']:
                            link = modal.query_selector(sel)
                            if link:
                                phones.append(link.inner_text().strip())
                                break
                        # Close modal
                        close_btn = modal.query_selector(SELECTORS['data']['modal_close'])
                        if close_btn:
                            page.evaluate("(element) => element.click()", close_btn)
                            time.sleep(0.5)
                    else:
                        # Maybe inline?
                        pass 
                except:
                    pass
            
            # Fallback: check valid phone elements on page if no buttons or after buttons
            # (Some might be revealed inline)
            # This logic mimics the original simplified check, but the modal one is precise.
            
            return list(dict.fromkeys(phones)) if phones else ["Não disponível"]
        except Exception as e:
            logger.warning(f"Phone extraction error: {e}")
            return ["Não disponível"]

    def _repair_phone_formats(self):
        """Repairs existing data with ' / ' separated phones."""
        count = 0
        for doc in self.doctors_data:
            main_phone = doc.get('telefone', '')
            if " / " in main_phone:
                parts = main_phone.split(" / ")
                doc['telefone'] = parts[0]
                for i, p in enumerate(parts[1:], start=2):
                    doc[f'telefone {i}'] = p
                count += 1
        if count:
            logger.info(f"Repaired {count} profiles with legacy phone format.")

    def _repair_addresses(self):
        """Repairs existing addresses by removing excessive whitespace."""
        count = 0
        for doc in self.doctors_data:
            addr = doc.get('endereco', '')
            if addr and ('\n' in addr or '  ' in addr):
                doc['endereco'] = re.sub(r'\s+', ' ', addr)
                count += 1
        if count:
            logger.info(f"Repaired {count} profiles with messy address formatting.")
