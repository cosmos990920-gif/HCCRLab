# Initialize logging system
from .logging_config import setup_logging
import os

# Setup logging when Django starts
log_level = os.getenv('LOG_LEVEL', 'INFO')
log_dir = os.getenv('LOG_DIR')  # let setup_logging resolve defaults safely

setup_logging(log_level, log_dir)