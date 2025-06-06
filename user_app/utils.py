import os
import re
from django.db.models import Q
from django.utils.log import logging
from user_app.models import User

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


def sanitize_string(value, allowed_chars="-_"):
    """
    Sanitize a string by removing any character that is not alphanumeric
    or in the allowed_chars.
    """
    if not isinstance(value, str):
        # If the value is not a string, force it to string first
        value = str(value)
    return "".join(c for c in value if c.isalnum() or c in allowed_chars)


def validate_nif_dni(value):
    """
    Validates Spanish NIF or DNI.
    Rules:
    - Must be 8 digits followed by a letter (DNI)
    - Or other NIF formats like X, Y, Z + 7 digits + letter
    """
    nif_regex = re.compile(r'^[XYZ]?\d{7,8}[A-Z]$', re.IGNORECASE)

    if not value:
        raise ValueError("NIF/DNI is required.")

    if not nif_regex.match(value):
        raise ValueError("Invalid NIF/DNI format.")

    # Additional letter control (for more strict validation)
    nif_numbers = value[:-1]
    control_letter = value[-1].upper()

    if value[0] in 'XYZ':
        replace = {'X': '0', 'Y': '1', 'Z': '2'}
        nif_numbers = replace[value[0]] + value[1:-1]

    if not nif_numbers.isdigit():
        raise ValueError("NIF/DNI contains invalid characters.")

    letters = 'TRWAGMYFPDXBNJZSQVHLCKE'
    correct_letter = letters[int(nif_numbers) % 23]

    if control_letter != correct_letter:
        raise ValueError("Invalid NIF/DNI control letter.")


def username_email_exists(username=None, email=None):
    """
    Check if a user exists with given username or email.
    Raises an Exception if conflicts are found.
    """
    errors = []
    if username and User.objects.filter(Q(username=username)).exists():
        errors.append("User already exists with that username.")
    if email and User.objects.filter(Q(email=email)).exists():
        errors.append("User already exists with that email.")

    if errors:
        raise Exception(f"user_error: {str(errors)}")

STATE_CHOICES = {
    'assigned': 0,
    'delivered': 1,
    'completed': 2,
    'rejected': 3,
}