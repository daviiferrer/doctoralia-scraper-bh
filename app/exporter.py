import csv
import json
import pandas as pd
from datetime import datetime
import os
from .utils import logger
from .config import OUTPUT_DIR

try:
    import gspread
    from google.oauth2.service_account import Credentials
    GOOGLE_SHEETS_AVAILABLE = True
except ImportError:
    GOOGLE_SHEETS_AVAILABLE = False

class DataExporter:
    """Handles data export to various formats."""

    @staticmethod
    def _get_path(filename):
        if not os.path.exists(OUTPUT_DIR):
            os.makedirs(OUTPUT_DIR)
        return os.path.join(OUTPUT_DIR, filename)

    @staticmethod
    def save_csv(data, filename=None):
        if not data:
            logger.warning("No data to save to CSV.")
            return

        if not filename:
            filename = f'oftalmologistas_bh_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
        
        filepath = DataExporter._get_path(filename)

        try:
            # Determine all fieldnames dynamically including phones
            fieldnames = ['nome', 'especialidade', 'endereco', 'link']
            # Find max phone columns
            phone_keys = set()
            for row in data:
                for key in row.keys():
                    if key.startswith('telefone'):
                        phone_keys.add(key)
            
            # Sort phone keys: telefone, telefone 2, telefone 3...
            sorted_phone_keys = sorted(list(phone_keys), key=lambda x: int(x.split(' ')[1]) if ' ' in x else 1)
            
            # Insert phones after address
            for pk in reversed(sorted_phone_keys):
                fieldnames.insert(3, pk)

            with open(filepath, 'w', newline='', encoding='utf-8-sig') as csvfile:
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames, extrasaction='ignore')
                writer.writeheader()
                writer.writerows(data)
            
            logger.info(f"✓ Data saved to CSV: {filepath}")
        except Exception as e:
            logger.error(f"Error saving CSV: {e}")

    @staticmethod
    def save_json(data, filename=None):
        if not data:
            logger.warning("No data to save to JSON.")
            return

        if not filename:
            filename = f'oftalmologistas_bh_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json'
        
        filepath = DataExporter._get_path(filename)

        try:
            export_data = {
                'metadata': {
                    'total_records': len(data),
                    'timestamp': datetime.now().isoformat(),
                    'source': 'Doctoralia Scraper'
                },
                'data': data
            }
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(export_data, f, ensure_ascii=False, indent=2)
            
            logger.info(f"✓ Data saved to JSON: {filepath}")
        except Exception as e:
            logger.error(f"Error saving JSON: {e}")

    @staticmethod
    def save_excel(data, filename=None):
        if not data:
            logger.warning("No data to save to Excel.")
            return

        if not filename:
            filename = f'oftalmologistas_bh_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx'
            
        filepath = DataExporter._get_path(filename)

        try:
            df = pd.DataFrame(data)

            # Rename columns
            rename_map = {
                'nome': 'Nome Completo',
                'especialidade': 'Especialidade',
                'endereco': 'Endereço Completo',
                'telefone': 'Telefone 1',
                'link': 'Link do Perfil'
            }
            
            for col in df.columns:
                if col.startswith('telefone '):
                    rename_map[col] = col.title()

            df = df.rename(columns=rename_map)

            # Reorder columns to have link last
            cols = [c for c in df.columns if c != 'Link do Perfil'] + ['Link do Perfil']
            df = df[cols]

            with pd.ExcelWriter(filepath, engine='openpyxl') as writer:
                df.to_excel(writer, sheet_name='Oftalmologistas', index=False)
                # Auto-adjust columns (basic)
                worksheet = writer.sheets['Oftalmologistas']
                for column in worksheet.columns:
                    try:
                        max_length = 0
                        column_letter = column[0].column_letter
                        for cell in column:
                            try:
                                if len(str(cell.value)) > max_length:
                                    max_length = len(str(cell.value))
                            except: pass
                        adjusted_width = min(max_length + 2, 50)
                        worksheet.column_dimensions[column_letter].width = adjusted_width
                    except: pass

            logger.info(f"✓ Data saved to Excel: {filepath}")
        except Exception as e:
            logger.error(f"Error saving Excel: {e}")

    @staticmethod
    def save_google_sheets(data, sheet_name="Oftalmologistas BH", share_email=None):
        if not GOOGLE_SHEETS_AVAILABLE:
            logger.warning("Google Sheets libraries not installed (gspread, google-auth). Skipping.")
            return

        if not data:
            return

        try:
            credentials_file = 'google_credentials.json'
            if not os.path.exists(credentials_file):
                logger.warning("google_credentials.json not found. Skipping Google Sheets export.")
                return

            scopes = ['https://www.googleapis.com/auth/spreadsheets', 'https://www.googleapis.com/auth/drive']
            creds = Credentials.from_service_account_file(credentials_file, scopes=scopes)
            client = gspread.authorize(creds)

            logger.info(f"Exporting to Google Sheets: {sheet_name}...")
            
            # Logic to create/open sheet would go here - simplified for now to avoid complexity in refactor
            # Assuming creating new for simplicity or user prompt
            spreadsheet = client.create(sheet_name)
            worksheet = spreadsheet.sheet1
            
            # Convert data to headers + rows
            # Need strict ordering matching columns
            # Using DataFrame logic to get headers is easier if pandas is present
            df = pd.DataFrame(data)
            headers = df.columns.tolist()
            rows = [headers] + df.values.tolist()
            
            worksheet.update(rows)
            if share_email:
                spreadsheet.share(share_email, perm_type='user', role='writer')
            
            logger.info(f"✓ Google Sheets exported: {spreadsheet.url}")
            
        except Exception as e:
            logger.error(f"Error exporting to Google Sheets: {e}")
