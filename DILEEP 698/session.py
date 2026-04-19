# =============================================================
#  Calico Games — Session Manager
#  File: session.py
#  Purpose: Stores the currently logged-in user.
#           Import this in any screen that needs user identity.
# =============================================================

# Holds dict: {"user_id", "role", "profile_id", "name"} or None
current_user = None


def set_user(user_data: dict):
    global current_user
    current_user = user_data


def clear():
    global current_user
    current_user = None


def is_logged_in() -> bool:
    return current_user is not None


def is_admin() -> bool:
    return current_user is not None and current_user.get("role") == "Admin"


def is_customer() -> bool:
    return current_user is not None and current_user.get("role") == "Customer"


def get_customer_id():
    """Returns Customer_ID (profile_id) if logged in as Customer, else None."""
    if is_customer():
        return current_user.get("profile_id")
    return None


def get_staff_id():
    """Returns Staff_ID (profile_id) if logged in as Admin, else None."""
    if is_admin():
        return current_user.get("profile_id")
    return None


def get_user_id():
    if current_user:
        return current_user.get("user_id")
    return None


def get_name() -> str:
    if current_user:
        return current_user.get("name", "User")
    return "Guest"
