import tkinter as tk
from pathlib import Path

from PIL import Image, ImageTk


class CartViewPage:
    def __init__(self, root=None, on_show_home=None, on_show_browse_games=None, on_show_checkout=None, on_show_book_table=None, on_show_cart=None, on_show_account=None, on_show_wish=None):
        self._owns_root = root is None
        self.root = root or tk.Tk()
        if self._owns_root:
            self.root.title("Cart View Page")
            self.root.geometry("1294x750")
            self.root.minsize(980, 620)
            self.root.configure(bg="#0b1021")

        self.on_show_home = on_show_home or (lambda: None)
        self.on_show_browse_games = on_show_browse_games or (lambda: None)
        self.on_show_checkout = on_show_checkout or (lambda: None)
        self.on_show_book_table = on_show_book_table or (lambda: None)
        self.on_show_cart = on_show_cart or (lambda: None)
        self.on_show_account = on_show_account or (lambda: None)
        self.on_show_wish = on_show_wish or (lambda: None)

        self.image_path = Path(__file__).with_name("CART_VIEW_PAGE.png")
        self.background_source = None
        self.background_image = None
        self.current_image = None
        self.image_width = 1294
        self.image_height = 750
        self._load_background()
        self.image_origin = (0, 0)
        self.image_scale = 1.0

        self.hotspots = {
            "home": (36, 42, 245, 117),
            "browse_games": (274, 37, 636, 116),
            "book_table": (683, 34, 1021, 115),
            "cart": (1049, 33, 1132, 124),
            "wish": (1136, 31, 1202, 124),
            "account": (1203, 31, 1281, 124),
            "checkout": (357, 557, 938, 655),
        }

        self.canvas = tk.Canvas(self.root, bg="#0b1021", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        self.canvas.bind("<Configure>", self._on_resize)
        self.canvas.bind("<Button-1>", self._handle_click)
        self.canvas.bind("<Motion>", self._handle_motion)

    def run(self):
        if self._owns_root:
            self.root.mainloop()

    def _load_background(self):
        try:
            self.background_source = Image.open(self.image_path)
            self.image_width, self.image_height = self.background_source.size
            self.background_image = ImageTk.PhotoImage(self.background_source)
            self.current_image = self.background_image
        except Exception:
            self.background_source = None
            self.background_image = None
            self.current_image = None

    def _on_resize(self, event):
        self._redraw(event.width, event.height)

    def _redraw(self, width=None, height=None):
        width = width or self.canvas.winfo_width()
        height = height or self.canvas.winfo_height()
        if width < 10 or height < 10:
            return

        self.canvas.delete("all")
        self._draw_background(width, height)

    def _draw_background(self, width, height):
        self.canvas.create_rectangle(0, 0, width, height, fill="#0b1021", outline="")

        if self.background_source is None:
            self.image_origin = (0, 0)
            self.image_scale = 1.0
            self.canvas.create_text(
                width // 2,
                height // 2,
                text="CART_VIEW_PAGE.png not found",
                fill="#eff94a",
                font=("Georgia", 24, "bold"),
            )
            return

        scale = min(width / self.image_width, height / self.image_height)
        display_w = max(1, int(self.image_width * scale))
        display_h = max(1, int(self.image_height * scale))
        resized = self.background_source.resize((display_w, display_h), Image.LANCZOS)
        self.current_image = ImageTk.PhotoImage(resized)

        draw_x = (width - self.current_image.width()) // 2
        draw_y = (height - self.current_image.height()) // 2
        self.image_origin = (draw_x, draw_y)
        self.image_scale = self.current_image.width() / self.image_width
        self.canvas.create_image(draw_x, draw_y, image=self.current_image, anchor="nw")

    def _handle_click(self, event):
        hotspot = self._find_hotspot(event.x, event.y)
        if not hotspot:
            return

        if hotspot == "checkout":
            self.on_show_checkout()
            return
        if hotspot == "home":
            self.on_show_home()
            return
        if hotspot == "browse_games":
            self.on_show_browse_games()
            return
        if hotspot == "book_table":
            self.on_show_book_table()
            return
        if hotspot == "cart":
            self.on_show_cart()
            return
        if hotspot == "account":
            self.on_show_account()
            return
        if hotspot == "wish":
            self.on_show_wish()
            return

    def _handle_motion(self, event):
        self.canvas.configure(cursor="hand2" if self._find_hotspot(event.x, event.y) else "")

    def _find_hotspot(self, x, y):
        origin_x, origin_y = self.image_origin
        for name, bounds in self.hotspots.items():
            x1, y1, x2, y2 = self._scaled_bounds(bounds, origin_x, origin_y)
            if x1 <= x <= x2 and y1 <= y <= y2:
                return name
        return None

    def _scaled_bounds(self, bounds, origin_x, origin_y):
        x1, y1, x2, y2 = bounds
        scale = self.image_scale
        return (
            origin_x + x1 * scale,
            origin_y + y1 * scale,
            origin_x + x2 * scale,
            origin_y + y2 * scale,
        )

    def _show_theme_popup(self, title, message):
        popup = tk.Toplevel(self.root)
        popup.withdraw()
        popup.transient(self.root)
        popup.resizable(False, False)
        popup.configure(bg="#243611")

        popup_w = 430
        popup_h = 220
        self.root.update_idletasks()
        root_x = self.root.winfo_rootx()
        root_y = self.root.winfo_rooty()
        root_w = self.root.winfo_width()
        root_h = self.root.winfo_height()
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        pos_x = root_x + max(0, (root_w - popup_w) // 2)
        pos_y = root_y + max(0, (root_h - popup_h) // 2)
        pos_x = max(0, min(pos_x, screen_w - popup_w))
        pos_y = max(0, min(pos_y, screen_h - popup_h - 40))
        popup.geometry(f"{popup_w}x{popup_h}+{pos_x}+{pos_y}")
        popup.overrideredirect(True)
        popup.deiconify()

        outer = tk.Frame(popup, bg="#243611", highlightbackground="#d8f05b", highlightthickness=2)
        outer.pack(fill="both", expand=True, padx=8, pady=8)

        header = tk.Frame(outer, bg="#3d5d16", height=34)
        header.pack(fill="x", padx=10, pady=(10, 6))
        header.pack_propagate(False)

        tk.Label(
            header,
            text=title,
            bg="#3d5d16",
            fg="#72e8ff",
            font=("Georgia", 12, "bold"),
        ).pack(side="left", padx=12)

        tk.Button(
            header,
            text="X",
            command=popup.destroy,
            bg="#3d5d16",
            fg="#f2ff4b",
            activebackground="#3d5d16",
            activeforeground="#f2ff4b",
            relief="flat",
            bd=0,
            cursor="hand2",
            font=("Georgia", 12, "bold"),
        ).pack(side="right", padx=8)

        body = tk.Frame(outer, bg="#345713")
        body.pack(fill="both", expand=True, padx=12, pady=(0, 12))

        tk.Label(
            body,
            text=message,
            bg="#345713",
            fg="#72e8ff",
            font=("Georgia", 18, "bold"),
            wraplength=340,
            justify="center",
        ).pack(expand=True, padx=24, pady=(26, 12))

        button_wrap = tk.Frame(body, bg="#345713")
        button_wrap.pack(pady=(0, 18))

        close_btn = tk.Button(
            button_wrap,
            text="OK",
            command=popup.destroy,
            bg="#f2ff4b",
            fg="#203000",
            activebackground="#f2ff4b",
            activeforeground="#203000",
            relief="flat",
            bd=0,
            cursor="hand2",
            font=("Georgia", 12, "bold"),
            width=12,
        )
        close_btn.pack(ipady=6)

        popup.grab_set()
        popup.focus_set()
        close_btn.focus_set()
        popup.bind("<Return>", lambda _event: popup.destroy())
        popup.bind("<Escape>", lambda _event: popup.destroy())


if __name__ == "__main__":
    CartViewPage().run()
