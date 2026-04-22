# =============================================================
#  Calico Games — Backend Functions
#  File: calico_functions.py
#  Purpose: One function per screen action.
#           Each function validates → queries DB → returns result.
#           Import this in your Tkinter screen files.
# =============================================================

import hashlib
from datetime import date
from db_config import get_connection
from calico_validators import (
    validate_email, validate_password, validate_confirm_password,
    validate_name, validate_phone, validate_dob, validate_zip,
    validate_game_title, validate_price, validate_stock_quantity,
    validate_team_name, validate_booking_date
)


# ─────────────────────────────────────────────────────────────
#  HELPER: Hash passwords (never store plain text)
# ─────────────────────────────────────────────────────────────

def hash_password(plain_text: str) -> str:
    """SHA-256 hash. In a real app use bcrypt — this is sufficient for coursework."""
    return hashlib.sha256(plain_text.encode()).hexdigest()


# =============================================================
#  1. CUSTOMER REGISTRATION
#     Screen: Register / Sign Up
#     Inserts into: User_Account → Customer
# =============================================================

def register_customer(first_name, last_name, email, password, confirm_password,
                      dob, phone, street, city, state, zip_code):
    """
    Called when a new customer submits the registration form.

    Returns: (True, "Registration successful!") or (False, "error message")
    """

    # ── Step 1: Validate all fields ──────────────────────────
    checks = [
        (first_name,       lambda v: validate_name(v, "First name")),
        (last_name,        lambda v: validate_name(v, "Last name")),
        (email,            validate_email),
        (password,         validate_password),
        (dob,              validate_dob),
        (phone,            validate_phone),
        (zip_code,         validate_zip),
    ]
    for value, validator in checks:
        ok, msg = validator(value)
        if not ok:
            return False, msg

    ok, msg = validate_confirm_password(password, confirm_password)
    if not ok:
        return False, msg

    # ── Step 2: Insert into DB ───────────────────────────────
    conn = get_connection()
    if not conn:
        return False, "Cannot connect to the database. Please try again."

    try:
        cursor = conn.cursor()

        # Check if email already exists
        cursor.execute("SELECT User_ID FROM User_Account WHERE Email = %s", (email.strip(),))
        if cursor.fetchone():
            return False, "An account with this email already exists."

        # Insert User_Account first (parent table)
        cursor.execute("""
            INSERT INTO User_Account (Email, Password_Hash, Is_Active, Role)
            VALUES (%s, %s, 1, 'Customer')
        """, (email.strip(), hash_password(password)))

        user_id = cursor.lastrowid  # get the auto-generated User_ID

        # Insert Customer (child table)
        cursor.execute("""
            INSERT INTO Customer
                (First_Name, Last_Name, Date_OF_Birth, Street_Address, City,
                 State, Zip_Code, Phone_Number, Email_Address, Registration_Date,
                 Account_Status, User_ID)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, CURDATE(), 'Active', %s)
        """, (
            first_name.strip().title(),   # auto-capitalize first letter
            last_name.strip().title(),
            dob, street, city, state, zip_code, phone, email.strip(), user_id
        ))

        # Create an empty Cart for the new customer
        customer_id = cursor.lastrowid
        cursor.execute("""
            INSERT INTO Cart (Customer_ID) VALUES (%s)
        """, (customer_id,))

        conn.commit()
        return True, "Registration successful! You can now log in."

    except Exception as e:
        conn.rollback()
        print(f"[register_customer ERROR] {e}")
        return False, "Registration failed due to a server error. Please try again."
    finally:
        cursor.close()
        conn.close()


# =============================================================
#  2. LOGIN (Customer & Admin)
#     Screen: Login Screen
# =============================================================

def login_user(email, password):
    """
    Validates credentials and returns user info if correct.

    Returns:
        (True,  {"user_id": ..., "role": "Customer"/"Admin", "name": ...})
        (False, "error message")
    """
    ok, msg = validate_email(email)
    if not ok:
        return False, msg

    if not password:
        return False, "Password cannot be empty."

    conn = get_connection()
    if not conn:
        return False, "Cannot connect to the database."

    try:
        cursor = conn.cursor(dictionary=True)

        cursor.execute("""
            SELECT User_ID, Role, Is_Active
            FROM User_Account
            WHERE Email = %s AND Password_Hash = %s
        """, (email.strip(), hash_password(password)))

        user = cursor.fetchone()

        if not user:
            return False, "Incorrect email or password."

        if not user["Is_Active"]:
            return False, "This account has been deactivated. Please contact support."

        # Get name based on role
        if user["Role"] == "Customer":
            cursor.execute("""
                SELECT Customer_ID as profile_id, First_Name, Last_Name
                FROM Customer WHERE User_ID = %s
            """, (user["User_ID"],))
        else:
            cursor.execute("""
                SELECT Staff_ID as profile_id, First_Name, Last_Name
                FROM Staff WHERE User_ID = %s
            """, (user["User_ID"],))

        profile = cursor.fetchone()

        # Update Last_Login timestamp
        cursor.execute("""
            UPDATE User_Account SET Last_Login = NOW() WHERE User_ID = %s
        """, (user["User_ID"],))
        conn.commit()

        return True, {
            "user_id":    user["User_ID"],
            "role":       user["Role"],
            "profile_id": profile["profile_id"] if profile else None,
            "name":       f"{profile['First_Name']} {profile['Last_Name']}" if profile else "Unknown"
        }

    except Exception as e:
        print(f"[login_user ERROR] {e}")
        return False, "Login failed due to a server error."
    finally:
        cursor.close()
        conn.close()


# =============================================================
#  3. ADMIN CREATES NEW STAFF / ADMIN ACCOUNT
#     Screen: Admin → Manage Staff / Add Admin
#     Inserts into: User_Account → Staff
# =============================================================

def create_staff(first_name, last_name, email, password, dob,
                 phone, street, city, state, zip_code, hire_date=None):
    """
    Called by an admin to create a new staff (admin) account.

    Returns: (True, "Staff account created!") or (False, "error message")
    """
    checks = [
        (first_name, lambda v: validate_name(v, "First name")),
        (last_name,  lambda v: validate_name(v, "Last name")),
        (email,      validate_email),
        (password,   validate_password),
        (phone,      validate_phone),
        (zip_code,   validate_zip),
    ]
    for value, validator in checks:
        ok, msg = validator(value)
        if not ok:
            return False, msg

    conn = get_connection()
    if not conn:
        return False, "Cannot connect to the database."

    try:
        cursor = conn.cursor()

        cursor.execute("SELECT User_ID FROM User_Account WHERE Email = %s", (email.strip(),))
        if cursor.fetchone():
            return False, "An account with this email already exists."

        cursor.execute("""
            INSERT INTO User_Account (Email, Password_Hash, Is_Active, Role)
            VALUES (%s, %s, 1, 'Admin')
        """, (email.strip(), hash_password(password)))

        user_id = cursor.lastrowid

        actual_hire_date = hire_date if hire_date else date.today().isoformat()

        cursor.execute("""
            INSERT INTO Staff
                (First_Name, Last_Name, Date_OF_Birth, Street_Address, City,
                 State, Zip_Code, Phone_Number, Email_Address, Hire_Date, User_ID)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (
            first_name.strip().title(),
            last_name.strip().title(),
            dob, street, city, state, zip_code, phone,
            email.strip(), actual_hire_date, user_id
        ))

        conn.commit()
        return True, f"Staff account for {first_name} {last_name} created successfully."

    except Exception as e:
        conn.rollback()
        print(f"[create_staff ERROR] {e}")
        return False, "Failed to create staff account. Please try again."
    finally:
        cursor.close()
        conn.close()


# =============================================================
#  4. ADD NEW GAME
#     Screen: Admin → Add Game
#     Inserts into: Game → Inventory
# =============================================================

def add_game(title, genre_id, platform_id, release_date, age_rating,
             price, developer, publisher, description,
             initial_stock, reorder_level, staff_id):
    """
    Admin adds a new game. Automatically creates an Inventory record.

    Returns: (True, "Game added!") or (False, "error message")
    """
    ok, msg = validate_game_title(title)
    if not ok:
        return False, msg

    ok, msg = validate_price(str(price))
    if not ok:
        return False, msg

    ok, msg = validate_stock_quantity(str(initial_stock))
    if not ok:
        return False, msg

    conn = get_connection()
    if not conn:
        return False, "Cannot connect to the database."

    try:
        cursor = conn.cursor()

        # Insert into Game
        cursor.execute("""
            INSERT INTO Game
                (Title, Genre_ID, Platform_ID, Release_Date, Age_Rating,
                 Price, Developer, Publisher, Description)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (
            title.strip(), genre_id, platform_id, release_date,
            age_rating, float(price), developer, publisher, description
        ))

        game_id = cursor.lastrowid

        # Automatically create Inventory entry for the new game
        cursor.execute("""
            INSERT INTO Inventory
                (Stock_Quantity, Reorder_Level, Last_Restocked_Date, Staff_ID, Game_ID)
            VALUES (%s, %s, CURDATE(), %s, %s)
        """, (int(initial_stock), int(reorder_level), staff_id, game_id))

        conn.commit()
        return True, f'"{title}" has been added to the catalog with {initial_stock} units in stock.'

    except Exception as e:
        conn.rollback()
        print(f"[add_game ERROR] {e}")
        return False, "Failed to add game. Please check all fields and try again."
    finally:
        cursor.close()
        conn.close()


# =============================================================
#  5. GET ALL GAMES (for game listing screen)
#     Screen: Customer → Browse Games / Admin → Game List
# =============================================================

def get_all_games():
    """
    Returns a list of all games with genre and platform names.
    Used to populate the game browsing screen.
    """
    conn = get_connection()
    if not conn:
        return []

    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT g.Game_ID, g.Title, g.Price, g.Age_Rating, g.Developer,
                   g.Release_Date, g.Description,
                   gn.Name AS Genre, pl.Name AS Platform,
                   inv.Stock_Quantity
            FROM Game g
            JOIN Genre gn    ON g.Genre_ID    = gn.Genre_ID
            JOIN Platform pl ON g.Platform_ID = pl.Platform_ID
            LEFT JOIN Inventory inv ON g.Game_ID = inv.Game_ID
            ORDER BY g.Title ASC
        """)
        return cursor.fetchall()

    except Exception as e:
        print(f"[get_all_games ERROR] {e}")
        return []
    finally:
        cursor.close()
        conn.close()


# =============================================================
#  6. ADD TO CART
#     Screen: Customer → Game Detail → "Add to Cart"
#     Inserts into: Cart_Item
# =============================================================

def add_to_cart(customer_id, game_id, quantity=1):
    """
    Adds a game to the customer's cart.
    If the game is already in the cart, increases the quantity.

    Returns: (True, "Added to cart!") or (False, "error message")
    """
    conn = get_connection()
    if not conn:
        return False, "Cannot connect to the database."

    try:
        cursor = conn.cursor(dictionary=True)

        # Check stock availability
        cursor.execute("""
            SELECT Stock_Quantity FROM Inventory WHERE Game_ID = %s
        """, (game_id,))
        inv = cursor.fetchone()
        if not inv or inv["Stock_Quantity"] < quantity:
            return False, "Sorry, not enough stock available for this game."

        # Get or create the customer's cart
        cursor.execute("SELECT Cart_ID FROM Cart WHERE Customer_ID = %s", (customer_id,))
        cart = cursor.fetchone()

        if not cart:
            cursor.execute("INSERT INTO Cart (Customer_ID) VALUES (%s)", (customer_id,))
            cart_id = cursor.lastrowid
        else:
            cart_id = cart["Cart_ID"]

        # Check if item already exists in cart
        cursor.execute("""
            SELECT Cart_Item_ID, Quantity FROM Cart_Item
            WHERE Cart_ID = %s AND Game_ID = %s
        """, (cart_id, game_id))
        existing = cursor.fetchone()

        if existing:
            new_qty = existing["Quantity"] + quantity
            cursor.execute("""
                UPDATE Cart_Item SET Quantity = %s WHERE Cart_Item_ID = %s
            """, (new_qty, existing["Cart_Item_ID"]))
        else:
            cursor.execute("""
                INSERT INTO Cart_Item (Cart_ID, Game_ID, Quantity)
                VALUES (%s, %s, %s)
            """, (cart_id, game_id, quantity))

        conn.commit()
        return True, "Game added to cart!"

    except Exception as e:
        conn.rollback()
        print(f"[add_to_cart ERROR] {e}")
        return False, "Failed to add to cart. Please try again."
    finally:
        cursor.close()
        conn.close()


# =============================================================
#  7. VIEW CART
#     Screen: Customer → Cart
# =============================================================

def get_cart(customer_id):
    """
    Returns all items in the customer's cart with game info and subtotals.
    """
    conn = get_connection()
    if not conn:
        return []

    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT ci.Cart_Item_ID, g.Game_ID, g.Title, g.Price,
                   ci.Quantity,
                   (g.Price * ci.Quantity) AS Subtotal
            FROM Cart c
            JOIN Cart_Item ci ON c.Cart_ID    = ci.Cart_ID
            JOIN Game g       ON ci.Game_ID   = g.Game_ID
            WHERE c.Customer_ID = %s
        """, (customer_id,))
        return cursor.fetchall()

    except Exception as e:
        print(f"[get_cart ERROR] {e}")
        return []
    finally:
        cursor.close()
        conn.close()


def remove_from_cart(customer_id, cart_item_id):
    """Removes a single item from the customer's cart by Cart_Item_ID."""
    conn = get_connection()
    if not conn:
        return False, "Cannot connect to the database."
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            DELETE ci FROM Cart_Item ci
            JOIN Cart c ON ci.Cart_ID = c.Cart_ID
            WHERE ci.Cart_Item_ID = %s AND c.Customer_ID = %s
        """, (cart_item_id, customer_id))
        conn.commit()
        return True, "Item removed from cart."
    except Exception as e:
        conn.rollback()
        print(f"[remove_from_cart ERROR] {e}")
        return False, "Failed to remove item."
    finally:
        cursor.close()
        conn.close()


# =============================================================
#  8. CHECKOUT (Cart → Order → Transaction)
#     Screen: Customer → Cart → "Checkout"
#     Inserts into: Order_table, Order_Item, Transaction
#     Updates: Inventory (reduces stock)
# =============================================================

def checkout(customer_id, payment_method):
    """
    Converts the customer's cart into a completed order.

    Steps:
      1. Load cart items
      2. Verify stock for each item
      3. Create Order_table record
      4. Create Order_Item records
      5. Create Transaction record
      6. Reduce Inventory stock for each game
      7. Clear the cart

    payment_method options: 'Credit Card', 'Debit Card', 'PayPal', 'Gift Card'

    Returns: (True, order_id) or (False, "error message")
    """
    valid_methods = ['Credit Card', 'Debit Card', 'PayPal', 'Gift Card']
    if payment_method not in valid_methods:
        return False, f"Invalid payment method. Choose from: {', '.join(valid_methods)}"

    conn = get_connection()
    if not conn:
        return False, "Cannot connect to the database."

    try:
        cursor = conn.cursor(dictionary=True)

        # Load cart
        cursor.execute("""
            SELECT ci.Cart_Item_ID, ci.Game_ID, ci.Quantity,
                   g.Price, g.Title,
                   c.Cart_ID,
                   inv.Stock_Quantity
            FROM Cart c
            JOIN Cart_Item ci  ON c.Cart_ID  = ci.Cart_ID
            JOIN Game g        ON ci.Game_ID = g.Game_ID
            JOIN Inventory inv ON g.Game_ID  = inv.Game_ID
            WHERE c.Customer_ID = %s
        """, (customer_id,))
        items = cursor.fetchall()

        if not items:
            return False, "Your cart is empty. Add games before checking out."

        cart_id = items[0]["Cart_ID"]

        # Verify stock for each item before doing anything
        for item in items:
            if item["Stock_Quantity"] < item["Quantity"]:
                return False, (f'Not enough stock for "{item["Title"]}". '
                               f'Only {item["Stock_Quantity"]} left.')

        # Calculate total
        total = sum(item["Price"] * item["Quantity"] for item in items)

        # Create the Order
        cursor.execute("""
            INSERT INTO Order_table (Cart_ID, Total_Amount, Status, Customer_ID)
            VALUES (%s, %s, 'Confirmed', %s)
        """, (cart_id, round(total, 2), customer_id))
        order_id = cursor.lastrowid

        # Create Order_Items and reduce stock
        for item in items:
            cursor.execute("""
                INSERT INTO Order_Item (Order_ID, Game_ID, Quantity, Unit_Price)
                VALUES (%s, %s, %s, %s)
            """, (order_id, item["Game_ID"], item["Quantity"], item["Price"]))

            # Reduce inventory stock
            cursor.execute("""
                UPDATE Inventory
                SET Stock_Quantity = Stock_Quantity - %s,
                    Last_Restocked_Date = Last_Restocked_Date
                WHERE Game_ID = %s
            """, (item["Quantity"], item["Game_ID"]))

        # Create Transaction
        cursor.execute("""
            INSERT INTO Transaction (Order_ID, Amount, Payment_Method, Payment_Status)
            VALUES (%s, %s, %s, 'Completed')
        """, (order_id, round(total, 2), payment_method))

        # Clear cart items (keep Cart record, just delete items)
        cursor.execute("""
            DELETE FROM Cart_Item WHERE Cart_ID = %s
        """, (cart_id,))

        conn.commit()
        return True, order_id

    except Exception as e:
        conn.rollback()
        print(f"[checkout ERROR] {e}")
        return False, "Checkout failed due to a server error. Your card was not charged."
    finally:
        cursor.close()
        conn.close()


# =============================================================
#  9. ORDER HISTORY
#     Screen: Customer → My Orders
# =============================================================

def get_order_history(customer_id):
    """Returns all past orders for a customer, newest first."""
    conn = get_connection()
    if not conn:
        return []

    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT o.Order_ID, o.Order_Date, o.Total_Amount, o.Status,
                   t.Payment_Method, t.Payment_Status
            FROM Order_table o
            LEFT JOIN Transaction t ON o.Order_ID = t.Order_ID
            WHERE o.Customer_ID = %s
            ORDER BY o.Order_Date DESC
        """, (customer_id,))
        return cursor.fetchall()

    except Exception as e:
        print(f"[get_order_history ERROR] {e}")
        return []
    finally:
        cursor.close()
        conn.close()


def get_order_details(order_id):
    """Returns all items in a specific order."""
    conn = get_connection()
    if not conn:
        return []

    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT g.Title, oi.Quantity, oi.Unit_Price,
                   (oi.Quantity * oi.Unit_Price) AS Subtotal
            FROM Order_Item oi
            JOIN Game g ON oi.Game_ID = g.Game_ID
            WHERE oi.Order_ID = %s
        """, (order_id,))
        return cursor.fetchall()

    except Exception as e:
        print(f"[get_order_details ERROR] {e}")
        return []
    finally:
        cursor.close()
        conn.close()


# =============================================================
#  10. WISHLIST
#      Screen: Customer → Wishlist
# =============================================================

def add_to_wishlist(customer_id, game_id):
    """Adds a game to the customer's wishlist (no duplicates)."""
    conn = get_connection()
    if not conn:
        return False, "Cannot connect to the database."

    try:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT Wishlist_ID FROM Wishlist
            WHERE Customer_ID = %s AND Game_ID = %s
        """, (customer_id, game_id))
        if cursor.fetchone():
            return False, "This game is already in your wishlist."

        cursor.execute("""
            INSERT INTO Wishlist (Customer_ID, Game_ID, Date)
            VALUES (%s, %s, CURDATE())
        """, (customer_id, game_id))
        conn.commit()
        return True, "Added to wishlist!"

    except Exception as e:
        conn.rollback()
        print(f"[add_to_wishlist ERROR] {e}")
        return False, "Failed to add to wishlist."
    finally:
        cursor.close()
        conn.close()


def remove_from_wishlist(customer_id, game_id):
    """Removes a game from the customer's wishlist."""
    conn = get_connection()
    if not conn:
        return False, "Cannot connect to the database."

    try:
        cursor = conn.cursor()
        cursor.execute("""
            DELETE FROM Wishlist WHERE Customer_ID = %s AND Game_ID = %s
        """, (customer_id, game_id))
        conn.commit()
        return True, "Removed from wishlist."

    except Exception as e:
        conn.rollback()
        print(f"[remove_from_wishlist ERROR] {e}")
        return False, "Failed to remove from wishlist."
    finally:
        cursor.close()
        conn.close()


def get_wishlist(customer_id):
    """Returns all wishlist games for a customer."""
    conn = get_connection()
    if not conn:
        return []

    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT g.Game_ID, g.Title, g.Price, gn.Name AS Genre,
                   pl.Name AS Platform, w.Date AS Added_Date
            FROM Wishlist w
            JOIN Game g     ON w.Game_ID    = g.Game_ID
            JOIN Genre gn   ON g.Genre_ID   = gn.Genre_ID
            JOIN Platform pl ON g.Platform_ID = pl.Platform_ID
            WHERE w.Customer_ID = %s
            ORDER BY w.Date DESC
        """, (customer_id,))
        return cursor.fetchall()

    except Exception as e:
        print(f"[get_wishlist ERROR] {e}")
        return []
    finally:
        cursor.close()
        conn.close()


# =============================================================
#  11. TABLE BOOKING
#      Screen: Customer → Book a Table
#      Inserts into: Table_Booking
# =============================================================

def book_table(customer_id, team_name, booking_date, booking_type_id, fee):
    """
    Customer books a table for a tournament/event.
    Status starts as 'Pending' — admin must approve it.

    Returns: (True, "Booking submitted!") or (False, "error message")
    """
    ok, msg = validate_team_name(team_name)
    if not ok:
        return False, msg

    ok, msg = validate_booking_date(booking_date)
    if not ok:
        return False, msg

    conn = get_connection()
    if not conn:
        return False, "Cannot connect to the database."

    try:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO Table_Booking
                (Team_Name, Booking_Date, Fee, Status, Booking_Type_ID, Customer_ID)
            VALUES (%s, %s, %s, 'Pending', %s, %s)
        """, (team_name.strip(), booking_date, float(fee), booking_type_id, customer_id))
        conn.commit()
        return True, "Table booking submitted! Awaiting admin approval."

    except Exception as e:
        conn.rollback()
        print(f"[book_table ERROR] {e}")
        return False, "Booking failed. Please try again."
    finally:
        cursor.close()
        conn.close()


def approve_booking(booking_id, staff_id):
    """Admin approves a pending table booking."""
    conn = get_connection()
    if not conn:
        return False, "Cannot connect to the database."

    try:
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE Table_Booking
            SET Status = 'Approved', Approved_By = %s
            WHERE Booking_ID = %s AND Status = 'Pending'
        """, (staff_id, booking_id))
        conn.commit()
        return True, "Booking approved."

    except Exception as e:
        conn.rollback()
        print(f"[approve_booking ERROR] {e}")
        return False, "Failed to approve booking."
    finally:
        cursor.close()
        conn.close()


def get_bookings_for_admin():
    """Returns all bookings (admin view) — newest first."""
    conn = get_connection()
    if not conn:
        return []

    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT tb.Booking_ID, tb.Team_Name, tb.Booking_Date, tb.Fee,
                   tb.Status, bt.Type_Name AS Booking_Type,
                   c.First_Name, c.Last_Name, c.Email_Address
            FROM Table_Booking tb
            JOIN Booking_Type bt ON tb.Booking_Type_ID = bt.Booking_Type_ID
            JOIN Customer c      ON tb.Customer_ID     = c.Customer_ID
            ORDER BY tb.Booking_Date DESC
        """)
        return cursor.fetchall()

    except Exception as e:
        print(f"[get_bookings_for_admin ERROR] {e}")
        return []
    finally:
        cursor.close()
        conn.close()


# =============================================================
#  12. INVENTORY MANAGEMENT
#      Screen: Admin → Inventory
# =============================================================

def update_inventory(game_id, new_stock, staff_id):
    """Admin restocks a game."""
    ok, msg = validate_stock_quantity(str(new_stock))
    if not ok:
        return False, msg

    conn = get_connection()
    if not conn:
        return False, "Cannot connect to the database."

    try:
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE Inventory
            SET Stock_Quantity = %s,
                Last_Restocked_Date = CURDATE(),
                Staff_ID = %s
            WHERE Game_ID = %s
        """, (int(new_stock), staff_id, game_id))
        conn.commit()
        return True, "Inventory updated successfully."

    except Exception as e:
        conn.rollback()
        print(f"[update_inventory ERROR] {e}")
        return False, "Failed to update inventory."
    finally:
        cursor.close()
        conn.close()


def get_low_stock_games(threshold=10):
    """Returns games where stock is at or below the reorder level — for admin alerts."""
    conn = get_connection()
    if not conn:
        return []

    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT g.Game_ID, g.Title, inv.Stock_Quantity, inv.Reorder_Level
            FROM Inventory inv
            JOIN Game g ON inv.Game_ID = g.Game_ID
            WHERE inv.Stock_Quantity <= inv.Reorder_Level
            ORDER BY inv.Stock_Quantity ASC
        """)
        return cursor.fetchall()

    except Exception as e:
        print(f"[get_low_stock_games ERROR] {e}")
        return []
    finally:
        cursor.close()
        conn.close()


# =============================================================
#  13. ADMIN — MANAGE CUSTOMERS
#      Screen: Admin → View Customers
# =============================================================

def get_all_customers():
    """Returns all customers for the admin customer list screen."""
    conn = get_connection()
    if not conn:
        return []

    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT c.Customer_ID, c.First_Name, c.Last_Name,
                   c.Email_Address, c.Phone_Number, c.Account_Status,
                   c.Registration_Date, ua.Last_Login
            FROM Customer c
            JOIN User_Account ua ON c.User_ID = ua.User_ID
            ORDER BY c.Registration_Date DESC
        """)
        return cursor.fetchall()

    except Exception as e:
        print(f"[get_all_customers ERROR] {e}")
        return []
    finally:
        cursor.close()
        conn.close()


def update_customer_status(customer_id, new_status):
    """
    Admin suspends or reactivates a customer.
    new_status: 'Active', 'Inactive', or 'Suspended'
    """
    valid = ['Active', 'Inactive', 'Suspended']
    if new_status not in valid:
        return False, "Invalid status."

    conn = get_connection()
    if not conn:
        return False, "Cannot connect to the database."

    try:
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE Customer SET Account_Status = %s WHERE Customer_ID = %s
        """, (new_status, customer_id))

        # If suspending, also deactivate the login account
        if new_status == 'Suspended':
            cursor.execute("""
                UPDATE User_Account ua
                JOIN Customer c ON ua.User_ID = c.User_ID
                SET ua.Is_Active = 0
                WHERE c.Customer_ID = %s
            """, (customer_id,))
        elif new_status == 'Active':
            cursor.execute("""
                UPDATE User_Account ua
                JOIN Customer c ON ua.User_ID = c.User_ID
                SET ua.Is_Active = 1
                WHERE c.Customer_ID = %s
            """, (customer_id,))

        conn.commit()
        return True, f"Customer status updated to {new_status}."

    except Exception as e:
        conn.rollback()
        print(f"[update_customer_status ERROR] {e}")
        return False, "Failed to update customer status."
    finally:
        cursor.close()
        conn.close()


# =============================================================
#  14. FINANCIAL REPORTS
#      Screen: Admin → Financial Reports
# =============================================================

def get_financial_reports(report_type=None):
    """
    Returns financial reports. Optionally filter by type.
    report_type: 'Monthly', 'Quarterly', 'Annual', or None (all)
    """
    conn = get_connection()
    if not conn:
        return []

    try:
        cursor = conn.cursor(dictionary=True)

        if report_type:
            cursor.execute("""
                SELECT fr.Report_ID, fr.Report_Type, fr.Start_Date, fr.End_Date,
                       fr.Total_Revenue, fr.Total_Expense, fr.Net_Profit,
                       s.First_Name, s.Last_Name
                FROM Financial_Report fr
                JOIN Staff s ON fr.Staff_ID = s.Staff_ID
                WHERE fr.Report_Type = %s
                ORDER BY fr.Start_Date DESC
            """, (report_type,))
        else:
            cursor.execute("""
                SELECT fr.Report_ID, fr.Report_Type, fr.Start_Date, fr.End_Date,
                       fr.Total_Revenue, fr.Total_Expense, fr.Net_Profit,
                       s.First_Name, s.Last_Name
                FROM Financial_Report fr
                JOIN Staff s ON fr.Staff_ID = s.Staff_ID
                ORDER BY fr.Start_Date DESC
            """)
        return cursor.fetchall()

    except Exception as e:
        print(f"[get_financial_reports ERROR] {e}")
        return []
    finally:
        cursor.close()
        conn.close()


# =============================================================
#  15. DROPDOWN HELPERS
#      Used to populate combo boxes in Tkinter forms
# =============================================================

def get_genres():
    """Returns all genres — use to fill Genre dropdown when adding a game."""
    conn = get_connection()
    if not conn:
        return []
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT Genre_ID, Name FROM Genre ORDER BY Name")
        return cursor.fetchall()
    except Exception as e:
        print(f"[get_genres ERROR] {e}")
        return []
    finally:
        cursor.close()
        conn.close()


def get_platforms():
    """Returns all platforms — use to fill Platform dropdown when adding a game."""
    conn = get_connection()
    if not conn:
        return []
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT Platform_ID, Name FROM Platform ORDER BY Name")
        return cursor.fetchall()
    except Exception as e:
        print(f"[get_platforms ERROR] {e}")
        return []
    finally:
        cursor.close()
        conn.close()


def get_booking_types():
    """Returns all booking types — use to fill Booking Type dropdown."""
    conn = get_connection()
    if not conn:
        return []
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT Booking_Type_ID, Type_Name, Description FROM Booking_Type")
        return cursor.fetchall()
    except Exception as e:
        print(f"[get_booking_types ERROR] {e}")
        return []
    finally:
        cursor.close()
        conn.close()


# =============================================================
#  ADDED: Admin Orders — formatted for orders_page.py
# =============================================================

def get_admin_orders(limit=50):
    """
    Returns order data formatted for the admin OrdersPageScreen.
    Format per item: {item, cust_id, name, quantity, price}
    """
    conn = get_connection()
    if not conn:
        return []

    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT
                oi.Order_Item_ID,
                g.Title          AS item,
                c.Customer_ID    AS cust_id,
                CONCAT(c.First_Name,' ',c.Last_Name) AS name,
                oi.Quantity      AS quantity,
                oi.Unit_Price    AS price,
                o.Order_Date,
                o.Status
            FROM Order_Item oi
            JOIN Order_table o ON oi.Order_ID  = o.Order_ID
            JOIN Game g        ON oi.Game_ID   = g.Game_ID
            JOIN Customer c    ON o.Customer_ID = c.Customer_ID
            ORDER BY o.Order_Date DESC
            LIMIT %s
        """, (limit,))
        rows = cursor.fetchall()
        # Format price as string with $ for the screen
        for row in rows:
            row["price"] = f'${float(row["price"]):.2f}'
        return rows

    except Exception as e:
        print(f"[get_admin_orders ERROR] {e}")
        return []
    finally:
        cursor.close()
        conn.close()