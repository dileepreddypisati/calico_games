# =============================================================
#  Calico Games — Browse Games Page  (performance rewrite)
#  Key changes:
#    - Filter sidebar is a persistent tk.Frame — never destroyed
#    - Card grid is the ONLY thing rebuilt on filter change
#    - DB load is cached — only fetched once, not on every visit
#    - Background thread loads DB so UI never freezes
# =============================================================

from pathlib import Path
import tkinter as tk
import threading
from PIL import Image, ImageTk
from utils import ResizableScreen, WIN_W, WIN_H, MIN_W, MIN_H
import session

HERE         = Path(__file__).resolve().parent
BROWSE_IMAGE = HERE / "Browse_Games_Page.png"

# colours
C_BG       = "#0b1123"
C_SIDEBAR  = "#0f1e38"
C_CARD     = "#1a2c4e"
C_BORDER   = "#2a4070"
C_TITLE    = "#9be9ff"
C_PRICE    = "#f8c059"
C_BADGE_BG = "#2a4070"
C_BADGE_FG = "#aaddff"
C_BTN_CART = "#f8c059"
C_BTN_WISH = "#f08aae"
C_TXT      = "#224766"
C_OOS      = "#ff5555"
C_LOW      = "#ff9900"
C_GOLD     = "#f8c059"
C_FILTER   = "#56d3e8"
C_FILTER_FG= "#17345e"
C_SEL      = "#f8c059"   # selected filter button
C_UNSEL    = "#56d3e8"   # unselected filter button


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

        self._photo             = None
        self._bg_image_obj      = None   # keep reference
        self._header_photo_size = (0, 0) # (w, h) of last rendered header
        self._search_after_id   = None   # debounce timer for search

        # Filter state
        self.search_value    = ""
        self.genre_values    = set()   # empty = all; multi-select
        self.platform_values = set()   # empty = all; multi-select
        self.price_values    = set()   # empty = all; multi-select
        self.sort_value      = "A → Z"

        # Data — cached, never re-fetched unless explicitly told to
        self.all_games      = []
        self.filtered_games = []
        self._games_loaded  = False   # True once DB fetch succeeded
        self._loading       = False   # True while background thread runs

        # Unique values for filter buttons (populated after games load)
        self._genres    = []
        self._platforms = []

        # Persistent UI frames — built ONCE, survive redraws
        self._sidebar_frame  = None
        self._grid_frame     = None
        self._inner_canvas   = None
        self._cards_frame    = None
        self._search_var     = tk.StringVar()
        self._count_var      = tk.StringVar(value="")
        self._status_var     = tk.StringVar(value="Loading games…")

        # Filter button references so we can change their bg without rebuilding
        self._genre_btns    = {}
        self._platform_btns = {}
        self._price_btns    = {}
        self._sort_btns     = {}

        self._ui_built = False   # True once sidebar+grid frames exist

    # ── Public API ────────────────────────────────────────────

    def set_games(self, db_games: list):
        """Called from main after DB fetch. Caches and displays."""
        self.all_games      = db_games
        self._games_loaded  = True
        self._loading       = False
        self._genres    = sorted({g.get("Genre","")    for g in db_games if g.get("Genre")})
        self._platforms = sorted({g.get("Platform","") for g in db_games if g.get("Platform")})
        self._apply_filters(rebuild_sidebar=True)

    def start_background_load(self):
        """Fetch games from DB in a background thread — UI stays responsive."""
        if self._games_loaded or self._loading:
            return
        self._loading = True
        self._status_var.set("Loading games from database…")

        def _fetch():
            try:
                from calico_functions import get_all_games
                games = get_all_games()
                # Schedule UI update on main thread
                self.root.after(0, lambda: self.set_games(games))
            except Exception as e:
                self.root.after(0, lambda: self._status_var.set(
                    f"Could not load games: {e}"))
                self._loading = False

        t = threading.Thread(target=_fetch, daemon=True)
        t.start()

    # ── ResizableScreen.build — called on every resize ────────

    def build(self, W, H):
        """
        On first call: build the full layout.
        On resize: just redraw the background image and reposition frames.
        Never destroy and recreate the sidebar or card widgets.
        """
        sx = W / self.DESIGN_W
        sy = H / self.DESIGN_H

        self.canvas.configure(bg=C_BG)

        # ── Background header image (top strip) ───────────────
        if BROWSE_IMAGE.exists() and self._bg_image_obj is None:
            self._bg_image_obj = Image.open(BROWSE_IMAGE)
        if self._bg_image_obj:
            header_h_design = 148
            header_h_px     = max(1, int(header_h_design * sy))
            header_w_px     = max(1, W)
            # Only re-render when size actually changes
            if (header_w_px, header_h_px) != self._header_photo_size:
                crop = self._bg_image_obj.crop(
                    (0, 0, self._bg_image_obj.width, header_h_design))
                resized = crop.resize((header_w_px, header_h_px), Image.LANCZOS)
                self._photo = ImageTk.PhotoImage(resized)
                self._header_photo_size = (header_w_px, header_h_px)
            self.canvas.create_image(0, 0, anchor="nw", image=self._photo)
        else:
            self.canvas.create_rectangle(0, 0, W, int(148*sy),
                                         fill="#0f1e38", outline="")

        # ── Header nav hit regions ────────────────────────────
        self._bind_header(sx, sy)

        # ── Build persistent frames once ──────────────────────
        if not self._ui_built:
            self._build_persistent_ui()
            self._ui_built = True

        # ── Position frames on canvas ─────────────────────────
        header_h = max(1, int(148 * sy))
        available_h = H - header_h
        sidebar_w   = max(240, int(280 * sx))
        grid_w      = W - sidebar_w - 4

        self.canvas.create_window(
            W - sidebar_w, header_h,
            anchor="nw", window=self._sidebar_frame,
            width=sidebar_w, height=available_h)

        self.canvas.create_window(
            0, header_h,
            anchor="nw", window=self._grid_frame,
            width=grid_w, height=available_h)

        # Kick off background load if not yet done
        if not self._games_loaded and not self._loading:
            self.root.after(100, self.start_background_load)

    # ── Build sidebar ONCE ────────────────────────────────────

    def _build_persistent_ui(self):
        """Create sidebar and grid frames — called exactly once."""
        self._build_sidebar()
        self._build_grid_shell()

    def _build_sidebar(self):
        sb = tk.Frame(self.canvas, bg=C_SIDEBAR,
                      highlightthickness=1,
                      highlightbackground=C_BORDER)
        self._sidebar_frame = sb

        # Scrollable interior
        inner = tk.Canvas(sb, bg=C_SIDEBAR, highlightthickness=0)
        vsb   = tk.Scrollbar(sb, orient="vertical", command=inner.yview,
                              bg=C_SIDEBAR, troughcolor=C_SIDEBAR)
        inner.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")
        inner.pack(side="left", fill="both", expand=True)

        content = tk.Frame(inner, bg=C_SIDEBAR)
        win     = inner.create_window(0, 0, anchor="nw", window=content)

        def _update(e=None):
            inner.configure(scrollregion=inner.bbox("all"))
            inner.itemconfig(win, width=inner.winfo_width())
        content.bind("<Configure>", _update)
        inner.bind("<Configure>",   _update)

        def _wheel(e):
            inner.yview_scroll(int(-1*(e.delta/120)), "units")
        for w in [inner, content, sb]:
            w.bind("<MouseWheel>", _wheel)

        SECT  = dict(bg=C_SIDEBAR, fg=C_TITLE,
                     font=("Georgia",11,"bold"))
        PAD   = dict(padx=10, pady=(10,4))

        # ── Search ────────────────────────────────────────────
        tk.Label(content, text="🔍  Search", **SECT).pack(fill="x", **PAD)
        search_e = tk.Entry(content, textvariable=self._search_var,
                            bg=C_FILTER, fg=C_FILTER_FG,
                            relief="flat", bd=0,
                            insertbackground=C_FILTER_FG,
                            font=("Georgia",11,"bold"))
        search_e.pack(fill="x", padx=10, pady=(0,6), ipady=5)

        def _on_search(*_):
            if self._search_after_id is not None:
                try: self.root.after_cancel(self._search_after_id)
                except Exception: pass
            self._search_after_id = self.root.after(300, self._apply_filters)

        self._search_var.trace_add("write", _on_search)

        # ── Sort ──────────────────────────────────────────────
        tk.Label(content, text="↕  Sort By", **SECT).pack(fill="x", **PAD)
        sort_frame = tk.Frame(content, bg=C_SIDEBAR)
        sort_frame.pack(fill="x", padx=10, pady=(0,6))
        for opt in ["A → Z","Z → A","Price ↑","Price ↓"]:
            bg  = C_SEL if self.sort_value == opt else C_UNSEL
            btn = tk.Button(sort_frame, text=opt, bg=bg, fg=C_TXT,
                            relief="flat", bd=0, cursor="hand2",
                            font=("Georgia",8,"bold"),
                            command=lambda v=opt: self._set_sort(v))
            btn.pack(fill="x", pady=1, ipady=3)
            self._sort_btns[opt] = btn

        # ── Genre ─────────────────────────────────────────────
        tk.Label(content, text="🎮  Genre", **SECT).pack(fill="x", **PAD)
        self._genre_frame = tk.Frame(content, bg=C_SIDEBAR)
        self._genre_frame.pack(fill="x", padx=10, pady=(0,6))

        # ── Platform ──────────────────────────────────────────
        tk.Label(content, text="🖥  Platform", **SECT).pack(fill="x", **PAD)
        self._platform_frame = tk.Frame(content, bg=C_SIDEBAR)
        self._platform_frame.pack(fill="x", padx=10, pady=(0,6))

        # ── Price ─────────────────────────────────────────────
        tk.Label(content, text="💲  Price Range", **SECT).pack(fill="x", **PAD)
        price_frame = tk.Frame(content, bg=C_SIDEBAR)
        price_frame.pack(fill="x", padx=10, pady=(0,6))
        for opt in ["(All)","$0–$10","$10–$30","$30–$60","$60+"]:
            sel = (not self.price_values and opt == "(All)") or opt in self.price_values
            btn = tk.Button(price_frame, text=opt, bg=C_SEL if sel else C_UNSEL, fg=C_TXT,
                            relief="flat", bd=0, cursor="hand2",
                            font=("Georgia",9,"bold"),
                            command=lambda v=opt: self._set_price(v))
            btn.pack(fill="x", pady=1, ipady=3)
            self._price_btns[opt] = btn

        # ── Clear + count ──────────────────────────────────────
        tk.Frame(content, bg=C_BORDER, height=1).pack(fill="x", padx=10, pady=6)
        tk.Button(content, text="✕  Clear All Filters",
                  bg="#ff5555", fg="#ffffff", relief="flat", bd=0,
                  cursor="hand2", font=("Georgia",9,"bold"),
                  command=self._clear_filters).pack(
                  fill="x", padx=10, pady=(0,4), ipady=4)
        tk.Label(content, textvariable=self._count_var,
                 bg=C_SIDEBAR, fg="#7799bb",
                 font=("Georgia",9)).pack(pady=(0,6))
        tk.Label(content, textvariable=self._status_var,
                 bg=C_SIDEBAR, fg="#aaccee",
                 font=("Georgia",8), wraplength=220,
                 justify="center").pack(pady=(0,10))

    def _build_grid_shell(self):
        """Build the scrollable card area shell — cards added/removed separately."""
        shell = tk.Frame(self.canvas, bg=C_BG)
        self._grid_frame = shell

        inner = tk.Canvas(shell, bg=C_BG, highlightthickness=0)
        vsb   = tk.Scrollbar(shell, orient="vertical", command=inner.yview,
                              bg=C_BG, troughcolor=C_BG)
        inner.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")
        inner.pack(side="left", fill="both", expand=True)
        self._inner_canvas = inner

        cards = tk.Frame(inner, bg=C_BG)
        self._cards_frame = cards
        win = inner.create_window(0, 0, anchor="nw", window=cards)

        def _update(e=None):
            inner.configure(scrollregion=inner.bbox("all"))
            inner.itemconfig(win, width=inner.winfo_width())
        cards.bind("<Configure>", _update)
        inner.bind("<Configure>",  _update)

        def _wheel(e):
            inner.yview_scroll(int(-1*(e.delta/120)), "units")
        for w in [inner, cards, shell]:
            w.bind("<MouseWheel>", _wheel)
        self._grid_wheel = _wheel   # save for binding new cards

    # ── Populate genre/platform buttons after games load ──────

    def _refresh_filter_buttons(self):
        """Rebuild genre and platform button sets (only when game list changes)."""
        # Genre
        for w in self._genre_frame.winfo_children():
            w.destroy()
        self._genre_btns.clear()
        for opt in ["(All)"] + list(self._genres):
            sel = (not self.genre_values and opt == "(All)") or opt in self.genre_values
            btn = tk.Button(self._genre_frame, text=opt,
                            bg=C_SEL if sel else C_UNSEL, fg=C_TXT,
                            relief="flat", bd=0, cursor="hand2",
                            font=("Georgia",9,"bold"),
                            command=lambda v=opt: self._set_genre(v))
            btn.pack(fill="x", pady=1, ipady=3)
            self._genre_btns[opt] = btn

        # Platform
        for w in self._platform_frame.winfo_children():
            w.destroy()
        self._platform_btns.clear()
        for opt in ["(All)"] + list(self._platforms):
            sel = (not self.platform_values and opt == "(All)") or opt in self.platform_values
            btn = tk.Button(self._platform_frame, text=opt,
                            bg=C_SEL if sel else C_UNSEL, fg=C_TXT,
                            relief="flat", bd=0, cursor="hand2",
                            font=("Georgia",9,"bold"),
                            command=lambda v=opt: self._set_platform(v))
            btn.pack(fill="x", pady=1, ipady=3)
            self._platform_btns[opt] = btn

    # ── Filter actions — only update button colours + cards ───

    def _set_sort(self, v):
        self.sort_value = v
        for k, btn in self._sort_btns.items():
            btn.configure(bg=C_SEL if k==v else C_UNSEL)
        self._apply_filters()

    def _set_genre(self, v):
        if v == "(All)":
            self.genre_values.clear()
        elif v in self.genre_values:
            self.genre_values.discard(v)
        else:
            self.genre_values.add(v)
        for k, btn in self._genre_btns.items():
            sel = (not self.genre_values and k == "(All)") or k in self.genre_values
            btn.configure(bg=C_SEL if sel else C_UNSEL)
        self._apply_filters()

    def _set_platform(self, v):
        if v == "(All)":
            self.platform_values.clear()
        elif v in self.platform_values:
            self.platform_values.discard(v)
        else:
            self.platform_values.add(v)
        for k, btn in self._platform_btns.items():
            sel = (not self.platform_values and k == "(All)") or k in self.platform_values
            btn.configure(bg=C_SEL if sel else C_UNSEL)
        self._apply_filters()

    def _set_price(self, v):
        if v == "(All)":
            self.price_values.clear()
        elif v in self.price_values:
            self.price_values.discard(v)
        else:
            self.price_values.add(v)
        for k, btn in self._price_btns.items():
            sel = (not self.price_values and k == "(All)") or k in self.price_values
            btn.configure(bg=C_SEL if sel else C_UNSEL)
        self._apply_filters()

    def _clear_filters(self):
        self.search_value = ""
        self.genre_values.clear()
        self.platform_values.clear()
        self.price_values.clear()
        self.sort_value   = "A → Z"
        self._search_var.set("")
        for k, b in self._sort_btns.items():
            b.configure(bg=C_SEL if k == "A → Z" else C_UNSEL)
        for k, b in self._genre_btns.items():
            b.configure(bg=C_SEL if k == "(All)" else C_UNSEL)
        for k, b in self._platform_btns.items():
            b.configure(bg=C_SEL if k == "(All)" else C_UNSEL)
        for k, b in self._price_btns.items():
            b.configure(bg=C_SEL if k == "(All)" else C_UNSEL)
        self._apply_filters()

    # ── Apply filters — only rebuilds card grid ───────────────

    def _apply_filters(self, rebuild_sidebar=False):
        if not self._ui_built:
            return
        q = self._search_var.get().strip()
        games = list(self.all_games)

        if q:
            ql = q.lower()
            games = [g for g in games if ql in (g.get("Title","") or "").lower()
                     or ql in (g.get("Genre","") or "").lower()
                     or ql in (g.get("Platform","") or "").lower()]
        if self.genre_values:
            games = [g for g in games if g.get("Genre","") in self.genre_values]
        if self.platform_values:
            games = [g for g in games if g.get("Platform","") in self.platform_values]
        if self.price_values:
            games = [g for g in games if any(
                self._price_ok(float(g.get("Price", 0) or 0), r)
                for r in self.price_values)]

        if self.sort_value == "A → Z":
            games.sort(key=lambda g:(g.get("Title","") or "").lower())
        elif self.sort_value == "Z → A":
            games.sort(key=lambda g:(g.get("Title","") or "").lower(), reverse=True)
        elif self.sort_value == "Price ↑":
            games.sort(key=lambda g:float(g.get("Price",0) or 0))
        elif self.sort_value == "Price ↓":
            games.sort(key=lambda g:float(g.get("Price",0) or 0), reverse=True)

        self.filtered_games = games
        self._count_var.set(f"{len(games)} game(s) found")

        if rebuild_sidebar:
            self._refresh_filter_buttons()

        self._rebuild_cards()

    def _price_ok(self, amount, rng):
        if rng == "$0–$10":  return amount <= 10
        if rng == "$10–$30": return 10 < amount <= 30
        if rng == "$30–$60": return 30 < amount <= 60
        if rng == "$60+":    return amount > 60
        return True

    # ── Rebuild only the card grid (fast) ─────────────────────

    def _rebuild_cards(self):
        """Destroy only card children and repopulate — sidebar untouched."""
        if not self._cards_frame:
            return
        for w in self._cards_frame.winfo_children():
            w.destroy()

        COLS  = 3
        self._cards_frame.configure(bg=C_BG)

        if not self._games_loaded and not self.all_games:
            tk.Label(self._cards_frame, text="⏳  Loading games…",
                     bg=C_BG, fg="#7799bb",
                     font=("Georgia",16,"bold")).grid(
                     row=0, column=0, columnspan=COLS, pady=80)
            return

        if not self.filtered_games:
            tk.Label(self._cards_frame,
                     text="No games match your filters.",
                     bg=C_BG, fg="#7799bb",
                     font=("Georgia",16,"bold")).grid(
                     row=0, column=0, columnspan=COLS, pady=80)
            return

        for idx, game in enumerate(self.filtered_games):
            r, c = divmod(idx, COLS)
            self._cards_frame.columnconfigure(c, weight=1)
            self._make_card(self._cards_frame, game, r, c)

        # Bind mousewheel to new children
        def _bind_all(w):
            w.bind("<MouseWheel>", self._grid_wheel)
            for child in w.winfo_children():
                _bind_all(child)
        self._cards_frame.after(20, lambda: _bind_all(self._cards_frame))

        # Scroll back to top
        if self._inner_canvas:
            self._inner_canvas.yview_moveto(0)

    def _make_card(self, parent, game, row, col):
        title   = (game.get("Title") or "")[:26]
        price   = float(game.get("Price") or 0)
        genre   = game.get("Genre","")
        platform= game.get("Platform","")
        stock   = game.get("Stock_Quantity", 99)
        in_wish = self.is_in_wishlist(game)

        card = tk.Frame(parent, bg=C_CARD,
                        highlightthickness=1,
                        highlightbackground=C_BORDER)
        card.grid(row=row, column=col, padx=5, pady=5, sticky="nsew")

        # Stock strip
        strip = C_OOS if stock==0 else (C_LOW if stock<=5 else "#1a3a6a")
        tk.Frame(card, bg=strip, height=4).pack(fill="x")

        tk.Label(card, text=title, bg=C_CARD, fg=C_TITLE,
                 font=("Georgia",11,"bold"),
                 wraplength=180, justify="left",
                 anchor="w").pack(anchor="w", padx=8, pady=(6,2))

        tk.Label(card, text=f"${price:.2f}", bg=C_CARD, fg=C_PRICE,
                 font=("Georgia",14,"bold")).pack(anchor="w", padx=8)

        if stock == 0:
            tk.Label(card,text="OUT OF STOCK",bg=C_CARD,fg=C_OOS,
                     font=("Georgia",8,"bold")).pack(anchor="w",padx=8)
        elif stock <= 5:
            tk.Label(card,text=f"Only {stock} left!",bg=C_CARD,fg=C_LOW,
                     font=("Georgia",8,"bold")).pack(anchor="w",padx=8)
        else:
            tk.Label(card,text=f"In Stock ({stock})",bg=C_CARD,fg="#55cc55",
                     font=("Georgia",8,"bold")).pack(anchor="w",padx=8)

        badges = tk.Frame(card, bg=C_CARD)
        badges.pack(anchor="w", padx=6, pady=3)
        for badge in [genre, platform]:
            if badge:
                tk.Label(badges, text=badge, bg=C_BADGE_BG, fg=C_BADGE_FG,
                         font=("Georgia",7), padx=3, pady=1).pack(
                         side="left", padx=2)

        btns = tk.Frame(card, bg=C_CARD)
        btns.pack(anchor="w", padx=6, pady=(2,8))

        if stock > 0:
            tk.Button(btns, text="🛒 Cart",
                      bg=C_BTN_CART, fg=C_TXT,
                      relief="flat", bd=0, cursor="hand2",
                      font=("Georgia",8,"bold"),
                      command=lambda g=game: self._add_to_cart(g)
                      ).pack(side="left", padx=(0,4), ipady=4, ipadx=6)

        wish_txt = "♥" if in_wish else "♡"
        wish_bg  = "#dd6688" if in_wish else C_BTN_WISH
        tk.Button(btns, text=wish_txt,
                  bg=wish_bg, fg="#2f2955",
                  relief="flat", bd=0, cursor="hand2",
                  font=("Georgia",10,"bold"),
                  command=lambda g=game: self._toggle_wish(g)
                  ).pack(side="left", ipady=4, ipadx=8)

    # ── Actions ───────────────────────────────────────────────

    def _add_to_cart(self, game):
        cid = session.get_customer_id()
        if not cid:
            self._msg("Please log in as a customer to add to cart."); return
        gid = game.get("Game_ID")
        if not gid:
            self._msg("This game cannot be added (no ID)."); return
        from calico_functions import add_to_cart
        ok, msg = add_to_cart(cid, gid, 1)
        self._msg(msg)

    def _toggle_wish(self, game):
        cid = session.get_customer_id()
        if not cid:
            self._msg("Please log in to manage your wishlist."); return
        added = self.on_toggle_wishlist(game)
        t = game.get("Title","")
        self._msg(f'"{t}" {"added to" if added else "removed from"} wishlist.')
        self._apply_filters()   # refreshes hearts — only cards rebuild

    # ── Header nav ────────────────────────────────────────────

    def _bind_header(self, sx, sy):
        for x1,y1,x2,y2,cb in [
            (28,25,250,137,   self.on_show_home),
            (671,24,1007,136, self.on_show_book_table),
            (1040,22,1133,136,self.on_show_cart),
            (1134,22,1214,136,self.on_show_wish),
        ]:
            hit = self.canvas.create_rectangle(
                x1*sx,y1*sy,x2*sx,y2*sy, outline="",fill="")
            self.canvas.tag_bind(hit,"<Button-1>",lambda e,c=cb: c())
            self.canvas.tag_bind(hit,"<Enter>",   lambda e: self.canvas.config(cursor="hand2"))
            self.canvas.tag_bind(hit,"<Leave>",   lambda e: self.canvas.config(cursor=""))

    def _msg(self, text):
        popup = tk.Toplevel(self.root)
        popup.withdraw()
        popup.transient(self.root)
        popup.resizable(False, False)
        popup.overrideredirect(True)
        popup.configure(bg=C_BORDER)

        outer = tk.Frame(popup, bg=C_SIDEBAR,
                         highlightbackground=C_TITLE,
                         highlightthickness=2)
        outer.pack(fill="both", expand=True, padx=2, pady=2)

        # Title bar
        hdr = tk.Frame(outer, bg=C_BORDER, height=32)
        hdr.pack(fill="x")
        hdr.pack_propagate(False)
        tk.Label(hdr, text="Calico Games",
                 bg=C_BORDER, fg=C_TITLE,
                 font=("Georgia", 10, "bold")).pack(side="left", padx=10)
        tk.Button(hdr, text="✕", command=popup.destroy,
                  bg=C_BORDER, fg=C_GOLD,
                  relief="flat", bd=0, cursor="hand2",
                  font=("Georgia", 11, "bold"),
                  activebackground=C_BORDER,
                  activeforeground=C_OOS).pack(side="right", padx=8)

        # Body
        body = tk.Frame(outer, bg=C_CARD)
        body.pack(fill="both", expand=True, padx=6, pady=(0, 6))

        icon = "✓" if "added" in text.lower() or "success" in text.lower() else "ℹ"
        icon_fg = "#55cc55" if icon == "✓" else C_TITLE
        tk.Label(body, text=icon,
                 bg=C_CARD, fg=icon_fg,
                 font=("Georgia", 22, "bold")).pack(pady=(14, 4))
        tk.Label(body, text=text,
                 bg=C_CARD, fg=C_TITLE,
                 font=("Georgia", 11, "bold"),
                 wraplength=320, justify="center").pack(padx=20, pady=(0, 12))
        tk.Button(body, text="OK", command=popup.destroy,
                  bg=C_GOLD, fg=C_TXT,
                  relief="flat", bd=0, cursor="hand2",
                  font=("Georgia", 10, "bold"), width=10,
                  activebackground=C_GOLD,
                  activeforeground=C_TXT).pack(pady=(0, 14), ipady=5)

        pw, ph = 360, 200
        self.root.update_idletasks()
        rx = self.root.winfo_rootx() + max(0, (self.root.winfo_width()  - pw) // 2)
        ry = self.root.winfo_rooty() + max(0, (self.root.winfo_height() - ph) // 2)
        popup.geometry(f"{pw}x{ph}+{rx}+{ry}")
        popup.deiconify()
        popup.grab_set()
        popup.focus_set()
        popup.bind("<Return>", lambda _: popup.destroy())
        popup.bind("<Escape>", lambda _: popup.destroy())


if __name__ == "__main__":
    root = tk.Tk(); root.title("Browse Games")
    root.geometry(f"{WIN_W}x{WIN_H}"); root.minsize(MIN_W,MIN_H)
    screen = BrowseGamesPage(root)
    screen.canvas.pack(fill="both", expand=True)
    root.mainloop()