# =============================================================
#  Calico Games — Browse Games Page
#  Scrollable grid, working filters, sort, Add to Cart / Wishlist
# =============================================================

from pathlib import Path
import tkinter as tk
from PIL import Image, ImageTk
from utils import ResizableScreen, WIN_W, WIN_H, MIN_W, MIN_H
import session

HERE         = Path(__file__).resolve().parent
BROWSE_IMAGE = HERE / "Browse_Games_Page.png"

# Static fallback games (used before DB loads)
STATIC_GAMES = [
    {"Game_ID":None,"Title":"GOD OF WAR",    "Price":25.00,"Genre":"Action",   "Platform":"PS5",   "Stock_Quantity":10},
    {"Game_ID":None,"Title":"Spiderman 2",   "Price":60.00,"Genre":"Action",   "Platform":"PS5",   "Stock_Quantity":8},
    {"Game_ID":None,"Title":"Phasmophobia",  "Price":10.00,"Genre":"Horror",   "Platform":"PC",    "Stock_Quantity":15},
    {"Game_ID":None,"Title":"Mariokart",     "Price":5.00, "Genre":"Adventure","Platform":"Switch","Stock_Quantity":20},
    {"Game_ID":None,"Title":"FIFA",          "Price":30.00,"Genre":"Sports",   "Platform":"PS5",   "Stock_Quantity":5},
    {"Game_ID":None,"Title":"Stardew Valley","Price":30.00,"Genre":"Adventure","Platform":"PC",    "Stock_Quantity":12},
]

# Colours
C_BG       = "#0b1123"
C_CARD     = "#1a2c4e"
C_CARD_H   = "#253d6a"
C_TITLE    = "#9be9ff"
C_PRICE    = "#f8c059"
C_BADGE_BG = "#2a4070"
C_BADGE_FG = "#aaddff"
C_BTN_CART = "#f8c059"
C_BTN_WISH = "#f08aae"
C_TXT      = "#224766"
C_OOS      = "#ff5555"
C_LOW      = "#ff9900"
C_PANEL    = "#0f1e38"
C_BORDER   = "#2a4070"
C_FILTER_BG= "#56d3e8"
C_FILTER_FG= "#17345e"


class BrowseGamesPage(ResizableScreen):
    DESIGN_W = 1294
    DESIGN_H = 750

    def __init__(self, root, on_show_home=None, on_show_checkout=None,
                 on_show_book_table=None, on_show_cart=None,
                 on_show_wish=None, on_toggle_wishlist=None, is_in_wishlist=None):
        super().__init__(root)
        self.on_show_home       = on_show_home       or (lambda: None)
        self.on_show_checkout   = on_show_checkout   or (lambda: None)
        self.on_show_book_table = on_show_book_table or (lambda: None)
        self.on_show_cart       = on_show_cart       or (lambda: None)
        self.on_show_wish       = on_show_wish       or (lambda: None)
        self.on_toggle_wishlist = on_toggle_wishlist or (lambda g: True)
        self.is_in_wishlist     = is_in_wishlist     or (lambda g: False)

        self._photo         = None
        self._inner_canvas  = None  # scrollable area

        # Filter / sort state
        self.search_value   = ""
        self.genre_value    = ""
        self.platform_value = ""
        self.price_value    = ""
        self.sort_value     = "A → Z"
        self.active_dropdown = None

        # All games (DB format: Title, Price, Genre, Platform, Game_ID, Stock_Quantity)
        self.all_games      = list(STATIC_GAMES)
        self.filtered_games = list(self.all_games)

        # Unique filter options (populated when games load)
        self._genres    = ["Action","Horror","Sports","Adventure","RPG","Strategy","Puzzle","Simulation"]
        self._platforms = ["PS5","PC","Switch","Xbox","PS4","Mobile"]

    # ── Public: load from DB ──────────────────────────────────

    def set_games(self, db_games: list):
        self.all_games = db_games
        # Extract unique genres and platforms from DB
        self._genres    = sorted({g.get("Genre","")    for g in db_games if g.get("Genre")})
        self._platforms = sorted({g.get("Platform","") for g in db_games if g.get("Platform")})
        self._apply_filters()

    # ── Build ─────────────────────────────────────────────────

    def build(self, W, H):
        self.canvas.configure(bg=C_BG)

        # Background image (header + filter panel reference)
        if BROWSE_IMAGE.exists():
            img = Image.open(BROWSE_IMAGE).resize((max(1,W), max(1,H)), Image.LANCZOS)
            self._photo = ImageTk.PhotoImage(img)
            self.canvas.create_image(0, 0, anchor="nw", image=self._photo)
        else:
            self.canvas.create_rectangle(0, 0, W, H, fill=C_BG, outline="")

        self._build_filter_panel(W, H)
        self._build_scrollable_grid(W, H)
        self._bind_header(W, H)

    # ── Header navigation ─────────────────────────────────────

    def _bind_header(self, W, H):
        sx = W/self.DESIGN_W; sy = H/self.DESIGN_H
        self._click(28,25,250,137,sx,sy,self.on_show_home)
        self._click(671,24,1007,136,sx,sy,self.on_show_book_table)
        self._click(1040,22,1133,136,sx,sy,self.on_show_cart)
        self._click(1134,22,1214,136,sx,sy,self.on_show_wish)

    # ── Filter / sort panel (right side) ─────────────────────

    def _build_filter_panel(self, W, H):
        sx = W/self.DESIGN_W; sy = H/self.DESIGN_H
        px = 878*sx; pw = 320*sx
        py = 150*sy; ph = H - py - 10*sy

        # Panel background
        self.canvas.create_rectangle(px, py, px+pw, py+ph,
                                     fill=C_PANEL, outline=C_BORDER, width=1)

        y = py + 14*sy
        font_hdr = ("Georgia", max(9, int(13*sx)), "bold")
        font_lbl = ("Georgia", max(8, int(11*sx)), "bold")

        # ── Search ────────────────────────────────────────────
        self.canvas.create_text(px+pw/2, y, text="🔍 SEARCH",
                                fill=C_TITLE, font=font_hdr, anchor="center")
        y += 22*sy
        search_var = tk.StringVar(value=self.search_value)
        search_e = tk.Entry(self.canvas, textvariable=search_var,
                            bg=C_FILTER_BG, fg=C_FILTER_FG,
                            relief="flat", bd=0, insertbackground=C_FILTER_FG,
                            font=("Georgia", max(9,int(12*sx)), "bold"))
        self.canvas.create_window(px+pw/2, y+14*sy, window=search_e,
                                  width=pw-20*sx, height=28*sy)
        self._widgets.append(search_e)

        def _do_search(*_):
            self.search_value = search_var.get().strip()
            self._apply_filters()
        search_e.bind("<KeyRelease>", _do_search)
        search_var.trace_add("write", _do_search)
        y += 40*sy

        # ── Divider helper
        def divider(yy):
            self.canvas.create_line(px+8*sx, yy, px+pw-8*sx, yy,
                                    fill=C_BORDER, width=1)

        divider(y); y += 10*sy

        # ── Sort ──────────────────────────────────────────────
        self.canvas.create_text(px+pw/2, y, text="↕ SORT BY",
                                fill=C_TITLE, font=font_hdr, anchor="center")
        y += 20*sy
        sort_options = ["A → Z", "Z → A", "Price: Low → High", "Price: High → Low"]
        sort_frame = tk.Frame(self.canvas, bg=C_PANEL)
        sort_var   = tk.StringVar(value=self.sort_value)

        def _cols(n): return max(1, int(pw // (n * 80 * sx + 4)))
        btn_w = max(80, int((pw - 16*sx) / 2 - 4))

        sort_inner = tk.Frame(sort_frame, bg=C_PANEL)
        sort_inner.pack()
        for idx, opt in enumerate(sort_options):
            r, c = divmod(idx, 2)
            bg = "#f8c059" if self.sort_value == opt else C_FILTER_BG
            fg = C_TXT
            def _set_sort(v=opt):
                self.sort_value = v
                self._apply_filters()
            tk.Button(sort_inner, text=opt, bg=bg, fg=fg,
                      relief="flat", bd=0, cursor="hand2",
                      font=("Georgia", max(7,int(9*sx)), "bold"),
                      width=12, command=_set_sort).grid(
                      row=r, column=c, padx=2, pady=2, ipady=3)

        self.canvas.create_window(px+pw/2, y+36*sy, window=sort_frame,
                                  width=pw-10*sx, height=78*sy)
        self._widgets.append(sort_frame)
        y += 86*sy; divider(y); y += 10*sy

        # ── Genre filter ──────────────────────────────────────
        self.canvas.create_text(px+pw/2, y, text="🎮 GENRE",
                                fill=C_TITLE, font=font_hdr, anchor="center")
        y += 20*sy
        genre_frame  = tk.Frame(self.canvas, bg=C_PANEL)
        genre_inner  = tk.Frame(genre_frame, bg=C_PANEL)
        genre_inner.pack()
        all_genres = ["(All)"] + list(self._genres)
        for idx, g in enumerate(all_genres):
            r, c = divmod(idx, 3)
            bg = "#f8c059" if (self.genre_value == g or (g=="(All)" and not self.genre_value)) else C_FILTER_BG
            def _set_genre(v=g):
                self.genre_value = "" if v == "(All)" else v
                self._apply_filters()
            tk.Button(genre_inner, text=g, bg=bg, fg=C_TXT,
                      relief="flat", bd=0, cursor="hand2",
                      font=("Georgia", max(7,int(8*sx)),"bold"),
                      width=9, command=_set_genre).grid(
                      row=r, column=c, padx=1, pady=1, ipady=2)
        gh = max(60, (len(all_genres)//3 + 1) * 30)
        self.canvas.create_window(px+pw/2, y+gh/2, window=genre_frame,
                                  width=pw-10*sx, height=gh)
        self._widgets.append(genre_frame)
        y += gh + 8*sy; divider(y); y += 10*sy

        # ── Platform filter ───────────────────────────────────
        self.canvas.create_text(px+pw/2, y, text="🖥 PLATFORM",
                                fill=C_TITLE, font=font_hdr, anchor="center")
        y += 20*sy
        plat_frame = tk.Frame(self.canvas, bg=C_PANEL)
        plat_inner = tk.Frame(plat_frame, bg=C_PANEL)
        plat_inner.pack()
        all_plats = ["(All)"] + list(self._platforms)
        for idx, p in enumerate(all_plats):
            r, c = divmod(idx, 3)
            bg = "#f8c059" if (self.platform_value == p or (p=="(All)" and not self.platform_value)) else C_FILTER_BG
            def _set_plat(v=p):
                self.platform_value = "" if v == "(All)" else v
                self._apply_filters()
            tk.Button(plat_inner, text=p, bg=bg, fg=C_TXT,
                      relief="flat", bd=0, cursor="hand2",
                      font=("Georgia", max(7,int(8*sx)),"bold"),
                      width=9, command=_set_plat).grid(
                      row=r, column=c, padx=1, pady=1, ipady=2)
        ph2 = max(60, (len(all_plats)//3 + 1) * 30)
        self.canvas.create_window(px+pw/2, y+ph2/2, window=plat_frame,
                                  width=pw-10*sx, height=ph2)
        self._widgets.append(plat_frame)
        y += ph2 + 8*sy; divider(y); y += 10*sy

        # ── Price range filter ────────────────────────────────
        self.canvas.create_text(px+pw/2, y, text="💲 PRICE RANGE",
                                fill=C_TITLE, font=font_hdr, anchor="center")
        y += 20*sy
        price_frame = tk.Frame(self.canvas, bg=C_PANEL)
        price_inner = tk.Frame(price_frame, bg=C_PANEL)
        price_inner.pack()
        price_opts  = ["(All)", "$0-$10", "$10-$30", "$30-$60", "$60+"]
        for idx, pr in enumerate(price_opts):
            r, c = divmod(idx, 3)
            bg = "#f8c059" if (self.price_value == pr or (pr=="(All)" and not self.price_value)) else C_FILTER_BG
            def _set_price(v=pr):
                self.price_value = "" if v == "(All)" else v
                self._apply_filters()
            tk.Button(price_inner, text=pr, bg=bg, fg=C_TXT,
                      relief="flat", bd=0, cursor="hand2",
                      font=("Georgia", max(7,int(8*sx)),"bold"),
                      width=9, command=_set_price).grid(
                      row=r, column=c, padx=1, pady=1, ipady=2)
        self.canvas.create_window(px+pw/2, y+34, window=price_frame,
                                  width=pw-10*sx, height=68)
        self._widgets.append(price_frame)

        # ── Clear all button ──────────────────────────────────
        clear_y = y + 76
        clear_btn = tk.Button(self.canvas, text="✕  Clear All Filters",
                              bg="#ff5555", fg="#ffffff",
                              relief="flat", bd=0, cursor="hand2",
                              font=("Georgia", max(8,int(10*sx)),"bold"),
                              command=self._clear_filters)
        self.canvas.create_window(px+pw/2, clear_y, window=clear_btn,
                                  width=pw-20*sx, height=28)
        self._widgets.append(clear_btn)

        # ── Results count ─────────────────────────────────────
        count_y = clear_y + 22
        self.canvas.create_text(px+pw/2, count_y,
                                text=f"{len(self.filtered_games)} game(s) found",
                                fill="#7799bb",
                                font=("Georgia", max(8,int(10*sx))),
                                anchor="center")

    # ── Scrollable game grid (left/center area) ───────────────

    def _build_scrollable_grid(self, W, H):
        sx = W/self.DESIGN_W; sy = H/self.DESIGN_H

        # Game area bounds (left of filter panel, below header)
        gx = int(6*sx);   gy = int(148*sy)
        gw = int(868*sx); gh = int(H - gy - 6*sy)

        # Outer container frame
        container = tk.Frame(self.canvas, bg=C_BG)
        self.canvas.create_window(gx, gy, window=container,
                                  anchor="nw", width=gw, height=gh)
        self._widgets.append(container)

        # Inner scrollable canvas
        inner = tk.Canvas(container, bg=C_BG, highlightthickness=0)
        vsb   = tk.Scrollbar(container, orient="vertical", command=inner.yview,
                              bg=C_PANEL, troughcolor=C_PANEL)
        inner.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")
        inner.pack(side="left", fill="both", expand=True)
        self._inner_canvas = inner

        # Frame for cards inside inner canvas
        cards = tk.Frame(inner, bg=C_BG)
        inner_win = inner.create_window(0, 0, anchor="nw", window=cards)

        # Build cards
        COLS      = 3
        card_w    = max(200, (gw - 30) // COLS)
        card_h    = 200

        for idx, game in enumerate(self.filtered_games):
            r, c = divmod(idx, COLS)
            self._make_card(cards, game, r, c, card_w, card_h, sx)

        if not self.filtered_games:
            tk.Label(cards, text="No games match your filters.",
                     bg=C_BG, fg="#7799bb",
                     font=("Georgia", 16, "bold")).grid(
                     row=0, column=0, columnspan=COLS, pady=60)

        # Update scroll region after layout
        def _update_scroll(event=None):
            inner.configure(scrollregion=inner.bbox("all"))
            inner.itemconfig(inner_win, width=inner.winfo_width())
        cards.bind("<Configure>", _update_scroll)
        inner.bind("<Configure>",  _update_scroll)

        # Mouse wheel scrolling
        def _wheel(event):
            inner.yview_scroll(int(-1*(event.delta/120)), "units")
        for widget in [inner, cards, container]:
            widget.bind("<MouseWheel>", _wheel)
        # Bind all card children too (done after cards are created)
        def _bind_children(w):
            w.bind("<MouseWheel>", _wheel)
            for child in w.winfo_children():
                _bind_children(child)
        cards.after(50, lambda: _bind_children(cards))

    def _make_card(self, parent, game, row, col, card_w, card_h, sx):
        title   = (game.get("Title") or "")[:24]
        price   = float(game.get("Price") or 0)
        genre   = game.get("Genre","")
        platform= game.get("Platform","")
        stock   = game.get("Stock_Quantity", 99)
        game_id = game.get("Game_ID")
        in_wish = self.is_in_wishlist(game)

        # Card frame
        card = tk.Frame(parent, bg=C_CARD, relief="flat", bd=0,
                        highlightthickness=1, highlightbackground=C_BORDER)
        card.grid(row=row, column=col, padx=6, pady=6, sticky="nsew")
        parent.columnconfigure(col, weight=1)

        # Stock indicator strip
        strip_clr = C_OOS if stock==0 else (C_LOW if stock<=5 else "#1a2c4e")
        tk.Frame(card, bg=strip_clr, height=4).pack(fill="x")

        # Title
        tk.Label(card, text=title, bg=C_CARD, fg=C_TITLE,
                 font=("Georgia", max(10,int(12*sx)),"bold"),
                 wraplength=card_w-20, justify="left").pack(
                 anchor="w", padx=10, pady=(8,2))

        # Price
        tk.Label(card, text=f"${price:.2f}", bg=C_CARD, fg=C_PRICE,
                 font=("Georgia", max(13,int(16*sx)),"bold")).pack(anchor="w", padx=10)

        # Stock status
        if stock == 0:
            stock_txt = "OUT OF STOCK"; stock_clr = C_OOS
        elif stock <= 5:
            stock_txt = f"Only {stock} left!"; stock_clr = C_LOW
        else:
            stock_txt = f"In Stock ({stock})"; stock_clr = "#55cc55"
        tk.Label(card, text=stock_txt, bg=C_CARD, fg=stock_clr,
                 font=("Georgia", max(7,int(9*sx)),"bold")).pack(anchor="w", padx=10)

        # Badges row
        badge_row = tk.Frame(card, bg=C_CARD)
        badge_row.pack(anchor="w", padx=8, pady=4)
        for badge in [genre, platform]:
            if badge:
                tk.Label(badge_row, text=badge, bg=C_BADGE_BG, fg=C_BADGE_FG,
                         font=("Georgia", max(7,int(8*sx))),
                         padx=4, pady=1).pack(side="left", padx=2)

        # Buttons
        btn_row = tk.Frame(card, bg=C_CARD)
        btn_row.pack(anchor="w", padx=8, pady=(4,10))

        wish_txt = "♥ Wishlisted" if in_wish else "♡ Wishlist"
        wish_bg  = "#dd6688" if in_wish else C_BTN_WISH

        if stock > 0:
            tk.Button(btn_row, text="🛒 Add to Cart",
                      bg=C_BTN_CART, fg=C_TXT,
                      relief="flat", bd=0, cursor="hand2",
                      font=("Georgia", max(8,int(9*sx)),"bold"),
                      command=lambda g=game: self._add_to_cart(g)
                      ).pack(side="left", padx=(0,4), ipady=4, ipadx=4)
        else:
            tk.Label(btn_row, text="Unavailable", bg=C_CARD, fg="#666666",
                     font=("Georgia", max(8,int(9*sx)))).pack(side="left", padx=(0,4))

        tk.Button(btn_row, text=wish_txt,
                  bg=wish_bg, fg="#2f2955",
                  relief="flat", bd=0, cursor="hand2",
                  font=("Georgia", max(7,int(9*sx)),"bold"),
                  command=lambda g=game: self._toggle_wish(g)
                  ).pack(side="left", ipady=4, ipadx=4)

    # ── Actions ───────────────────────────────────────────────

    def _add_to_cart(self, game):
        customer_id = session.get_customer_id()
        if not customer_id:
            self._popup("Please log in as a customer to add games to cart.")
            return
        game_id = game.get("Game_ID")
        if game_id:
            from calico_functions import add_to_cart
            ok, msg = add_to_cart(customer_id, game_id, 1)
            self._popup(msg)
        else:
            self.on_show_cart()

    def _toggle_wish(self, game):
        customer_id = session.get_customer_id()
        if not customer_id:
            self._popup("Please log in as a customer first.")
            return
        added = self.on_toggle_wishlist(game)
        msg = f'"{game.get("Title","")}" {"added to" if added else "removed from"} wishlist.'
        self._popup(msg)
        self._apply_filters()   # redraw cards to update heart

    def _clear_filters(self):
        self.search_value   = ""
        self.genre_value    = ""
        self.platform_value = ""
        self.price_value    = ""
        self.sort_value     = "A → Z"
        self._apply_filters()

    def _apply_filters(self):
        games = list(self.all_games)

        # Search
        if self.search_value:
            q = self.search_value.lower()
            games = [g for g in games if q in (g.get("Title","") or "").lower()]

        # Genre
        if self.genre_value:
            games = [g for g in games if g.get("Genre","") == self.genre_value]

        # Platform
        if self.platform_value:
            games = [g for g in games if g.get("Platform","") == self.platform_value]

        # Price range
        if self.price_value:
            games = [g for g in games if self._price_ok(float(g.get("Price",0) or 0), self.price_value)]

        # Sort
        if self.sort_value == "A → Z":
            games.sort(key=lambda g: (g.get("Title") or "").lower())
        elif self.sort_value == "Z → A":
            games.sort(key=lambda g: (g.get("Title") or "").lower(), reverse=True)
        elif self.sort_value == "Price: Low → High":
            games.sort(key=lambda g: float(g.get("Price",0) or 0))
        elif self.sort_value == "Price: High → Low":
            games.sort(key=lambda g: float(g.get("Price",0) or 0), reverse=True)

        self.filtered_games = games
        self._redraw(self.canvas.winfo_width(), self.canvas.winfo_height())

    def _price_ok(self, amount, rng):
        if rng == "$0-$10":        return amount <= 10
        if rng == "$10-$30":       return 10 < amount <= 30
        if rng == "$30-$60":       return 30 < amount <= 60
        if rng == "$60+":          return amount > 60
        return True

    def _click(self, x1,y1,x2,y2, sx,sy, cmd):
        hit = self.canvas.create_rectangle(
            x1*sx, y1*sy, x2*sx, y2*sy, outline="", fill="")
        self.canvas.tag_bind(hit, "<Button-1>", lambda e, cb=cmd: cb())
        self.canvas.tag_bind(hit, "<Enter>",    lambda e: self.canvas.config(cursor="hand2"))
        self.canvas.tag_bind(hit, "<Leave>",    lambda e: self.canvas.config(cursor=""))

    def _popup(self, msg):
        from tkinter import messagebox
        messagebox.showinfo("Calico Games", msg, parent=self.root)


if __name__ == "__main__":
    root = tk.Tk()
    root.title("Browse Games")
    root.geometry(f"{WIN_W}x{WIN_H}")
    root.minsize(MIN_W, MIN_H)
    screen = BrowseGamesPage(root)
    screen.canvas.pack(fill="both", expand=True)
    root.mainloop()