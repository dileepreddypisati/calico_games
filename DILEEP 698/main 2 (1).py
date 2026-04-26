# =============================================================
#  Calico Games — Main App
#  Updated: add_game screen, logout on account icon
# =============================================================

import tkinter as tk
import importlib.util
from pathlib import Path

from utils import WIN_W, WIN_H, MIN_W, MIN_H, BG, _ensure_lakki, enable_windows_dpi_awareness, LF
import session
from calico_popup import calico_popup
from calico_functions import (
    get_all_games, get_cart, get_wishlist,
    add_to_wishlist, remove_from_wishlist, remove_from_cart,
    get_admin_orders, get_bookings_for_admin, get_low_stock_games,
)

from opening_page             import OpeningPage
from calico_customer_register import CustomerRegisterScreen
from calico_admin_register    import AdminRegisterScreen
from calico_customer_login    import CustomerLoginScreen
from calico_admin_login       import AdminLoginScreen
from customer_landing_page    import CustomerLandingScreen
from calico_checkout          import CheckoutScreen
from cart_view_page           import CartViewPage
from browse_games_page        import BrowseGamesPage
from inventory_window_page    import InventoryWindowPage
from league_bookings_page     import LeagueBookingsPage
from orders_page              import OrdersPageScreen
from sales_report_page        import SalesReportPage
from team_register_page       import TeamRegisterScreen
from weekly_sales_report_page import WeeklySalesReportPage
from wishlist_page            import WishlistPage
from add_game_page            import AddGamePage

try:
    from admin_landing_page import AdminLandingScreen
except ImportError:
    class AdminLandingScreen:
        def __init__(self, *a, **kw): pass
        canvas = None

HERE        = Path(__file__).resolve().parent
_book_path  = HERE / "final screen book table.py"
_spec       = importlib.util.spec_from_file_location("calico_book_table", _book_path)
_mod        = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_mod)
BookTableScreen = _mod.BookTableScreen


class CalicoGamesApp:
    def __init__(self):
        enable_windows_dpi_awareness()
        self.root = tk.Tk()
        self.root.title("Calico Games")
        self.root.geometry(f"{WIN_W}x{WIN_H}")
        self.root.minsize(MIN_W, MIN_H)
        self.root.resizable(True, True)
        self.root.configure(bg=BG)
        _ensure_lakki()
        self.container = tk.Frame(self.root, bg=BG)
        self.container.pack(side="top", fill="both", expand=True)
        self._account_menu  = None
        self._wish_id_cache = None   # cached set of Game_IDs in wishlist
        self._build_screens()
        self.current_screen = None
        self.show("opening")

    # ──────────────────────────────────────────────────────────
    #  Logout / Account popup
    # ──────────────────────────────────────────────────────────

    def _hide_account_dropdown(self):
        if self._account_menu and self._account_menu.winfo_exists():
            self._account_menu.destroy()
        self._account_menu = None

    def _logout_from_dropdown(self):
        self._hide_account_dropdown()
        self._wish_id_cache = None
        session.clear()
        self.show("opening")

    def _show_account_dropdown(self):
        if self._account_menu and self._account_menu.winfo_exists():
            self._hide_account_dropdown()
            return

        menu = tk.Toplevel(self.root)
        menu.withdraw()
        menu.overrideredirect(True)
        menu.configure(bg="#8e6a2f")
        menu.transient(self.root)

        w, h = 180, 74
        self.root.update_idletasks()
        account_center_x = self.root.winfo_rootx() + self.root.winfo_width() - 44
        x = int(account_center_x - (w / 2))
        y = self.root.winfo_rooty() + 118
        menu.geometry(f"{w}x{h}+{x}+{y}")

        shell = tk.Frame(menu, bg="#8e6a2f", padx=2, pady=2)
        shell.pack(fill="both", expand=True)
        panel = tk.Frame(shell, bg="#183155")
        panel.pack(fill="both", expand=True)

        tk.Label(
            panel,
            text=session.get_name(),
            bg="#183155",
            fg="#9be9ff",
            font=LF(9, bold=True),
            anchor="w",
        ).pack(fill="x", padx=12, pady=(8, 2))

        tk.Button(
            panel,
            text="Logout",
            command=self._logout_from_dropdown,
            bg="#183155",
            fg="#f8c059",
            relief="flat",
            bd=0,
            activebackground="#24497d",
            activeforeground="#f8c059",
            anchor="w",
            cursor="hand2",
            font=LF(10, bold=True),
        ).pack(fill="x", padx=10, pady=(0, 8), ipady=4)

        menu.bind("<FocusOut>", lambda e: self._hide_account_dropdown())
        menu.deiconify()
        menu.focus_force()
        self._account_menu = menu

    # ──────────────────────────────────────────────────────────
    #  Screen construction
    # ──────────────────────────────────────────────────────────

    def _build_screens(self):
        weekly = WeeklySalesReportPage(
            self.container,
            on_show_home=lambda: self.show("admin_home"),
            on_show_orders=lambda: self.show("orders"),
        )
        wishlist_screen = WishlistPage(
            self.container,
            on_show_home=lambda: self.show("customer_home"),
            on_show_browse_games=lambda: self.show("browse_games"),
            on_show_book_table=lambda: self.show("book_table"),
            on_show_cart=lambda: self.show("cart"),
            on_show_account=lambda: self._show_account_dropdown(),
            on_remove_item=self._db_remove_from_wishlist,
            on_move_to_cart=self._move_wishlist_to_cart,
        )

        self.screens = {
            "opening": OpeningPage(
                self.container,
                on_customer_login=lambda: self.show("customer_login"),
                on_admin_login=lambda: self.show("admin_login"),
            ),
            # ── Auth ───────────────────────────────────────────
            "customer_login": CustomerLoginScreen(
                self.container,
                navigate_to_register=lambda: self.show("customer_register"),
                navigate_to_home=lambda: self._after_customer_login(),
                navigate_to_opening=lambda: self.show("opening"),
            ),
            "customer_register": CustomerRegisterScreen(
                self.container,
                navigate_to_login=lambda: self.show("customer_login"),
                navigate_to_home=lambda: self.show("customer_login"),
                navigate_to_opening=lambda: self.show("opening"),
            ),
            "admin_login": AdminLoginScreen(
                self.container,
                navigate_to_register=lambda: self.show("admin_register"),
                navigate_to_home=lambda: self._after_admin_login(),
                navigate_to_opening=lambda: self.show("opening"),
            ),
            "admin_register": AdminRegisterScreen(
                self.container,
                navigate_to_login=lambda: self.show("admin_login"),
                navigate_to_home=lambda: self.show("admin_login"),
                navigate_to_opening=lambda: self.show("opening"),
            ),
            # ── Customer ───────────────────────────────────────
            "customer_home": CustomerLandingScreen(
                self.container,
                on_show_home=lambda: self.show("customer_home"),
                on_show_checkout=lambda: self.show("checkout"),
                on_show_book_table=lambda: self.show("book_table"),
                on_show_cart=lambda: self.show("cart"),
                on_show_browse_games=lambda: self.show("browse_games"),
                on_show_wish=lambda: self.show("wishlist"),
                on_show_account=lambda: self._show_account_dropdown(),
            ),
            "browse_games": BrowseGamesPage(
                self.container,
                on_show_home=lambda: self.show("customer_home"),
                on_show_checkout=lambda: self.show("checkout"),
                on_show_book_table=lambda: self.show("book_table"),
                on_show_cart=lambda: self.show("cart"),
                on_show_wish=lambda: self.show("wishlist"),
                on_toggle_wishlist=self._db_toggle_wishlist,
                is_in_wishlist=self._is_in_wishlist,
            ),
            "cart": CartViewPage(
                self.container,
                on_show_home=lambda: self.show("customer_home"),
                on_show_browse_games=lambda: self.show("browse_games"),
                on_show_checkout=lambda: self.show("checkout"),
                on_show_book_table=lambda: self.show("book_table"),
                on_show_cart=lambda: self.show("cart"),
                on_show_account=lambda: self._show_account_dropdown(),
                on_show_wish=lambda: self.show("wishlist"),
                on_remove_item=self._db_remove_from_cart,
            ),
            "checkout": CheckoutScreen(
                self.container,
                on_show_home=lambda: self.show("customer_home"),
                on_show_browse_games=lambda: self.show("browse_games"),
                on_show_book_table=lambda: self.show("book_table"),
                on_show_cart=lambda: self.show("cart"),
                on_finish_purchase=lambda: self.show("customer_home"),
                on_show_account=lambda: self._show_account_dropdown(),
                on_show_wish=lambda: self.show("wishlist"),
            ),
            "book_table": BookTableScreen(
                self.container,
                on_show_home=lambda: self.show("customer_home"),
                on_show_browse_games=lambda: self.show("browse_games"),
                on_show_book_table=lambda: self.show("book_table"),
                on_show_cart=lambda: self.show("cart"),
                on_show_team=lambda: self.show("team_register"),
                on_show_wish=lambda: self.show("wishlist"),
            ),
            "team_register": TeamRegisterScreen(
                self.container,
                on_show_checkout=lambda: self.show("customer_home"),
                on_show_browse_games=lambda: self.show("browse_games"),
                on_show_book_table=lambda: self.show("book_table"),
                on_show_team=lambda: self.show("team_register"),
                on_show_cart=lambda: self.show("cart"),
                on_show_account=lambda: self._show_account_dropdown(),
                on_show_wish=lambda: self.show("wishlist"),
            ),
            "wishlist": wishlist_screen,
            # ── Admin ──────────────────────────────────────────
            "admin_home": AdminLandingScreen(
                self.container,
                on_show_checkout=lambda: self.show("admin_home"),
                on_show_inventory=lambda: self.show("inventory"),
                on_show_league_bookings=lambda: self.show("league_bookings"),
                on_show_sales_report=lambda: self.show("sales_report"),
                on_show_orders=lambda: self.show("orders"),
            ),
            "inventory": InventoryWindowPage(
                self.container,
                on_show_home=lambda: self.show("admin_home"),
                on_show_league_bookings=lambda: self.show("league_bookings"),
            ),
            "league_bookings": LeagueBookingsPage(
                self.container,
                on_show_checkout=lambda: self.show("admin_home"),
                on_show_home=lambda: self.show("admin_home"),
            ),
            "orders": OrdersPageScreen(
                self.container,
                on_show_checkout=lambda: self.show("admin_home"),
            ),
            "sales_report": SalesReportPage(
                self.container,
                on_show_checkout=lambda: self.show("admin_home"),
                on_show_weekly_report=lambda rt="weekly": (
                    weekly.set_report_type(rt),
                    weekly.set_date_range(
                        self.screens["sales_report"].from_date,
                        self.screens["sales_report"].to_date),
                    self.show("weekly_report")),
            ),
            "weekly_report": weekly,
            # ── Add Game ───────────────────────────────────────
            "add_game": AddGamePage(
                self.container,
                on_show_home=lambda: self.show("admin_home"),
            ),
        }

        for s in self.screens.values():
            if hasattr(s, "canvas") and s.canvas:
                s.canvas.pack_forget()

    # ──────────────────────────────────────────────────────────
    #  Post-login
    # ──────────────────────────────────────────────────────────

    def _after_customer_login(self):
        self._wish_id_cache = None   # fresh session — clear stale cache
        self._load_cart()
        self._load_wishlist()
        self.show("customer_home")

    def _after_admin_login(self):
        self._load_orders()
        self._load_bookings()
        self._load_inventory()
        self.show("admin_home")

    # ──────────────────────────────────────────────────────────
    #  DB loaders
    # ──────────────────────────────────────────────────────────

    def _load_browse_games(self):
        b = self.screens.get("browse_games")
        if not b: return
        # Only hit DB if not yet loaded this session — uses background thread
        if not b._games_loaded:
            b.start_background_load()

    def _load_cart(self):
        cid = session.get_customer_id()
        if not cid: return
        items = get_cart(cid)
        c = self.screens.get("cart")
        if c and hasattr(c,"set_cart_items"): c.set_cart_items(items)

    def _load_wishlist(self):
        cid = session.get_customer_id()
        if not cid: return
        items = get_wishlist(cid)
        display = [{"name":i["Title"],"price":f'${float(i["Price"]):.2f}',
                    "Game_ID":i["Game_ID"]} for i in items]
        ws = self.screens.get("wishlist")
        if ws: ws.set_items(display)

    def _load_orders(self):
        s = self.screens.get("orders")
        if s: s.set_orders(get_admin_orders())

    def _load_bookings(self):
        raw = get_bookings_for_admin()
        s   = self.screens.get("league_bookings")
        if s:
            display = [{"team_name":b.get("Team_Name",""),
                        "participants":"—",
                        "type":(b.get("Booking_Type") or "").upper(),
                        "status":b.get("Status","Pending"),
                        "booking_id":b.get("Booking_ID")} for b in raw[:4]]
            s.set_bookings(display)

    def _load_inventory(self):
        games = get_all_games()
        inv = self.screens.get("inventory")
        if inv and games and hasattr(inv,"set_games"): inv.set_games(games)
        low = get_low_stock_games()
        if low:
            names = "\n".join(f'{g["Title"]} — {g["Stock_Quantity"]} left' for g in low)
            from tkinter import messagebox
            messagebox.showwarning("Low Stock",f"Needs restocking:\n\n{names}",parent=self.root)

    # ──────────────────────────────────────────────────────────
    #  Wishlist helpers
    # ──────────────────────────────────────────────────────────

    def _db_toggle_wishlist(self, game):
        cid = session.get_customer_id()
        if not cid: return False
        gid = game.get("Game_ID") or game.get("game_id")
        if not gid: return False
        current = get_wishlist(cid)
        if any(i["Game_ID"]==gid for i in current):
            remove_from_wishlist(cid, gid)
            self._wish_id_cache = None
            return False
        else:
            add_to_wishlist(cid, gid)
            self._wish_id_cache = None
            return True

    def _is_in_wishlist(self, game) -> bool:
        cid = session.get_customer_id()
        if not cid: return False
        gid = game.get("Game_ID") or game.get("game_id")
        if not gid: return False
        if self._wish_id_cache is None:
            self._wish_id_cache = {i["Game_ID"] for i in (get_wishlist(cid) or [])}
        return gid in self._wish_id_cache

    def _db_remove_from_cart(self, item):
        cid = session.get_customer_id()
        if cid:
            cart_item_id = item.get("Cart_Item_ID")
            if cart_item_id:
                remove_from_cart(cid, cart_item_id)

    def _db_remove_from_wishlist(self, game):
        cid = session.get_customer_id()
        if cid:
            gid = game.get("Game_ID") or game.get("game_id")
            if gid: remove_from_wishlist(cid, gid)
        self._wish_id_cache = None
        self._load_wishlist()

    def _move_wishlist_to_cart(self, game):
        cid = session.get_customer_id()
        if cid:
            gid = game.get("Game_ID") or game.get("game_id")
            if gid:
                from calico_functions import add_to_cart
                add_to_cart(cid,gid,1)
        self._db_remove_from_wishlist(game)
        self._load_cart()
        self.show("cart")

    # ──────────────────────────────────────────────────────────
    #  Navigation
    # ──────────────────────────────────────────────────────────

    def show(self, name):
        if self.current_screen and hasattr(self.current_screen,"canvas"):
            self.current_screen.canvas.pack_forget()

        # Load data before showing certain screens
        if name == "cart":              self._load_cart()
        elif name == "wishlist":        self._load_wishlist()
        elif name == "browse_games":    self._load_browse_games()
        elif name == "orders":          self._load_orders()
        elif name == "league_bookings": self._load_bookings()
        elif name == "inventory":       self._load_inventory()
        elif name == "add_game":
            # Reload Genre/Platform dropdowns each time
            s = self.screens.get("add_game")
            if s: s.load_dropdowns()

        screen = self.screens[name]
        if hasattr(screen,"canvas") and screen.canvas:
            screen.canvas.pack(fill="both", expand=True)
            self.root.update_idletasks()
            w = screen.canvas.winfo_width()
            h = screen.canvas.winfo_height()
            if w>1 and h>1: screen._redraw(w,h)
        self.current_screen = screen

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    CalicoGamesApp().run()