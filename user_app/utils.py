import os
from django.utils.log import logging

# Configure logger
logger = logging.getLogger(__name__)
info_logger = logging.getLogger('info_logger')
error_logger = logging.getLogger('error_logger')

def sanitize_filename(filename):
    # Get the filename and extension separately
    base, ext = os.path.splitext(filename)

    # Replace invalid characters with underscores
    allowed_chars = "-_.()[]{}#@&+,$!%*:;'"
    sanitized_base = "".join(c for c in base if c.isalnum() or c in allowed_chars)

    # Extract original extension (if available)
    original_filename, original_ext = os.path.splitext(filename)

    # Use the more reliable extension if available
    return f"{sanitized_base}{original_ext if original_ext else ext}"