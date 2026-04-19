# =============================================================
#  Calico Games — Opening / Role Selection Page
#  File: opening_page.py
#  Shows before login: "Login as Customer" or "Login as Admin"
# =============================================================

from pathlib import Path
import tkinter as tk
from PIL import Image, ImageTk
from utils import ResizableScreen, draw_pill, _ensure_lakki, LF

HERE       = Path(__file__).resolve().parent
BG_IMAGE   = HERE / "bg.png"          # reuse existing bg if present
LAND_IMAGE = HERE / "Landing_Page.png"  # fallback


class OpeningPage(ResizableScreen):
    DESIGN_W = 1294
    DESIGN_H = 750

    BTN_CUSTOMER = (347, 420, 697, 510)
    BTN_ADMIN    = (597, 420, 947, 510)

    def __init__(self, root, on_customer_login=None, on_admin_login=None):
        super().__init__(root)
        self.on_customer_login = on_customer_login or (lambda: None)
        self.on_admin_login    = on_admin_login    or (lambda: None)
        self._photo = None
        _ensure_lakki()
        # Scaled regions rebuilt each draw
        self._btn_cust_s = None
        self._btn_adm_s  = None

    def build(self, W, H):
        sx = W / self.DESIGN_W
        sy = H / self.DESIGN_H

        self.canvas.configure(bg="#0b1123")

        # ── Background ────────────────────────────────────────
        bg_path = BG_IMAGE if BG_IMAGE.exists() else (LAND_IMAGE if LAND_IMAGE.exists() else None)
        if bg_path:
            img = Image.open(bg_path).resize((max(1, W), max(1, H)), Image.LANCZOS)
            self._photo = ImageTk.PhotoImage(img)
            self.canvas.create_image(0, 0, anchor="nw", image=self._photo)
        else:
            # Programmatic starfield background
            self.canvas.create_rectangle(0, 0, W, H, fill="#0b1123", outline="")
            import random, math
            rng = random.Random(42)
            for _ in range(120):
                x = rng.randint(0, W); y = rng.randint(0, H)
                r = rng.choice([1, 1, 1, 2])
                self.canvas.create_oval(x-r,y-r,x+r,y+r, fill="#ffffff", outline="")

        # ── Dark overlay panel ────────────────────────────────
        px = W * 0.22;  py = H * 0.18
        pw = W * 0.56;  ph = H * 0.64
        self.canvas.create_rectangle(px, py, px+pw, py+ph,
                                     fill="#0a1628", outline="#c79d49", width=2)

        # ── Title ─────────────────────────────────────────────
        sz_title = max(28, int(52 * sx))
        sz_sub   = max(11, int(18 * sx))
        self.canvas.create_text(W/2, py + ph*0.18,
                                text="CALICO GAMES",
                                font=LF(sz_title, bold=True),
                                fill="#f8c059")
        self.canvas.create_text(W/2, py + ph*0.32,
                                text="Welcome! Please choose how to log in.",
                                font=("Georgia", sz_sub),
                                fill="#9be9ff")

        # ── Customer button ───────────────────────────────────
        cx1 = W*0.27;  cy1 = py + ph*0.50
        cx2 = W*0.49;  cy2 = py + ph*0.68
        draw_pill(self.canvas, cx1, cy1, cx2, cy2, fill="#f8c059")
        self.canvas.create_text((cx1+cx2)/2, (cy1+cy2)/2,
                                text="👤  Customer Login",
                                font=("Georgia", max(12, int(18*sx)), "bold"),
                                fill="#224766")
        self._btn_cust_s = (cx1, cy1, cx2, cy2)

        # ── Admin button ──────────────────────────────────────
        ax1 = W*0.51;  ay1 = py + ph*0.50
        ax2 = W*0.73;  ay2 = py + ph*0.68
        draw_pill(self.canvas, ax1, ay1, ax2, ay2, fill="#56d3e8")
        self.canvas.create_text((ax1+ax2)/2, (ay1+ay2)/2,
                                text="🛠  Admin Login",
                                font=("Georgia", max(12, int(18*sx)), "bold"),
                                fill="#17345e")
        self._btn_adm_s = (ax1, ay1, ax2, ay2)

        # ── Footer note ───────────────────────────────────────
        self.canvas.create_text(W/2, py + ph*0.88,
                                text="Don't have an account? Use the Register link on the login screen.",
                                font=("Georgia", max(8, int(11*sx))),
                                fill="#7799bb")

        # ── Canvas-level click ────────────────────────────────
        self.canvas.bind("<Button-1>", self._on_click)
        self.canvas.bind("<Motion>",   self._on_motion)

    def _on_click(self, event):
        if self._btn_cust_s:
            x1,y1,x2,y2 = self._btn_cust_s
            if x1<=event.x<=x2 and y1<=event.y<=y2:
                self.on_customer_login(); return
        if self._btn_adm_s:
            x1,y1,x2,y2 = self._btn_adm_s
            if x1<=event.x<=x2 and y1<=event.y<=y2:
                self.on_admin_login(); return

    def _on_motion(self, event):
        for region in [self._btn_cust_s, self._btn_adm_s]:
            if region:
                x1,y1,x2,y2 = region
                if x1<=event.x<=x2 and y1<=event.y<=y2:
                    self.canvas.config(cursor="hand2"); return
        self.canvas.config(cursor="")
