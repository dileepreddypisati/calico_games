# =============================================================
#  Calico Games — Input Validators
#  File: validators.py
#  Purpose: Validate all user inputs BEFORE touching the DB.
#           Every function returns (True, "") on pass,
#           or (False, "Error message") on fail.
# =============================================================

import re
from datetime import datetime


# ─────────────────────────────────────────────
#  EMAIL
# ─────────────────────────────────────────────

def validate_email(email: str):
    """
    Rules:
      - Not empty
      - Must match standard email format: name@domain.ext
      - No spaces allowed
    """
    email = email.strip()
    if not email:
        return False, "Email cannot be empty."

    pattern = r'^[\w\.\+\-]+@[\w\-]+\.[a-zA-Z]{2,}$'
    if not re.match(pattern, email):
        return False, "Invalid email format. Example: john@example.com"

    return True, ""


# ─────────────────────────────────────────────
#  PASSWORD
# ─────────────────────────────────────────────

def validate_password(password: str):
    """
    Rules:
      - At least 8 characters long
      - First letter must be UPPERCASE
      - Must contain at least one number (0-9)
      - Must contain at least one lowercase letter
    """
    if not password:
        return False, "Password cannot be empty."

    if len(password) < 8:
        return False, "Password must be at least 8 characters long."

    if not password[0].isupper():
        return False, "Password must start with an uppercase letter."

    if not any(ch.isdigit() for ch in password):
        return False, "Password must contain at least one number."

    if not any(ch.islower() for ch in password):
        return False, "Password must contain at least one lowercase letter."

    return True, ""


def validate_confirm_password(password: str, confirm: str):
    """Checks both passwords match."""
    if password != confirm:
        return False, "Passwords do not match."
    return True, ""


# ─────────────────────────────────────────────
#  NAME FIELDS
# ─────────────────────────────────────────────

def validate_name(name: str, field_label: str = "Name"):
    """
    Rules:
      - Not empty
      - Only letters, spaces, hyphens, apostrophes (e.g. O'Brien, Mary-Jane)
      - 2–50 characters
    """
    name = name.strip()
    if not name:
        return False, f"{field_label} cannot be empty."

    if len(name) < 2 or len(name) > 50:
        return False, f"{field_label} must be between 2 and 50 characters."

    if not re.match(r"^[A-Za-z\s'\-]+$", name):
        return False, f"{field_label} can only contain letters, spaces, hyphens, or apostrophes."

    return True, ""


# ─────────────────────────────────────────────
#  PHONE NUMBER
# ─────────────────────────────────────────────

def validate_phone(phone: str):
    """
    Accepts formats: 212-555-0101, (212) 555-0101, 2125550101
    Strips non-digits and checks for 10 digits.
    """
    if not phone:
        return False, "Phone number cannot be empty."

    digits = re.sub(r'\D', '', phone)
    if len(digits) != 10:
        return False, "Phone number must be exactly 10 digits."

    return True, ""


# ─────────────────────────────────────────────
#  DATE OF BIRTH
# ─────────────────────────────────────────────

def validate_dob(dob_str: str):
    """
    Expects format: YYYY-MM-DD
    Customer must be at least 13 years old.
    """
    if not dob_str:
        return False, "Date of birth cannot be empty."

    try:
        dob = datetime.strptime(dob_str, "%Y-%m-%d").date()
    except ValueError:
        return False, "Date of birth must be in YYYY-MM-DD format."

    today = datetime.today().date()
    age = (today - dob).days // 365
    if age < 13:
        return False, "Customer must be at least 13 years old."
    if age > 120:
        return False, "Please enter a valid date of birth."

    return True, ""


# ─────────────────────────────────────────────
#  ZIP CODE
# ─────────────────────────────────────────────

def validate_zip(zip_code: str):
    """Accepts 5-digit US zip codes, e.g. 10001."""
    zip_code = zip_code.strip()
    if not zip_code:
        return False, "Zip code cannot be empty."
    if not re.match(r'^\d{5}$', zip_code):
        return False, "Zip code must be exactly 5 digits."
    return True, ""


# ─────────────────────────────────────────────
#  GAME FIELDS
# ─────────────────────────────────────────────

def validate_game_title(title: str):
    title = title.strip()
    if not title:
        return False, "Game title cannot be empty."
    if len(title) > 150:
        return False, "Game title must be under 150 characters."
    return True, ""


def validate_price(price_str: str):
    """Price must be a positive number with up to 2 decimal places."""
    try:
        price = float(price_str)
        if price < 0:
            return False, "Price cannot be negative."
        if price > 999.99:
            return False, "Price seems too high. Please check."
        return True, ""
    except (ValueError, TypeError):
        return False, "Price must be a valid number (e.g. 59.99)."


def validate_stock_quantity(qty_str: str):
    """Stock quantity must be a non-negative whole number."""
    try:
        qty = int(qty_str)
        if qty < 0:
            return False, "Stock quantity cannot be negative."
        return True, ""
    except (ValueError, TypeError):
        return False, "Stock quantity must be a whole number."


# ─────────────────────────────────────────────
#  BOOKING
# ─────────────────────────────────────────────

def validate_team_name(name: str):
    name = name.strip()
    if not name:
        return False, "Team name cannot be empty."
    if len(name) > 100:
        return False, "Team name must be under 100 characters."
    return True, ""


def validate_booking_date(date_str: str):
    """Booking date must be today or in the future."""
    try:
        booking_date = datetime.strptime(date_str, "%Y-%m-%d").date()
    except ValueError:
        return False, "Booking date must be in YYYY-MM-DD format."

    if booking_date < datetime.today().date():
        return False, "Booking date cannot be in the past."

    return True, ""


# ─────────────────────────────────────────────
#  CONVENIENCE: validate all fields at once
# ─────────────────────────────────────────────

def validate_all(checks: list):
    """
    Pass a list of (value, validator_function) pairs.
    Returns the first failure found, or (True, "") if all pass.

    Example:
        ok, msg = validate_all([
            (email_entry.get(), validate_email),
            (pass_entry.get(),  validate_password),
        ])
        if not ok:
            show_error(msg)
    """
    for value, validator in checks:
        ok, msg = validator(value)
        if not ok:
            return False, msg
    return True, ""
