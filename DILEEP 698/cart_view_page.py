# =============================================================
#  Calico Games — Cart View Page
#  File: cart_view_page.py
#  Changes: overlays real cart items from DB on the image
# =============================================================

import tkinter as tk
from pathlib import Path
from PIL import Image, ImageTk
import session


class CartViewPage:
    def __init__(self, root=None, on_show_home=None, on_show_browse_games=None,
                 on_show_checkout=None, on_show_book_table=None, on_show_cart=None,
                 on_show_account=None, on_show_wish=None):
        self._owns_root = root is None
        self.root = root or tk.Tk()
        if self._owns_root:
            self.root.title("Cart View Page")
            self.root.geometry("1294x750")
            self.root.minsize(980, 620)
            self.root.configure(bg="#0b1021")

        self.on_show_home         = on_show_home         or (lambda: None)
        self.on_show_browse_games = on_show_browse_games or (lambda: None)
        self.on_show_checkout     = on_show_checkout     or (lambda: None)
        self.on_show_book_table   = on_show_book_table   or (lambda: None)
        self.on_show_cart         = on_show_cart         or (lambda: None)
        self.on_show_account      = on_show_account      or (lambda: None)
        self.on_show_wish         = on_show_wish         or (lambda: None)

        self.image_path       = Path(__file__).with_name("CART_VIEW_PAGE.png")
        self.background_source = None
        self.background_image  = None
        self.current_image     = None
        self.image_width       = 1294
        self.image_height      = 750
        self._load_background()
        self.image_origin = (0, 0)
        self.image_scale  = 1.0

        # Cart items loaded from DB via set_cart_items()
        self.cart_items = []
        self.cart_total = 0.0

        self.hotspots = {
            "home":        (36, 42, 245, 117),
            "browse_games":(274, 37, 636, 116),
            "book_table":  (683, 34, 1021, 115),
            "cart":        (1049, 33, 1132, 124),
            "wish":        (1136, 31, 1202, 124),
            "account":     (1203, 31, 1281, 124),
            "checkout":    (357, 557, 938, 655),
        }

        self.canvas = tk.Canvas(self.root, bg="#0b1021", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        self.canvas.bind("<Configure>", self._on_resize)
        self.canvas.bind("<Button-1>",  self._handle_click)
        self.canvas.bind("<Motion>",    self._handle_motion)

    # ── Public: load cart data from DB ───────────────────────

    def set_cart_items(self, items: list):
        """
        items: list of dicts from get_cart():
               {Title, Quantity, Price, Subtotal}
        """
        self.cart_items = list(items or [])
        self.cart_total = sum(float(i.get("Subtotal", 0) or 0) for i in self.cart_items)
        self._redraw()

    def refresh_from_db(self):
        """Reload cart data from DB for the current customer."""
        customer_id = session.get_customer_id()
        if customer_id:
            from calico_functions import get_cart
            items = get_cart(customer_id)
            self.set_cart_items(items)

    # ── Drawing ───────────────────────────────────────────────

    def run(self):
        if self._owns_root:
            self.root.mainloop()

    def _load_background(self):
        try:
            self.background_source = Image.open(self.image_path)
            self.image_width, self.image_height = self.background_source.size
            self.background_image = ImageTk.PhotoImage(self.background_source)
            self.current_image    = self.background_image
        except Exception:
            self.background_source = None

    def _on_resize(self, event):
        self._redraw(event.width, event.height)

    def _redraw(self, width=None, height=None):
        width  = width  or self.canvas.winfo_width()
        height = height or self.canvas.winfo_height()
        if width < 10 or height < 10:
            return
        self.canvas.delete("all")
        self._draw_background(width, height)
        self._draw_cart_overlay(width, height)

    def _draw_background(self, width, height):
        self.canvas.create_rectangle(0, 0, width, height, fill="#0b1021", outline="")
        if self.background_source is None:
            self.image_origin = (0, 0);  self.image_scale = 1.0
            self.canvas.create_text(width//2, height//2,
                                    text="CART_VIEW_PAGE.png not found",
                                    fill="#eff94a", font=("Georgia", 24, "bold"))
            return

        scale    = min(width/self.image_width, height/self.image_height)
        display_w = max(1, int(self.image_width  * scale))
        display_h = max(1, int(self.image_height * scale))
        resized   = self.background_source.resize((display_w, display_h), Image.LANCZOS)
        self.current_image = ImageTk.PhotoImage(resized)
        draw_x = (width  - self.current_image.width())  // 2
        draw_y = (height - self.current_image.height()) // 2
        self.image_origin = (draw_x, draw_y)
        self.image_scale  = self.current_image.width() / self.image_width
        self.canvas.create_image(draw_x, draw_y, image=self.current_image, anchor="nw")

    def _draw_cart_overlay(self, width, height):
        """Overlay cart items on top of the background image."""
        if not self.cart_items:
            return

        sc = self.image_scale
        ox, oy = self.image_origin

        # Panel background — covers the item list area of the design
        panel_x1 = ox + 84  * sc;  panel_y1 = oy + 175 * sc
        panel_x2 = ox + 1210 * sc; panel_y2 = oy + 520 * sc
        self.canvas.create_rectangle(panel_x1, panel_y1, panel_x2, panel_y2,
                                     fill="#0f2035", outline="#9be9ff", width=1)

        # Column headers
        header_y = oy + 195 * sc
        font_hdr  = ("Georgia", max(9, int(12 * sc)), "bold")
        font_row  = ("Georgia", max(9, int(11 * sc)), "bold")
        hdr_clr   = "#9be9ff"
        row_clr   = "#f2ff4b"

        cols = {
            "Game":     ox + 110 * sc,
            "Qty":      ox + 680 * sc,
            "Price":    ox + 820 * sc,
            "Subtotal": ox + 1000 * sc,
        }
        for label, x in cols.items():
            self.canvas.create_text(x, header_y, text=label, fill=hdr_clr,
                                    font=font_hdr, anchor="w")

        # Divider
        self.canvas.create_line(panel_x1+10, header_y+16*sc,
                                panel_x2-10, header_y+16*sc,
                                fill="#9be9ff", width=1)

        row_h   = 36 * sc
        start_y = header_y + 28 * sc

        for idx, item in enumerate(self.cart_items[:7]):
            y = start_y + idx * row_h
            title    = item.get("Title", "")[:30]
            qty      = str(item.get("Quantity", 1))
            price    = f'${float(item.get("Price",0) or 0):.2f}'
            subtotal = f'${float(item.get("Subtotal",0) or 0):.2f}'

            self.canvas.create_text(cols["Game"],     y, text=title,    fill=row_clr, font=font_row, anchor="w")
            self.canvas.create_text(cols["Qty"],      y, text=qty,      fill=row_clr, font=font_row, anchor="w")
            self.canvas.create_text(cols["Price"],    y, text=price,    fill=row_clr, font=font_row, anchor="w")
            self.canvas.create_text(cols["Subtotal"], y, text=subtotal, fill=row_clr, font=font_row, anchor="w")

        # Total row
        total_y = oy + 500 * sc
        self.canvas.create_text(cols["Game"], total_y,
                                text=f"TOTAL:  ${self.cart_total:.2f}",
                                fill="#f8c059", font=("Georgia", max(11,int(14*sc)),"bold"),
                                anchor="w")

    # ── Click / Motion handling ───────────────────────────────

    def _handle_click(self, event):
        hotspot = self._find_hotspot(event.x, event.y)
        if not hotspot:
            return
        actions = {
            "checkout":     self._do_checkout,
            "home":         self.on_show_home,
            "browse_games": self.on_show_browse_games,
            "book_table":   self.on_show_book_table,
            "cart":         self.on_show_cart,
            "account":      self.on_show_account,
            "wish":         self.on_show_wish,
        }
        fn = actions.get(hotspot)
        if fn:
            fn()

    def _do_checkout(self):
        """Called when 'Checkout' button is clicked — navigate to checkout screen."""
        if not self.cart_items:
            self._show_theme_popup("Cart Empty", "Add games to your cart before checking out.")
            return
        self.on_show_checkout()

    def _handle_motion(self, event):
        self.canvas.configure(
            cursor="hand2" if self._find_hotspot(event.x, event.y) else ""
        )

    def _find_hotspot(self, x, y):
        ox, oy = self.image_origin
        for name, bounds in self.hotspots.items():
            x1, y1, x2, y2 = self._scaled_bounds(bounds, ox, oy)
            if x1 <= x <= x2 and y1 <= y <= y2:
                return name
        return None

    def _scaled_bounds(self, bounds, origin_x, origin_y):
        x1, y1, x2, y2 = bounds
        sc = self.image_scale
        return (origin_x+x1*sc, origin_y+y1*sc, origin_x+x2*sc, origin_y+y2*sc)

    def _show_theme_popup(self, title, message):
        popup = tk.Toplevel(self.root);  popup.withdraw()
        popup.transient(self.root);  popup.resizable(False, False)
        popup.configure(bg="#243611")
        popup_w, popup_h = 430, 220
        self.root.update_idletasks()
        rx=self.root.winfo_rootx(); ry=self.root.winfo_rooty()
        rw=self.root.winfo_width(); rh=self.root.winfo_height()
        sw=self.root.winfo_screenwidth(); sh=self.root.winfo_screenheight()
        pos_x=max(0,min(rx+max(0,(rw-popup_w)//2), sw-popup_w))
        pos_y=max(0,min(ry+max(0,(rh-popup_h)//2), sh-popup_h-40))
        popup.geometry(f"{popup_w}x{popup_h}+{pos_x}+{pos_y}")
        popup.overrideredirect(True);  popup.deiconify()
        outer = tk.Frame(popup, bg="#243611", highlightbackground="#d8f05b", highlightthickness=2)
        outer.pack(fill="both", expand=True, padx=8, pady=8)
        header = tk.Frame(outer, bg="#3d5d16", height=34)
        header.pack(fill="x", padx=10, pady=(10,6));  header.pack_propagate(False)
        tk.Label(header, text=title, bg="#3d5d16", fg="#72e8ff", font=("Georgia",12,"bold")).pack(side="left",padx=12)
        tk.Button(header, text="X", command=popup.destroy, bg="#3d5d16", fg="#f2ff4b",
                  relief="flat", bd=0, cursor="hand2", font=("Georgia",12,"bold"),
                  activebackground="#3d5d16", activeforeground="#f2ff4b").pack(side="right",padx=8)
        body = tk.Frame(outer, bg="#345713");  body.pack(fill="both", expand=True, padx=12, pady=(0,12))
        tk.Label(body, text=message, bg="#345713", fg="#72e8ff", font=("Georgia",15,"bold"),
                 wraplength=340, justify="center").pack(expand=True, padx=24, pady=(26,12))
        btn_wrap = tk.Frame(body, bg="#345713");  btn_wrap.pack(pady=(0,18))
        close_btn = tk.Button(btn_wrap, text="OK", command=popup.destroy,
                              bg="#f2ff4b", fg="#203000", relief="flat", bd=0, cursor="hand2",
                              font=("Georgia",12,"bold"), width=12,
                              activebackground="#f2ff4b", activeforeground="#203000")
        close_btn.pack(ipady=6)
        popup.grab_set();  popup.focus_set();  close_btn.focus_set()
        popup.bind("<Return>", lambda _: popup.destroy())
        popup.bind("<Escape>", lambda _: popup.destroy())


if __name__ == "__main__":
    CartViewPage().run()