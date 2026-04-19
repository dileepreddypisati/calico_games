# =============================================================
#  Calico Games — Add New Game Screen (Admin)
#  File: add_game_page.py
#  Programmatic form — no PNG needed
# =============================================================

import tkinter as tk
from tkinter import ttk
from utils import ResizableScreen, WIN_W, WIN_H, MIN_W, MIN_H, draw_pill
import session

# ── colours matching the Calico theme ────────────────────────
BG        = "#0b1123"
PANEL     = "#0f1e38"
BORDER    = "#2a4070"
GOLD      = "#f8c059"
INPUT_BG  = "#E8F25E"
INPUT_FG  = "#224766"
TITLE_CLR = "#9be9ff"
BTN_CLR   = "#f8c059"
ERROR_CLR = "#ff5555"
OK_CLR    = "#55dd55"


class AddGamePage(ResizableScreen):
    DESIGN_W = 1294
    DESIGN_H = 750

    def __init__(self, root, on_show_home=None):
        super().__init__(root)
        self.on_show_home = on_show_home or (lambda: None)
        self._photo       = None
        # These are populated from DB when the page is shown
        self._genres    = []   # list of {"Genre_ID":…,"Name":…}
        self._platforms = []   # list of {"Platform_ID":…,"Name":…}

    def load_dropdowns(self):
        """Call before showing the page to load Genre/Platform from DB."""
        from calico_functions import get_genres, get_platforms
        self._genres    = get_genres()
        self._platforms = get_platforms()

    def build(self, W, H):
        self.canvas.configure(bg=BG)
        self.canvas.create_rectangle(0, 0, W, H, fill=BG, outline="")

        sx = W / self.DESIGN_W
        sy = H / self.DESIGN_H

        # ── Header bar ────────────────────────────────────────
        self.canvas.create_rectangle(0, 0, W, int(60*sy),
                                     fill=PANEL, outline="")
        self.canvas.create_text(int(W/2), int(30*sy),
                                text="➕  Add New Game",
                                font=("Georgia", max(16, int(22*sx)), "bold"),
                                fill=GOLD)

        # Back button
        bx1,by1 = int(16*sx),int(12*sy)
        bx2,by2 = bx1+int(110*sx), by1+int(36*sy)
        draw_pill(self.canvas, bx1,by1,bx2,by2, fill="#1a2c5b")
        self.canvas.create_text((bx1+bx2)/2,(by1+by2)/2,
                                text="← Back",
                                font=("Georgia", max(9,int(12*sx)),"bold"),
                                fill=GOLD)
        self._back_region = (bx1,by1,bx2,by2)

        # ── Scrollable form ───────────────────────────────────
        form_y    = int(68*sy)
        form_h    = int(H - form_y - 8)
        form_w    = min(int(700*sx), W-40)
        form_x    = (W - form_w) // 2

        container = tk.Frame(self.canvas, bg=PANEL,
                             highlightthickness=1,
                             highlightbackground=BORDER)
        self.canvas.create_window(form_x, form_y, anchor="nw",
                                  window=container,
                                  width=form_w, height=form_h)
        self._widgets.append(container)

        inner = tk.Canvas(container, bg=PANEL, highlightthickness=0)
        vsb   = tk.Scrollbar(container, orient="vertical",
                              command=inner.yview,
                              bg=PANEL, troughcolor=PANEL)
        inner.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")
        inner.pack(side="left", fill="both", expand=True)

        form = tk.Frame(inner, bg=PANEL)
        win  = inner.create_window(0, 0, anchor="nw", window=form)

        def _update_scroll(e=None):
            inner.configure(scrollregion=inner.bbox("all"))
            inner.itemconfig(win, width=inner.winfo_width())
        form.bind("<Configure>",  _update_scroll)
        inner.bind("<Configure>", _update_scroll)

        def _wheel(e):
            inner.yview_scroll(int(-1*(e.delta/120)), "units")
        for w in [inner, form, container]:
            w.bind("<MouseWheel>", _wheel)

        # ── Form fields ───────────────────────────────────────
        LABEL_KW = dict(bg=PANEL, fg=GOLD,
                        font=("Georgia", max(9,int(11*sx)),"bold"), anchor="w")
        ENTRY_KW = dict(bg=INPUT_BG, fg=INPUT_FG, relief="flat", bd=0,
                        font=("Georgia", max(10,int(12*sx))),
                        insertbackground=INPUT_FG,
                        highlightthickness=1,
                        highlightbackground="#c8d860",
                        highlightcolor=GOLD)

        pad = dict(padx=20, pady=(8,0))
        fields = {}

        def _row(parent, key, label, is_text=False, is_combo=False,
                 combo_values=None):
            tk.Label(parent, text=label, **LABEL_KW).pack(
                fill="x", **pad)
            if is_combo:
                var = tk.StringVar()
                cb  = ttk.Combobox(parent, textvariable=var,
                                   values=combo_values or [],
                                   state="readonly",
                                   font=("Georgia", max(9,int(11*sx))))
                cb.pack(fill="x", padx=20, pady=(2,0), ipady=4)
                fields[key] = var
                return
            if is_text:
                e = tk.Text(parent, bg=INPUT_BG, fg=INPUT_FG,
                            relief="flat", bd=0,
                            font=("Georgia", max(10,int(12*sx))),
                            insertbackground=INPUT_FG,
                            height=4, wrap="word",
                            highlightthickness=1,
                            highlightbackground="#c8d860",
                            highlightcolor=GOLD)
                e.pack(fill="x", padx=20, pady=(2,0))
                fields[key] = e
                return
            e = tk.Entry(parent, **ENTRY_KW)
            e.pack(fill="x", padx=20, pady=(2,0), ipady=6)
            fields[key] = e

        genre_names    = [g["Name"]   for g in self._genres]
        platform_names = [p["Name"]   for p in self._platforms]

        _row(form, "title",         "Game Title *")
        _row(form, "genre",         "Genre *",         is_combo=True, combo_values=genre_names)
        _row(form, "platform",      "Platform *",      is_combo=True, combo_values=platform_names)
        _row(form, "price",         "Price ($) *  e.g. 59.99")
        _row(form, "release_date",  "Release Date (YYYY-MM-DD)  e.g. 2024-03-15")
        _row(form, "age_rating",    "Age Rating  e.g. E, T, M, AO")
        _row(form, "developer",     "Developer")
        _row(form, "publisher",     "Publisher")
        _row(form, "description",   "Description", is_text=True)
        _row(form, "initial_stock", "Initial Stock Quantity *  e.g. 50")
        _row(form, "reorder_level", "Reorder Level  e.g. 10")

        # ── Status / Error label ──────────────────────────────
        status_var = tk.StringVar(value="")
        status_lbl = tk.Label(form, textvariable=status_var,
                              bg=PANEL, fg=ERROR_CLR,
                              font=("Georgia", max(9,int(10*sx)),"bold"),
                              wraplength=form_w-40, justify="center")
        status_lbl.pack(pady=(12,0))

        # ── Submit button ─────────────────────────────────────
        def _submit():
            status_var.set("")
            status_lbl.config(fg=ERROR_CLR)

            title   = fields["title"].get().strip()
            price_s = fields["price"].get().strip()
            stock_s = fields["initial_stock"].get().strip()
            reorder = fields["reorder_level"].get().strip() or "10"

            genre_name    = fields["genre"].get()
            platform_name = fields["platform"].get()

            desc_widget = fields["description"]
            description = desc_widget.get("1.0","end-1c").strip() if isinstance(desc_widget, tk.Text) else desc_widget.get().strip()

            # Basic validation
            if not title:
                status_var.set("⚠ Game title is required."); return
            if not genre_name:
                status_var.set("⚠ Please select a Genre."); return
            if not platform_name:
                status_var.set("⚠ Please select a Platform."); return
            try:
                price = float(price_s)
                if price < 0: raise ValueError
            except:
                status_var.set("⚠ Price must be a valid positive number."); return
            try:
                stock = int(stock_s)
                if stock < 0: raise ValueError
            except:
                status_var.set("⚠ Initial stock must be a whole number ≥ 0."); return

            # Lookup IDs
            genre_id    = next((g["Genre_ID"]    for g in self._genres    if g["Name"]==genre_name),    None)
            platform_id = next((p["Platform_ID"] for p in self._platforms if p["Name"]==platform_name), None)

            if not genre_id or not platform_id:
                status_var.set("⚠ Invalid Genre or Platform selection."); return

            staff_id = session.get_staff_id()
            if not staff_id:
                status_var.set("⚠ You must be logged in as Admin."); return

            release_date = fields["release_date"].get().strip() or None
            age_rating   = fields["age_rating"].get().strip()   or None
            developer    = fields["developer"].get().strip()    or None
            publisher    = fields["publisher"].get().strip()    or None

            from calico_functions import add_game
            ok, msg = add_game(
                title=title, genre_id=genre_id, platform_id=platform_id,
                release_date=release_date, age_rating=age_rating,
                price=price, developer=developer, publisher=publisher,
                description=description or None,
                initial_stock=stock, reorder_level=int(reorder),
                staff_id=staff_id,
            )
            if ok:
                status_lbl.config(fg=OK_CLR)
                status_var.set("✓ " + msg)
                _clear_form()
            else:
                status_var.set("⚠ " + msg)

        def _clear_form():
            for key, widget in fields.items():
                if isinstance(widget, tk.StringVar):
                    widget.set("")
                elif isinstance(widget, tk.Text):
                    widget.delete("1.0","end")
                else:
                    widget.delete(0,"end")

        btn_row = tk.Frame(form, bg=PANEL)
        btn_row.pack(pady=(12,20))
        tk.Button(btn_row, text="➕  Add Game to Database",
                  bg=BTN_CLR, fg=INPUT_FG,
                  relief="flat", bd=0, cursor="hand2",
                  font=("Georgia", max(11,int(14*sx)),"bold"), width=24,
                  activebackground="#e0a835", activeforeground=INPUT_FG,
                  command=_submit).pack(ipady=8, side="left", padx=(0,8))

        tk.Button(btn_row, text="Clear",
                  bg="#3a5080", fg="#ffffff",
                  relief="flat", bd=0, cursor="hand2",
                  font=("Georgia", max(9,int(11*sx)),"bold"), width=8,
                  activebackground="#4a6090", activeforeground="#ffffff",
                  command=_clear_form).pack(ipady=8, side="left")

        # ── Canvas click for back button ──────────────────────
        self.canvas.bind("<Button-1>", self._on_click)
        self.canvas.bind("<Motion>",   self._on_motion)

    def _on_click(self, event):
        if self._back_region:
            x1,y1,x2,y2 = self._back_region
            if x1<=event.x<=x2 and y1<=event.y<=y2:
                self.on_show_home()

    def _on_motion(self, event):
        if self._back_region:
            x1,y1,x2,y2 = self._back_region
            if x1<=event.x<=x2 and y1<=event.y<=y2:
                self.canvas.config(cursor="hand2"); return
        self.canvas.config(cursor="")


if __name__ == "__main__":
    root = tk.Tk(); root.title("Add New Game")
    root.geometry(f"{WIN_W}x{WIN_H}"); root.minsize(MIN_W,MIN_H)
    screen = AddGamePage(root)
    screen.canvas.pack(fill="both", expand=True)
    root.mainloop()
