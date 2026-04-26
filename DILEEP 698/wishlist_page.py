from pathlib import Path
import tkinter as tk

from PIL import Image, ImageTk

from utils import ResizableScreen, LF, _ensure_lakki


HERE = Path(__file__).resolve().parent
WISHLIST_IMAGE = HERE / "CART_VIEW_PAGE.png"


class WishlistPage(ResizableScreen):
    DESIGN_W = 1294
    DESIGN_H = 750

    def __init__(self, root, on_show_home=None, on_show_browse_games=None, on_show_book_table=None, on_show_cart=None, on_show_account=None, on_remove_item=None, on_move_to_cart=None):
        super().__init__(root)
        self.on_show_home = on_show_home or (lambda: None)
        self.on_show_browse_games = on_show_browse_games or (lambda: None)
        self.on_show_book_table = on_show_book_table or (lambda: None)
        self.on_show_cart = on_show_cart or (lambda: None)
        self.on_show_account = on_show_account or (lambda: None)
        self.on_remove_item = on_remove_item or (lambda item: None)
        self.on_move_to_cart = on_move_to_cart or (lambda item: None)
        self.items = []
        self._photo = None
        _ensure_lakki()

    def set_items(self, items):
        self.items = list(items or [])
        self._redraw(self.canvas.winfo_width(), self.canvas.winfo_height())

    def build(self, W, H):
        self.canvas.configure(bg="#0b1123")
        if WISHLIST_IMAGE.exists():
            image = Image.open(WISHLIST_IMAGE).resize((max(1, W), max(1, H)), Image.LANCZOS)
            self._photo = ImageTk.PhotoImage(image)
            self.canvas.create_image(0, 0, anchor="nw", image=self._photo)
        else:
            self.canvas.create_rectangle(0, 0, W, H, fill="#0b1123", outline="")

        self._bind_header_regions(W, H)
        self._draw_panel(W, H)

    def _bind_header_regions(self, W, H):
        sx = W / self.DESIGN_W
        sy = H / self.DESIGN_H
        self._click_region(36, 42, 245, 117, sx, sy, self.on_show_home)
        self._click_region(274, 37, 636, 116, sx, sy, self.on_show_browse_games)
        self._click_region(683, 34, 1021, 115, sx, sy, self.on_show_book_table)
        self._click_region(1049, 33, 1132, 124, sx, sy, self.on_show_cart)
        self._click_region(1203, 31, 1281, 124, sx, sy, self.on_show_account)

    def _draw_panel(self, W, H):
        sx = W / self.DESIGN_W
        sy = H / self.DESIGN_H
        x1, y1, x2, y2 = 84 * sx, 200 * sy, 1210 * sx, 652 * sy
        self.canvas.create_rectangle(x1, y1, x2, y2, fill="#1f3658", outline="#9be9ff", width=2)
        self.canvas.create_text((x1 + x2) / 2, y1 + 42 * sy, text="Wishlist", fill="#9be9ff", font=LF(max(18, int(28 * sx)), bold=True))

        if not self.items:
            self.canvas.create_text((x1 + x2) / 2, (y1 + y2) / 2, text="No wishlist items yet.", fill="#f2ff4b", font=LF(max(14, int(22 * sx)), bold=True))
            return

        start_y = y1 + 110 * sy
        row_h = 72 * sy
        name_x = x1 + 42 * sx
        price_x = x1 + 560 * sx
        move_x1 = x1 + 700 * sx
        move_x2 = x1 + 890 * sx
        del_x = x2 - 35 * sx  # centre of the × button, inside the panel
        btn_r = max(14, int(20 * sx))
        for idx, item in enumerate(self.items[:4]):
            cy = start_y + idx * row_h
            self.canvas.create_text(name_x, cy, text=item.get("name", ""), fill="#f6b6cc", font=LF(max(12, int(18 * sx)), bold=True), anchor="w")
            self.canvas.create_text(price_x, cy, text=item.get("price", ""), fill="#f2ff4b", font=LF(max(12, int(18 * sx)), bold=True), anchor="w")
            self._button(move_x1, cy - 20 * sy, move_x2, cy + 20 * sy, "Add To Cart", lambda game=item: self.on_move_to_cart(game))
            # Small × delete button
            circle = self.canvas.create_oval(
                del_x - btn_r, cy - btn_r, del_x + btn_r, cy + btn_r,
                fill="#8b1a1a", outline="#ff6b6b", width=1)
            cross = self.canvas.create_text(
                del_x, cy, text="✕",
                fill="#ff9999", font=LF(max(10, int(13 * sx)), bold=True))
            for widget in (circle, cross):
                self.canvas.tag_bind(widget, "<Button-1>",
                    lambda e, game=item: self.on_remove_item(game))
                self.canvas.tag_bind(widget, "<Enter>",
                    lambda e, c=circle: (
                        self.canvas.itemconfig(c, fill="#c0392b"),
                        self.canvas.config(cursor="hand2")))
                self.canvas.tag_bind(widget, "<Leave>",
                    lambda e, c=circle: (
                        self.canvas.itemconfig(c, fill="#8b1a1a"),
                        self.canvas.config(cursor="")))

    def _button(self, x1, y1, x2, y2, text, command):
        rect = self.canvas.create_rectangle(x1, y1, x2, y2, fill="#f08aae", outline="")
        label = self.canvas.create_text((x1 + x2) / 2, (y1 + y2) / 2, text=text, fill="#2f2955", font=LF(11, bold=True))
        for item in (rect, label):
            self.canvas.tag_bind(item, "<Button-1>", lambda e, cb=command: cb())
            self.canvas.tag_bind(item, "<Enter>", lambda e: self.canvas.config(cursor="hand2"))
            self.canvas.tag_bind(item, "<Leave>", lambda e: self.canvas.config(cursor=""))

    def _click_region(self, x1, y1, x2, y2, sx, sy, command):
        hit = self.canvas.create_rectangle(x1 * sx, y1 * sy, x2 * sx, y2 * sy, outline="", fill="")
        self.canvas.tag_bind(hit, "<Button-1>", lambda e, cb=command: cb())
        self.canvas.tag_bind(hit, "<Enter>", lambda e: self.canvas.config(cursor="hand2"))
        self.canvas.tag_bind(hit, "<Leave>", lambda e: self.canvas.config(cursor=""))
