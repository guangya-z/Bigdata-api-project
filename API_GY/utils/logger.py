import logging
import sys
from datetime import datetime

def setup_logger():
    # Configure the logging system
    logger = logging.getLogger()
    logger.setLevel(logging.INFO)
    
    # Avoid adding multiple handlers
    if logger.handlers:
        return logger
    
    # Formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)
    
    logger.addHandler(console_handler)
    
    return logger