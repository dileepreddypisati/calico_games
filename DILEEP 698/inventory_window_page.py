from pathlib import Path
import tkinter as tk

from PIL import Image, ImageTk

from utils import ResizableScreen, WIN_W, WIN_H, MIN_W, MIN_H


HERE = Path(__file__).resolve().parent
INVENTORY_IMAGE = HERE / "Inventory_window.png"
def _find_god_of_war_image():
    for pattern in ("god of war*.png", "god of war*.jpg", "god of war*.jpeg", "god of war*.webp"):
        matches = sorted(HERE.glob(pattern))
        if matches:
            return matches[0]
    return HERE / "god of war.png"


GOD_OF_WAR_IMAGE = _find_god_of_war_image()


class InventoryWindowPage(ResizableScreen):
    DESIGN_W = 1294
    DESIGN_H = 750

    POPUP_OUTER = "#241235"
    POPUP_HEADER = "#3b1f52"
    POPUP_BODY = "#563473"
    POPUP_PANEL = "#6a4488"
    POPUP_TITLE = "#86ecff"
    POPUP_TEXT = "#f2ff4b"
    POPUP_BUTTON = "#56d3e8"
    POPUP_BUTTON_TEXT = "#17345e"
    POPUP_INPUT = "#6edeee"
    POPUP_INPUT_TEXT = "#17345e"

    def __init__(self, root, on_show_home=None, on_show_league_bookings=None):
        super().__init__(root)
        self.on_show_home = on_show_home or (lambda: None)
        self.on_show_league_bookings = on_show_league_bookings or (lambda: None)
        self._photo = None
        self._god_photo = None
        self.search_value = ""
        self.search_var = tk.StringVar(value="")
        self.stock_value = ""
        self.active_dropdown = None
        self.selected_game = None
        self.dropdown_specs = {
            "stock": {"title": "Stock Status", "options": ["In Stock", "Low Stock", "Out of Stock"], "box": (1008, 321, 1148, 347)},
        }
        self.games = [
            {"name": "GOD OF WAR", "price": "25$", "card": (88, 226, 290, 392), "update": (97, 362, 168, 381), "remove": (181, 362, 252, 381)},
            {"name": "Spiderman 2", "price": "60$", "card": (332, 226, 533, 392), "update": (344, 362, 415, 381), "remove": (450, 362, 519, 381)},
            {"name": "Phasmophobia", "price": "10$", "card": (577, 226, 778, 392), "update": (586, 359, 657, 381), "remove": (688, 359, 759, 381)},
            {"name": "Mariokart", "price": "5$", "card": (88, 441, 290, 606), "update": (97, 578, 168, 597), "remove": (188, 578, 259, 597)},
            {"name": "FIFA", "price": "30$", "card": (332, 441, 533, 606), "update": (344, 579, 415, 598), "remove": (450, 579, 519, 598)},
            {"name": "Stardew Valley", "price": "30$", "card": (577, 441, 778, 606), "update": (595, 578, 666, 597), "remove": (701, 578, 760, 597)},
        ]

    def build(self, W, H):
        self.canvas.configure(bg="#0b1123")
        if INVENTORY_IMAGE.exists():
            image = Image.open(INVENTORY_IMAGE).resize((max(1, W), max(1, H)), Image.LANCZOS)
            self._photo = ImageTk.PhotoImage(image)
            self.canvas.create_image(0, 0, anchor="nw", image=self._photo)
        else:
            self.canvas.create_rectangle(0, 0, W, H, fill="#0b1123", outline="")

        self._draw_game_posters(W, H)
        self._place_search_entry(W, H)
        self._draw_filter_values(W, H)
        self._draw_dropdown(W, H)
        self._bind_regions(W, H)

    def _draw_game_posters(self, W, H):
        if not GOD_OF_WAR_IMAGE.exists():
            return
        sx = W / self.DESIGN_W
        sy = H / self.DESIGN_H
        x1, y1, x2, _ = self.games[0]["card"]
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
        entry.bind("<Return>", lambda e: self._sync_search_value())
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

    def _draw_filter_values(self, W, H):
        sx = W / self.DESIGN_W
        sy = H / self.DESIGN_H
        font_size = max(8, int(11 * sx))
        if self.stock_value and self.active_dropdown != "stock":
            self.canvas.create_text(
                1038 * sx,
                334 * sy,
                text=self.stock_value,
                fill="#17345e",
                font=("Georgia", font_size, "bold"),
                anchor="w",
            )

    def _draw_dropdown(self, W, H):
        if not self.active_dropdown:
            return
        spec = self.dropdown_specs[self.active_dropdown]
        sx = W / self.DESIGN_W
        sy = H / self.DESIGN_H
        x1, y1, x2, y2 = spec["box"]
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
            fill = "#56d3e8" if self.stock_value == option else "#6edeee"
            rect = self.canvas.create_rectangle(panel_x1 + 6, oy1, panel_x2 - 6, oy2, fill=fill, outline="")
            txt = self.canvas.create_text((panel_x1 + panel_x2) / 2, (oy1 + oy2) / 2, text=option, fill="#17345e", font=("Georgia", max(10, int(13 * sx)), "bold"))
            for item in (rect, txt):
                self.canvas.tag_bind(item, "<Button-1>", lambda e, value=option: self._set_stock_value(value))
                self.canvas.tag_bind(item, "<Enter>", lambda e: self.canvas.config(cursor="hand2"))
                self.canvas.tag_bind(item, "<Leave>", lambda e: self.canvas.config(cursor=""))

    def _set_stock_value(self, value):
        self.stock_value = value
        self.active_dropdown = None
        self._redraw(self.canvas.winfo_width(), self.canvas.winfo_height())

    def _bind_regions(self, W, H):
        sx = W / self.DESIGN_W
        sy = H / self.DESIGN_H
        self._click_region(28, 25, 250, 137, sx, sy, self.on_show_home)
        self._click_region(1210, 22, 1287, 136, sx, sy, lambda: self._show_info_popup("Account", ["Account can be connected later."]))
        self._click_region(1008, 321, 1148, 347, sx, sy, lambda: self._toggle_dropdown("stock"))
        self._click_region(1008, 362, 1148, 388, sx, sy, self._new_entry)
        self._click_region(1008, 402, 1148, 428, sx, sy, self._view_selected_game)
        self._click_region(893, 490, 1169, 558, sx, sy, self._confirm_inventory)

        for game in self.games:
            gx1, gy1, gx2, gy2 = game["card"]
            ux1, uy1, ux2, uy2 = game["update"]
            rx1, ry1, rx2, ry2 = game["remove"]
            self._click_region(gx1, gy1, gx2, gy2, sx, sy, lambda g=game: self._select_game(g))
            self._click_region(ux1, uy1, ux2, uy2, sx, sy, lambda g=game: self._show_info_popup("Update", [f"Update {g['name']} can be connected later."]))
            self._click_region(rx1, ry1, rx2, ry2, sx, sy, lambda g=game: self._show_info_popup("Remove", [f"{g['name']} removed from inventory."]))

    def _click_region(self, x1, y1, x2, y2, sx, sy, command):
        hit = self.canvas.create_rectangle(x1 * sx, y1 * sy, x2 * sx, y2 * sy, outline="", fill="")
        self.canvas.tag_bind(hit, "<Button-1>", lambda e, cb=command: cb())
        self.canvas.tag_bind(hit, "<Enter>", lambda e: self.canvas.config(cursor="hand2"))
        self.canvas.tag_bind(hit, "<Leave>", lambda e: self.canvas.config(cursor=""))

    def _toggle_dropdown(self, attr_name):
        self.active_dropdown = None if self.active_dropdown == attr_name else attr_name
        self._redraw(self.canvas.winfo_width(), self.canvas.winfo_height())

    def _select_game(self, game):
        self.active_dropdown = None
        self.selected_game = game
        self._show_info_popup("Game Details", [game["name"], f"Price: {game['price']}"])

    def _new_entry(self):
        self.active_dropdown = None
        self._show_info_popup("New Entry", ["New inventory entry can be connected later."])

    def _view_selected_game(self):
        self.active_dropdown = None
        if not self.selected_game:
            self._show_info_popup("View Game", ["Select a game card first."])
            return
        self._show_info_popup("View Game", [self.selected_game["name"], f"Price: {self.selected_game['price']}"])

    def _confirm_inventory(self):
        self._sync_search_value()
        self.active_dropdown = None
        self.on_show_league_bookings()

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
    root.title("Calico Inventory")
    root.geometry(f"{WIN_W}x{WIN_H}")
    root.minsize(MIN_W, MIN_H)
    screen = InventoryWindowPage(root)
    screen.canvas.pack(fill="both", expand=True)
    root.mainloop()
