import logging
import sys
import io
from datetime import datetime
import os
from .config import LOG_FILE_PREFIX

def setup_logging():
    """Configures and returns the logger."""
    
    # Configure UTF-8 for Windows console
    if sys.platform == 'win32':
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
        sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    # Ensure logs dir exists
    if not os.path.exists('logs'):
        os.makedirs('logs')
        
    log_filename = os.path.join('logs', f'{LOG_FILE_PREFIX}_{timestamp}.log')

    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_filename, encoding='utf-8'),
            logging.StreamHandler(sys.stdout)
        ]
    )
    return logging.getLogger(__name__)

logger = setup_logging()
