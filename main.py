import argparse
import sys
import os
from app.scraper import DoctoraliaScraper
from app.exporter import DataExporter
from app.utils import logger
from app.config import OUTPUT_DIR, LOG_FILE_PREFIX

def main():
    parser = argparse.ArgumentParser(description="Doctoralia Scraper Professional")
    parser.add_argument('--collect', action='store_true', help='Run Phase 1: Collect URLs')
    parser.add_argument('--extract', action='store_true', help='Run Phase 2: Extract Data (Phones)')
    parser.add_argument('--export', action='store_true', help='Export existing data to CSV/JSON/Excel')
    parser.add_argument('--full', action='store_true', help='Run full process (Collect -> Extract -> Export)')
    parser.add_argument('--test-export', action='store_true', help='Test export with current checkpoint data')
    
    args = parser.parse_args()

    # Default to full if no args provided? Or print help?
    if not any(vars(args).values()):
        parser.print_help()
        print("\n\n[INFO] Running FULL process by default in 5 seconds...")
        import time
        time.sleep(5)
        args.full = True

    scraper = DoctoraliaScraper()

    if args.collect or args.full:
        scraper.phase1_collect_urls(max_pages=65)

    if args.extract or args.full:
        scraper.phase2_extract_data()

    if args.export or args.full or args.test_export:
        # Ensure data is clean before exporting
        scraper.clean_data()
        
        data = scraper.doctors_data
        if not data:
            # Try to load from checkpoint if not in memory
            data = scraper.checkpoint_data.get('doctors_data', [])
        
        if data:
            # Create output dir if not exists (though config says 'output', let's just use current dir for simplicity as per user habit)
            # functionality kept simple as requested
            
            logger.info("Exporting data...")
            DataExporter.save_csv(data)
            DataExporter.save_json(data)
            DataExporter.save_excel(data)
            DataExporter.save_google_sheets(data)
        else:
            logger.warning("No data to export.")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        logger.warning("Interrupted by user.")
        sys.exit(0)
    except Exception as e:
        logger.critical(f"Unhandled exception: {e}")
        sys.exit(1)
