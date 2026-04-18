from pathlib import Path
import tkinter as tk

from PIL import Image, ImageTk

from utils import ResizableScreen, WIN_W, WIN_H, MIN_W, MIN_H


HERE = Path(__file__).resolve().parent
BROWSE_IMAGE = HERE / "Browse_Games_Page.png"
def _find_god_of_war_image():
    for pattern in ("god of war*.png", "god of war*.jpg", "god of war*.jpeg", "god of war*.webp"):
        matches = sorted(HERE.glob(pattern))
        if matches:
            return matches[0]
    return HERE / "god of war.png"


GOD_OF_WAR_IMAGE = _find_god_of_war_image()


class BrowseGamesPage(ResizableScreen):
    DESIGN_W = 1294
    DESIGN_H = 750

    POPUP_OUTER = "#1f3510"
    POPUP_HEADER = "#2c4b16"
    POPUP_BODY = "#345713"
    POPUP_PANEL = "#3f6717"
    POPUP_TITLE = "#86ecff"
    POPUP_TEXT = "#f2ff4b"
    POPUP_BUTTON = "#56d3e8"
    POPUP_BUTTON_TEXT = "#17345e"
    POPUP_INPUT = "#6edeee"
    POPUP_INPUT_TEXT = "#17345e"

    def __init__(self, root, on_show_home=None, on_show_checkout=None, on_show_book_table=None, on_show_cart=None, on_show_wish=None, on_toggle_wishlist=None, is_in_wishlist=None):
        super().__init__(root)
        self.on_show_home = on_show_home or (lambda: None)
        self.on_show_checkout = on_show_checkout or (lambda: None)
        self.on_show_book_table = on_show_book_table or (lambda: None)
        self.on_show_cart = on_show_cart or (lambda: None)
        self.on_show_wish = on_show_wish or (lambda: None)
        self.on_toggle_wishlist = on_toggle_wishlist or (lambda game: True)
        self.is_in_wishlist = is_in_wishlist or (lambda game: False)
        self._photo = None
        self._god_photo = None
        self.search_value = ""
        self.search_var = tk.StringVar(value="")
        self.genre_value = ""
        self.platform_value = ""
        self.price_value = ""
        self.active_dropdown = None
        self.dropdown_specs = {
            "genre": {"title": "Genre", "options": ["Action", "Horror", "Sports", "Adventure"], "box": (1008, 321, 1148, 347)},
            "platform": {"title": "Platform", "options": ["PS5", "PC", "Switch", "Xbox"], "box": (1008, 374, 1148, 402)},
            "price": {"title": "Price", "options": ["$0-$10", "$10-$30", "$30-$60", "$60+"], "box": (1008, 426, 1148, 454)},
        }
        self.games = [
            {"name": "GOD OF WAR", "price": "25$", "amount": 25, "genre": "Action", "platform": "PS5", "card": (88, 226, 290, 392), "add": (97, 362, 168, 381), "buy": (181, 362, 252, 381)},
            {"name": "Spiderman 2", "price": "60$", "amount": 60, "genre": "Action", "platform": "PS5", "card": (332, 226, 533, 392), "add": (344, 362, 415, 381), "buy": (450, 362, 519, 381)},
            {"name": "Phasmophobia", "price": "10$", "amount": 10, "genre": "Horror", "platform": "PC", "card": (577, 226, 778, 392), "add": (586, 359, 657, 381), "buy": (688, 359, 759, 381)},
            {"name": "Mariokart", "price": "5$", "amount": 5, "genre": "Adventure", "platform": "Switch", "card": (88, 441, 290, 606), "add": (97, 578, 168, 597), "buy": (188, 578, 259, 597)},
            {"name": "FIFA", "price": "30$", "amount": 30, "genre": "Sports", "platform": "PS5", "card": (332, 441, 533, 606), "add": (344, 579, 415, 598), "buy": (450, 579, 519, 598)},
            {"name": "Stardew Valley", "price": "30$", "amount": 30, "genre": "Adventure", "platform": "PC", "card": (577, 441, 778, 606), "add": (595, 578, 666, 597), "buy": (701, 578, 760, 597)},
        ]
        self.filtered_games = list(self.games)

    def build(self, W, H):
        self.canvas.configure(bg="#0b1123")
        if BROWSE_IMAGE.exists():
            image = Image.open(BROWSE_IMAGE).resize((max(1, W), max(1, H)), Image.LANCZOS)
            self._photo = ImageTk.PhotoImage(image)
            self.canvas.create_image(0, 0, anchor="nw", image=self._photo)
        else:
            self.canvas.create_rectangle(0, 0, W, H, fill="#0b1123", outline="")

        self._draw_game_posters(W, H)
        self._draw_filter_result_overlays(W, H)
        self._place_search_entry(W, H)
        self._draw_filter_values(W, H)
        self._bind_regions(W, H)
        self._draw_dropdown(W, H)

    def _draw_game_posters(self, W, H):
        if not GOD_OF_WAR_IMAGE.exists():
            return
        sx = W / self.DESIGN_W
        sy = H / self.DESIGN_H
        x1, y1, x2, y2 = self.games[0]["card"]
        poster_x1 = int((x1 + 20) * sx)
        poster_y1 = int((y1 + 18) * sy)
        poster_x2 = int((x2 - 20) * sx)
        poster_y2 = int((y1 + 98) * sy)
        try:
            image = Image.open(GOD_OF_WAR_IMAGE).resize((max(1, poster_x2 - poster_x1), max(1, poster_y2 - poster_y1)), Image.LANCZOS)
            self._god_photo = ImageTk.PhotoImage(image)
            self.canvas.create_image(poster_x1, poster_y1, anchor="nw", image=self._god_photo)
        except Exception:
            self._god_photo = None

    def _draw_filter_values(self, W, H):
        sx = W / self.DESIGN_W
        sy = H / self.DESIGN_H
        default_font_size = max(9, int(12 * sx))
        pill_layouts = {
            "genre": {"x": 0, "y": 0, "font": default_font_size, "anchor": "center"},
            "platform": {"x": 36 * sx, "y": -11 * sy, "font": max(9, int(12 * sx)), "anchor": "w"},
            "price": {"x": 36 * sx, "y": -11 * sy, "font": max(8, int(10 * sx)), "anchor": "w"},
        }

        for field_name, value in (
            ("genre", self.genre_value),
            ("platform", self.platform_value),
            ("price", self.price_value),
        ):
            if not value or self.active_dropdown == field_name:
                continue

            x1, y1, x2, y2 = self.dropdown_specs[field_name]["box"]
            settings = pill_layouts[field_name]
            if settings["anchor"] == "center":
                text_x = ((x1 + x2) / 2) * sx + settings["x"]
            else:
                text_x = x1 * sx + settings["x"]
            center_y = ((y1 + y2) / 2) * sy + settings["y"]
            self.canvas.create_text(
                text_x,
                center_y,
                text=value,
                fill="#17345e",
                font=("Georgia", settings["font"], "bold"),
                anchor=settings["anchor"],
            )

    def _draw_filter_result_overlays(self, W, H):
        active_filters = bool(self.search_value or self.genre_value or self.platform_value or self.price_value)
        if not active_filters:
            return

        sx = W / self.DESIGN_W
        sy = H / self.DESIGN_H
        visible_names = {game["name"] for game in self.filtered_games}

        for game in self.games:
            if game["name"] in visible_names:
                continue

            x1, y1, x2, y2 = game["card"]
            rx1 = x1 * sx
            ry1 = y1 * sy
            rx2 = x2 * sx
            ry2 = y2 * sy
            self.canvas.create_rectangle(rx1, ry1, rx2, ry2, fill="#1d3e57", outline="")
            self.canvas.create_text(
                (rx1 + rx2) / 2,
                (ry1 + ry2) / 2,
                text="No Match",
                fill="#b7f2ff",
                font=("Georgia", max(12, int(20 * sx)), "bold"),
            )

        if self.filtered_games:
            return

        self.canvas.create_text(
            435 * sx,
            650 * sy,
            text="No games match the current search or filters.",
            fill="#b7f2ff",
            font=("Georgia", max(14, int(22 * sx)), "bold"),
            anchor="w",
        )

    def _place_search_entry(self, W, H):
        sx = W / self.DESIGN_W
        sy = H / self.DESIGN_H
        x1 = 895 * sx
        y1 = 258 * sy
        x2 = 1191 * sx
        y2 = 286 * sy
        self.search_var.set(self.search_value)
        entry = tk.Entry(
            self.canvas,
            textvariable=self.search_var,
            bg="#56d3e8",
            fg="#17345e",
            relief="flat",
            bd=0,
            insertbackground="#17345e",
            font=("Georgia", max(10, int(15 * sx)), "bold"),
            justify="left",
        )
        entry.bind("<KeyRelease>", lambda e: self._sync_search_value())
        entry.bind("<Return>", lambda e: self._apply_filters())
        self.canvas.create_window(
            (x1 + x2) / 2,
            (y1 + y2) / 2,
            window=entry,
            width=max(40, x2 - x1 - 34 * sx),
            height=max(18, y2 - y1 - 4 * sy),
        )
        self._widgets.append(entry)

    def _sync_search_value(self):
        self.search_value = self.search_var.get().strip()
        self._apply_filters(redraw=False)

    def _bind_regions(self, W, H):
        sx = W / self.DESIGN_W
        sy = H / self.DESIGN_H

        self._click_region(28, 25, 250, 137, sx, sy, self.on_show_home)
        self._click_region(279, 25, 639, 139, sx, sy, lambda: None)
        self._click_region(671, 24, 1007, 136, sx, sy, self.on_show_book_table)
        self._click_region(1040, 22, 1133, 136, sx, sy, self.on_show_cart)
        self._click_region(1134, 22, 1214, 136, sx, sy, self.on_show_wish)
        self._click_region(1210, 22, 1287, 136, sx, sy, lambda: self._show_info_popup("Account", ["Account can be connected later."]))

        self._click_region(1008, 321, 1148, 347, sx, sy, lambda: self._toggle_dropdown("genre"))
        self._click_region(1008, 374, 1148, 402, sx, sy, lambda: self._toggle_dropdown("platform"))
        self._click_region(1008, 426, 1148, 454, sx, sy, lambda: self._toggle_dropdown("price"))
        self._click_region(893, 490, 1169, 558, sx, sy, self._apply_filters)

        for game in self.filtered_games:
            gx1, gy1, gx2, gy2 = game["card"]
            ax1, ay1, ax2, ay2 = game["add"]
            bx1, by1, bx2, by2 = game["buy"]
            self._click_region(gx1, gy1, gx2, gy2, sx, sy, lambda g=game: self._show_game_popup(g))
            self._click_region(ax1, ay1, ax2, ay2, sx, sy, lambda g=game: self._add_to_cart(g))
            self._click_region(bx1, by1, bx2, by2, sx, sy, lambda g=game: self._buy_now(g))

    def _click_region(self, x1, y1, x2, y2, sx, sy, command):
        hit = self.canvas.create_rectangle(x1 * sx, y1 * sy, x2 * sx, y2 * sy, outline="", fill="")
        self.canvas.tag_bind(hit, "<Button-1>", lambda e, cb=command: cb())
        self.canvas.tag_bind(hit, "<Enter>", lambda e: self.canvas.config(cursor="hand2"))
        self.canvas.tag_bind(hit, "<Leave>", lambda e: self.canvas.config(cursor=""))

    def _toggle_dropdown(self, attr_name):
        self.active_dropdown = None if self.active_dropdown == attr_name else attr_name
        self._redraw(self.canvas.winfo_width(), self.canvas.winfo_height())

    def _draw_dropdown(self, W, H):
        if not self.active_dropdown:
            return
        spec = self.dropdown_specs[self.active_dropdown]
        sx = W / self.DESIGN_W
        sy = H / self.DESIGN_H
        x1, y1, x2, y2 = spec["box"]
        box_w = (x2 - x1) * sx
        row_h = 28 * sy
        gap = 4 * sy
        outer_pad = 6 * sy
        panel_x1 = x1 * sx
        panel_y1 = (y2 + 6) * sy
        panel_x2 = x2 * sx
        panel_y2 = panel_y1 + outer_pad * 2 + len(spec["options"]) * row_h + (len(spec["options"]) - 1) * gap

        self.canvas.create_rectangle(panel_x1, panel_y1, panel_x2, panel_y2, fill="#30515a", outline="#56d3e8", width=2)

        for idx, option in enumerate(spec["options"]):
            oy1 = panel_y1 + outer_pad + idx * (row_h + gap)
            oy2 = oy1 + row_h
            fill = "#56d3e8" if getattr(self, f"{self.active_dropdown}_value") == option else "#6edeee"
            rect = self.canvas.create_rectangle(panel_x1 + 6, oy1, panel_x2 - 6, oy2, fill=fill, outline="")
            txt = self.canvas.create_text((panel_x1 + panel_x2) / 2, (oy1 + oy2) / 2, text=option, fill="#17345e", font=("Georgia", max(10, int(13 * sx)), "bold"))
            for item in (rect, txt):
                self.canvas.tag_bind(item, "<Button-1>", lambda e, value=option: self._set_dropdown_value(value))
                self.canvas.tag_bind(item, "<Enter>", lambda e: self.canvas.config(cursor="hand2"))
                self.canvas.tag_bind(item, "<Leave>", lambda e: self.canvas.config(cursor=""))

    def _set_dropdown_value(self, value):
        setattr(self, f"{self.active_dropdown}_value", value)
        self.active_dropdown = None
        self._apply_filters()

    def _apply_filters(self, redraw=True):
        query = self.search_var.get().strip()
        self.search_value = query
        self.filtered_games = [game for game in self.games if self._game_matches_filters(game)]
        self.active_dropdown = None
        if redraw:
            self._redraw(self.canvas.winfo_width(), self.canvas.winfo_height())

    def _game_matches_filters(self, game):
        if self.search_value and self.search_value.lower() not in game["name"].lower():
            return False
        if self.genre_value and game.get("genre") != self.genre_value:
            return False
        if self.platform_value and game.get("platform") != self.platform_value:
            return False
        if self.price_value and not self._price_matches(game.get("amount", 0), self.price_value):
            return False
        return True

    def _price_matches(self, amount, price_range):
        if price_range == "$0-$10":
            return 0 <= amount <= 10
        if price_range == "$10-$30":
            return 10 < amount <= 30
        if price_range == "$30-$60":
            return 30 < amount <= 60
        if price_range == "$60+":
            return amount > 60
        return True

    def _show_game_popup(self, game):
        self.active_dropdown = None
        self._show_game_actions_popup(game)

    def _add_to_cart(self, game):
        self.active_dropdown = None
        self.on_show_cart()

    def _buy_now(self, game):
        self.active_dropdown = None
        self.on_show_checkout()

    def _open_input_popup(self, title, label, current_value, assign):
        top = self._open_popup(title, "440x300")
        outer = tk.Frame(top, bg=self.POPUP_OUTER)
        outer.pack(fill="both", expand=True, padx=16, pady=16)

        self._popup_header(outer, top, title)
        body = tk.Frame(outer, bg=self.POPUP_PANEL)
        body.pack(fill="both", expand=True, padx=12, pady=(0, 12))

        tk.Label(body, text=title, bg=self.POPUP_PANEL, fg=self.POPUP_TITLE, font=("Georgia", 20, "bold")).pack(pady=(18, 8))
        tk.Label(body, text=label, bg=self.POPUP_PANEL, fg=self.POPUP_TEXT, font=("Georgia", 11, "bold")).pack(pady=(0, 12))

        entry = tk.Entry(
            body,
            bg=self.POPUP_INPUT,
            fg=self.POPUP_INPUT_TEXT,
            relief="flat",
            bd=0,
            font=("Georgia", 12, "bold"),
            insertbackground=self.POPUP_INPUT_TEXT,
            justify="left",
        )
        entry.pack(padx=24, fill="x", ipady=8)
        entry.insert(0, current_value)
        entry.focus_force()

        def confirm():
            assign(entry.get().strip())
            top.destroy()
            self._redraw(self.canvas.winfo_width(), self.canvas.winfo_height())

        button_wrap = tk.Frame(body, bg=self.POPUP_PANEL)
        button_wrap.pack(pady=(20, 10))
        tk.Button(
            button_wrap,
            text="OK",
            command=confirm,
            bg=self.POPUP_BUTTON,
            fg=self.POPUP_BUTTON_TEXT,
            activebackground=self.POPUP_BUTTON,
            activeforeground=self.POPUP_BUTTON_TEXT,
            relief="flat",
            bd=0,
            cursor="hand2",
            font=("Georgia", 12, "bold"),
            width=13,
            padx=8,
        ).pack(ipady=7)

        top.bind("<Return>", lambda e: confirm())

    def _show_info_popup(self, title, lines):
        height = 300 if len(lines) <= 2 else 325
        top = self._open_popup(title, f"420x{height}")
        outer = tk.Frame(top, bg=self.POPUP_OUTER)
        outer.pack(fill="both", expand=True, padx=16, pady=16)

        self._popup_header(outer, top, title)
        body = tk.Frame(outer, bg=self.POPUP_PANEL)
        body.pack(fill="both", expand=True, padx=12, pady=(0, 14))

        tk.Label(body, text=title, bg=self.POPUP_PANEL, fg=self.POPUP_TITLE, font=("Georgia", 20, "bold")).pack(pady=(16, 10))

        for line in lines:
            tk.Label(body, text=line, bg=self.POPUP_PANEL, fg=self.POPUP_TEXT, font=("Georgia", 12, "bold"), wraplength=290, justify="center").pack(pady=3)

        spacer = tk.Frame(body, bg=self.POPUP_PANEL, height=10)
        spacer.pack(fill="x")

        button_wrap = tk.Frame(body, bg=self.POPUP_PANEL)
        button_wrap.pack(side="bottom", pady=(12, 18))
        tk.Button(
            button_wrap,
            text="OK",
            command=top.destroy,
            bg=self.POPUP_BUTTON,
            fg=self.POPUP_BUTTON_TEXT,
            activebackground=self.POPUP_BUTTON,
            activeforeground=self.POPUP_BUTTON_TEXT,
            relief="flat",
            bd=0,
            cursor="hand2",
            font=("Georgia", 12, "bold"),
            width=13,
            padx=8,
        ).pack(ipady=7)

    def _show_game_actions_popup(self, game):
        top = self._open_popup("Game Details", "420x340")
        outer = tk.Frame(top, bg=self.POPUP_OUTER)
        outer.pack(fill="both", expand=True, padx=16, pady=16)

        self._popup_header(outer, top, "Game Details")
        body = tk.Frame(outer, bg=self.POPUP_PANEL)
        body.pack(fill="both", expand=True, padx=12, pady=(0, 14))

        tk.Label(body, text=game["name"], bg=self.POPUP_PANEL, fg=self.POPUP_TITLE, font=("Georgia", 20, "bold")).pack(pady=(16, 8))
        tk.Label(body, text=f"Price: {game['price']}", bg=self.POPUP_PANEL, fg=self.POPUP_TEXT, font=("Georgia", 12, "bold")).pack(pady=(0, 16))

        def toggle():
            added = self.on_toggle_wishlist(game)
            top.destroy()
            message = "Added to wishlist." if added else "Removed from wishlist."
            self._show_info_popup("Wishlist", [game["name"], message])

        wishlist_label = "Remove From Wishlist" if self.is_in_wishlist(game) else "Add To Wishlist"
        tk.Button(
            body,
            text=wishlist_label,
            command=toggle,
            bg=self.POPUP_BUTTON,
            fg=self.POPUP_BUTTON_TEXT,
            activebackground=self.POPUP_BUTTON,
            activeforeground=self.POPUP_BUTTON_TEXT,
            relief="flat",
            bd=0,
            cursor="hand2",
            font=("Georgia", 12, "bold"),
            width=18,
        ).pack(pady=(0, 10), ipady=7)

        tk.Button(
            body,
            text="Close",
            command=top.destroy,
            bg=self.POPUP_BUTTON,
            fg=self.POPUP_BUTTON_TEXT,
            activebackground=self.POPUP_BUTTON,
            activeforeground=self.POPUP_BUTTON_TEXT,
            relief="flat",
            bd=0,
            cursor="hand2",
            font=("Georgia", 12, "bold"),
            width=18,
        ).pack(ipady=7)

    def _open_popup(self, title, geometry):
        top = tk.Toplevel(self.root)
        top.withdraw()
        top.overrideredirect(True)
        top.configure(bg=self.POPUP_OUTER)
        top.transient(self.root.winfo_toplevel())
        top.grab_set()

        self.root.update_idletasks()
        width, height = [int(v) for v in geometry.split("x")]
        parent = self.root.winfo_toplevel()
        x = parent.winfo_rootx() + max(0, (parent.winfo_width() - width) // 2)
        y = parent.winfo_rooty() + max(0, (parent.winfo_height() - height) // 2)
        x = max(0, min(x, parent.winfo_screenwidth() - width))
        y = max(0, min(y, parent.winfo_screenheight() - height - 30))
        top.geometry(f"{width}x{height}+{x}+{y}")
        top.deiconify()
        return top

    def _popup_header(self, parent, top, title):
        header = tk.Frame(parent, bg=self.POPUP_HEADER, height=36)
        header.pack(fill="x", padx=10, pady=(10, 8))
        header.pack_propagate(False)
        tk.Label(header, text=title, bg=self.POPUP_HEADER, fg=self.POPUP_TITLE, font=("Georgia", 13, "bold")).pack(side="left", padx=12)
        tk.Button(
            header,
            text="X",
            command=top.destroy,
            bg=self.POPUP_HEADER,
            fg="#f2ff4b",
            activebackground=self.POPUP_HEADER,
            activeforeground="#f2ff4b",
            relief="flat",
            bd=0,
            cursor="hand2",
            font=("Georgia", 13, "bold"),
        ).pack(side="right", padx=10)


if __name__ == "__main__":
    root = tk.Tk()
    root.title("Calico Browse Games")
    root.geometry(f"{WIN_W}x{WIN_H}")
    root.minsize(MIN_W, MIN_H)
    screen = BrowseGamesPage(root)
    screen.canvas.pack(fill="both", expand=True)
    root.mainloop()
