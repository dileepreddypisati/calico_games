import tkinter as tk
import importlib.util
from pathlib import Path
from utils import WIN_W, WIN_H, MIN_W, MIN_H, BG, TITLE_CLR, _ensure_lakki, enable_windows_dpi_awareness

from calico_customer_register import CustomerRegisterScreen
from calico_admin_register import AdminRegisterScreen
from calico_customer_login import CustomerLoginScreen
from calico_admin_login import AdminLoginScreen
from customer_landing_page import CustomerLandingScreen
from admin_landing_page import AdminLandingScreen
from calico_checkout import CheckoutScreen
from cart_view_page import CartViewPage
from browse_games_page import BrowseGamesPage
from inventory_window_page import InventoryWindowPage
from league_bookings_page import LeagueBookingsPage
from orders_page import OrdersPageScreen
from sales_report_page import SalesReportPage
from team_register_page import TeamRegisterScreen
from weekly_sales_report_page import WeeklySalesReportPage
from wishlist_page import WishlistPage

HERE = Path(__file__).resolve().parent
BOOK_TABLE_PATH = HERE / "final screen book table.py"
_book_spec = importlib.util.spec_from_file_location("calico_book_table", BOOK_TABLE_PATH)
_book_module = importlib.util.module_from_spec(_book_spec)
_book_spec.loader.exec_module(_book_module)
BookTableScreen = _book_module.BookTableScreen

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
        self.wishlist_items = []
        self.container = tk.Frame(self.root, bg=BG)
        self.container.pack(side='top', fill='both', expand=True)
        self._build_screens()
        self.current_screen = None
        self.show('customer_login')

    def _build_screens(self):
        weekly_report_screen = WeeklySalesReportPage(self.container, on_show_home=lambda: self.show('admin_home'), on_show_orders=lambda: self.show('orders'))
        wishlist_screen = WishlistPage(
            self.container,
            on_show_home=lambda: self.show('customer_home'),
            on_show_browse_games=lambda: self.show('browse_games'),
            on_show_book_table=lambda: self.show('book_table'),
            on_show_cart=lambda: self.show('cart'),
            on_show_account=lambda: self.show('customer_home'),
            on_remove_item=self.remove_from_wishlist,
            on_move_to_cart=self.move_wishlist_item_to_cart,
        )
        self.screens = {
            'customer_login': CustomerLoginScreen(self.container, navigate_to_register=lambda: self.show('customer_register'), navigate_to_home=lambda: self.show('customer_home')),
            'customer_register': CustomerRegisterScreen(self.container, navigate_to_login=lambda: self.show('customer_login'), navigate_to_home=lambda: self.show('customer_home')),
            'admin_login': AdminLoginScreen(self.container, navigate_to_register=lambda: self.show('admin_register'), navigate_to_home=lambda: self.show('admin_home')),
            'admin_register': AdminRegisterScreen(self.container, navigate_to_login=lambda: self.show('admin_login'), navigate_to_home=lambda: self.show('admin_home')),
            'customer_home': CustomerLandingScreen(self.container, on_show_home=lambda: self.show('customer_home'), on_show_checkout=lambda: self.show('checkout'), on_show_book_table=lambda: self.show('book_table'), on_show_cart=lambda: self.show('cart'), on_show_browse_games=lambda: self.show('browse_games'), on_show_wish=lambda: self.show('wishlist')),
            'admin_home': AdminLandingScreen(self.container, on_show_checkout=lambda: self.show('admin_home'), on_show_inventory=lambda: self.show('inventory'), on_show_league_bookings=lambda: self.show('league_bookings'), on_show_sales_report=lambda: self.show('sales_report'), on_show_orders=lambda: self.show('orders')),
            'checkout': CheckoutScreen(self.container, on_show_home=lambda: self.show('customer_home'), on_show_browse_games=lambda: self.show('browse_games'), on_show_book_table=lambda: self.show('book_table'), on_show_cart=lambda: self.show('cart'), on_finish_purchase=lambda: self.show('book_table'), on_show_account=lambda: self.show('admin_home'), on_show_wish=lambda: self.show('wishlist')),
            'browse_games': BrowseGamesPage(self.container, on_show_home=lambda: self.show('customer_home'), on_show_checkout=lambda: self.show('checkout'), on_show_book_table=lambda: self.show('book_table'), on_show_cart=lambda: self.show('cart'), on_show_wish=lambda: self.show('wishlist'), on_toggle_wishlist=self.toggle_wishlist_item, is_in_wishlist=self.is_in_wishlist),
            'inventory': InventoryWindowPage(self.container, on_show_home=lambda: self.show('admin_home'), on_show_league_bookings=lambda: self.show('league_bookings')),
            'cart': CartViewPage(self.container, on_show_home=lambda: self.show('customer_home'), on_show_browse_games=lambda: self.show('browse_games'), on_show_checkout=lambda: self.show('checkout'), on_show_book_table=lambda: self.show('book_table'), on_show_cart=lambda: self.show('cart'), on_show_account=lambda: self.show('admin_home'), on_show_wish=lambda: self.show('wishlist')),
            'book_table': BookTableScreen(self.container, on_show_home=lambda: self.show('customer_home'), on_show_browse_games=lambda: self.show('browse_games'), on_show_book_table=lambda: self.show('book_table'), on_show_cart=lambda: self.show('cart'), on_show_team=lambda: self.show('team_register'), on_show_wish=lambda: self.show('wishlist')),
            'league_bookings': LeagueBookingsPage(self.container, on_show_checkout=lambda: self.show('admin_home')),
            'sales_report': SalesReportPage(self.container, on_show_checkout=lambda: self.show('admin_home'), on_show_weekly_report=lambda report_type='weekly': (weekly_report_screen.set_report_type(report_type), weekly_report_screen.set_date_range(self.screens['sales_report'].from_date, self.screens['sales_report'].to_date), self.show('weekly_report'))),
            'weekly_report': weekly_report_screen,
            'team_register': TeamRegisterScreen(self.container, on_show_checkout=lambda: self.show('customer_home'), on_show_browse_games=lambda: self.show('browse_games'), on_show_book_table=lambda: self.show('book_table'), on_show_team=lambda: self.show('team_register'), on_show_cart=lambda: self.show('cart'), on_show_account=lambda: self.show('customer_home'), on_show_wish=lambda: self.show('wishlist')),
            'orders': OrdersPageScreen(self.container, on_show_checkout=lambda: self.show('admin_home')),
            'wishlist': wishlist_screen,
        }
        for s in self.screens.values():
            s.canvas.pack_forget()

    def is_in_wishlist(self, game):
        name = game.get('name')
        return any(item.get('name') == name for item in self.wishlist_items)

    def toggle_wishlist_item(self, game):
        name = game.get('name')
        existing = next((item for item in self.wishlist_items if item.get('name') == name), None)
        if existing:
            self.wishlist_items = [item for item in self.wishlist_items if item.get('name') != name]
            added = False
        else:
            self.wishlist_items.append({"name": game.get("name", ""), "price": game.get("price", "")})
            added = True
        self._refresh_wishlist_screen()
        return added

    def remove_from_wishlist(self, game):
        name = game.get('name')
        self.wishlist_items = [item for item in self.wishlist_items if item.get('name') != name]
        self._refresh_wishlist_screen()

    def move_wishlist_item_to_cart(self, game):
        self.remove_from_wishlist(game)
        self.show('cart')

    def _refresh_wishlist_screen(self):
        wishlist_screen = self.screens.get('wishlist')
        if wishlist_screen:
            wishlist_screen.set_items(self.wishlist_items)

    def show(self, name):
        if self.current_screen:
            self.current_screen.canvas.pack_forget()
        if name == 'wishlist':
            self._refresh_wishlist_screen()
        screen = self.screens[name]
        screen.canvas.pack(fill='both', expand=True)
        self.root.update_idletasks()
        w = screen.canvas.winfo_width()
        h = screen.canvas.winfo_height()
        if w > 1 and h > 1:
            screen._redraw(w, h)
        self.current_screen = screen

    def run(self):
        self.root.mainloop()

if __name__ == '__main__':
    CalicoGamesApp().run()
