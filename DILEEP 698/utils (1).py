import tkinter as tk
import os, platform, math
from pathlib import Path

HERE = Path(__file__).resolve().parent

WIN_W, WIN_H = 1300, 750
MIN_W, MIN_H =  700,  450

# Exact colours
BG          = "#0d1b2e"
CARD        = "#F8C059"
INPUT_BG    = "#E8F25E"
TITLE_CLR   = "#F8C059"
TEXT_CLR    = "#224766"
BTN_CLR     = "#E8F25E"
BTN_TXT     = "#224766"
FOOTER_CLR  = "#224766"
LINK_CLR    = "#224766"
HEADING_CLR = "#224766"
LABEL_CLR   = "#224766"
SUBTEXT_CLR = "#224766"

INPUT_W = 299
INPUT_H = 34

# Lakki Reddy 
_FONT_PATH = str(HERE / "LakkiReddy.ttf")
_FONT_NAME = "Lakki Reddy"
_font_ready = False

def enable_windows_dpi_awareness():
    if platform.system() != "Windows":
        return
    try:
        import ctypes
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(2)
        except Exception:
            ctypes.windll.user32.SetProcessDPIAware()
    except Exception:
        pass

def _ensure_lakki():
    global _font_ready
    if _font_ready:
        return _FONT_NAME
    if not os.path.exists(_FONT_PATH):
        print(f"[Calico] Font not found: {_FONT_PATH}")
        _font_ready = True
        return "Georgia"
    try:
        if platform.system() == "Windows":
            import ctypes
            ctypes.windll.gdi32.AddFontResourceW(_FONT_PATH)
        elif platform.system() == "Linux":
            import shutil, subprocess
            fd = os.path.expanduser("~/.fonts")
            os.makedirs(fd, exist_ok=True)
            dst = os.path.join(fd, "LakkiReddy.ttf")
            if not os.path.exists(dst):
                shutil.copy(_FONT_PATH, dst)
            subprocess.run(["fc-cache", "-f", fd], capture_output=True, timeout=10)
        try:
            import tkextrafont
            tkextrafont.Font(file=_FONT_PATH, family=_FONT_NAME)
        except Exception:
            pass
    except Exception as e:
        print("[Calico] Font register error:", e)
    _font_ready = True
    return _FONT_NAME

def LF(size, bold=False):
    fam = _ensure_lakki()
    return (fam, max(1, int(size)), "bold") if bold else (fam, max(1, int(size)))

def TITLE_F(size=64):   return LF(size, bold=True)
def HEADING_F(size=36): return LF(size)
def BODY_F(size=14):    return LF(size)

# Images 
_BG_PATH  = str(HERE / "bg.png")
_PIK_PATH = str(HERE / "pikachu.png")
_images   = {}

def _img(path, w=None, h=None):
    key = (path, w, h)
    if key not in _images:
        if not os.path.exists(path):
            print(f"[Calico] Image not found: {path}")
            _images[key] = None
        else:
            try:
                from PIL import Image, ImageTk
                img = Image.open(path)
                if w and h:
                    img = img.resize((w, h), Image.LANCZOS)
                _images[key] = ImageTk.PhotoImage(img)
            except Exception as e:
                print(f"[Calico] Image error ({path}):", e)
                _images[key] = None
    return _images[key]

# Drawing helpers
def draw_pill(canvas, x1, y1, x2, y2, fill, steps=40):
    r    = (y2 - y1) / 2
    cx_l = x1 + r;  cx_r = x2 - r;  cy = (y1 + y2) / 2
    pts  = []
    for i in range(steps + 1):
        a = math.pi/2 + math.pi*i/steps
        pts += [cx_l + r*math.cos(a), cy + r*math.sin(a)]
    for i in range(steps + 1):
        a = 3*math.pi/2 + math.pi*i/steps
        pts += [cx_r + r*math.cos(a), cy + r*math.sin(a)]
    return canvas.create_polygon(pts, fill=fill, outline="", smooth=False)

def round_rect(canvas, x1, y1, x2, y2, r=20, **kw):
    pts = [x1+r,y1, x2-r,y1, x2,y1, x2,y1+r,
           x2,y2-r, x2,y2, x2-r,y2, x1+r,y2,
           x1,y2, x1,y2-r, x1,y1+r, x1,y1]
    return canvas.create_polygon(pts, smooth=True, **kw)


# Resize
class ResizableScreen:
    def __init__(self, root):
        self.root      = root
        self.canvas    = tk.Canvas(root, bg=BG, highlightthickness=0)
        self._widgets  = []
        self._after_id = None
        self._last_w   = 0
        self._last_h   = 0
        self.canvas.bind("<Configure>", self._on_resize)

    def _on_resize(self, event):
        
        if event.width < 10 or event.height < 10:
            return
        
        if event.width == self._last_w and event.height == self._last_h:
            return
        self._last_w = event.width
        self._last_h = event.height
        if self._after_id:
            self.root.after_cancel(self._after_id)
        self._after_id = self.root.after(80, self._redraw, event.width, event.height)

    def _redraw(self, w, h):
        if w < 10 or h < 10:
            return
        self.canvas.delete("all")
        for widget in self._widgets:
            try: widget.destroy()
            except Exception: pass
        self._widgets = []
        keys_to_clear = [k for k in _images if k[1] is not None]
        for k in keys_to_clear:
            del _images[k]
        self.build(w, h)

    # Scaled helpers
    def bg(self, W, H):
        i = _img(_BG_PATH, W, H)
        if i:
            self.canvas.create_image(0, 0, anchor="nw", image=i)
        else:
            # Fallback grid
            for x in range(0, W, 40):
                self.canvas.create_line(x, 0, x, H, fill="#162840")
            for y in range(0, H, 40):
                self.canvas.create_line(0, y, W, y, fill="#162840")

    def title(self, W, H):
        _ensure_lakki()   
        sz = max(18, int(64 * W / WIN_W))
        self.canvas.create_text(W // 2, int(95 * H / WIN_H),
                                text="CALICO GAMES",
                                font=LF(sz, bold=True), fill=TITLE_CLR)

    def pikachu(self, W, H):
        pw = int(170 * W / WIN_W);  ph = int(187 * H / WIN_H)
        i  = _img(_PIK_PATH, pw, ph)
        if i:
            self.canvas.create_image(W - int(20 * W / WIN_W),
                                     H - int(5  * H / WIN_H),
                                     anchor="se", image=i)

    def card(self, W, H, card_x, card_y, card_w, card_h, r_frac=0.04):
        r = max(8, int(min(card_w, card_h) * r_frac))
        round_rect(self.canvas, card_x, card_y,
                   card_x + card_w, card_y + card_h,
                   r=r, fill=CARD, outline="")

    def label_and_pill(self, W, H, label, lx, ex, ey, pill_w, pill_h, show=""):
        sz_lbl = max(8, int(14 * W / WIN_W))
        self.canvas.create_text(lx, ey + pill_h // 2,
                                text=label, font=LF(sz_lbl),
                                fill=LABEL_CLR, anchor="e")
        draw_pill(self.canvas, ex, ey, ex + pill_w, ey + pill_h, fill=INPUT_BG)
        r       = pill_h // 2
        entry_w = pill_w - 2 * r - 8
        sz_inp  = max(8, int(12 * W / WIN_W))
        e = tk.Entry(self.canvas, bg=INPUT_BG, fg=TEXT_CLR,
                     relief="flat", bd=0, font=LF(sz_inp),
                     highlightthickness=0, insertbackground=TEXT_CLR, show=show)
        self.canvas.create_window(ex + pill_w // 2, ey + pill_h // 2,
                                  window=e, width=entry_w, height=pill_h - 8)
        self._widgets.append(e)
        return e

    def button(self, W, H, text, bx, by, bw, bh, command):
        draw_pill(self.canvas, bx, by, bx + bw, by + bh, fill=BTN_CLR)
        sz  = max(10, int(26 * W / WIN_W))
        lid = self.canvas.create_text(bx + bw // 2, by + bh // 2,
                                      text=text, font=LF(sz), fill=BTN_TXT)
        hit = self.canvas.create_rectangle(bx, by, bx + bw, by + bh,
                                           fill="", outline="")
        for item in (hit, lid):
            self.canvas.tag_bind(item, "<Button-1>", lambda e: command())
            self.canvas.tag_bind(item, "<Enter>",
                lambda e, _bx=bx,_by=by,_bw=bw,_bh=bh,_l=lid,_h=hit: [
                    draw_pill(self.canvas,_bx,_by,_bx+_bw,_by+_bh, fill="#d4e000"),
                    self.canvas.tag_raise(_l), self.canvas.tag_raise(_h)])
            self.canvas.tag_bind(item, "<Leave>",
                lambda e, _bx=bx,_by=by,_bw=bw,_bh=bh,_l=lid,_h=hit: [
                    draw_pill(self.canvas,_bx,_by,_bx+_bw,_by+_bh, fill=BTN_CLR),
                    self.canvas.tag_raise(_l), self.canvas.tag_raise(_h)])

    def footer(self, W, H, cx, cy, prefix, suffix, link_cmd):
        sz  = max(7, int(11 * W / WIN_W))
        PX  = sz * 0.65
        pw  = len(prefix) * PX
        hw  = 4 * PX
        sw  = len(suffix) * PX
        sx  = cx - (pw + hw + sw) / 2
        self.canvas.create_text(sx + pw / 2, cy, text=prefix,
                                font=LF(sz), fill=FOOTER_CLR, anchor="center")
        lbl = tk.Label(self.canvas, text="here", fg=LINK_CLR, bg=CARD,
                       font=(_ensure_lakki(), sz, "underline"), cursor="hand2")
        lbl.bind("<Button-1>", lambda e: link_cmd())
        self.canvas.create_window(sx + pw + hw / 2, cy, window=lbl)
        self.canvas.create_text(sx + pw + hw + sw / 2, cy, text=suffix,
                                font=LF(sz), fill=FOOTER_CLR, anchor="center")
        self._widgets.append(lbl)

    def text(self, x, y, txt, size, color, bold=False, anchor="center"):
        self.canvas.create_text(x, y, text=txt,
                                font=LF(size, bold=bold),
                                fill=color, anchor=anchor)

    def build(self, W, H):
        raise NotImplementedError


def base_window(title, resizable=True):
    root = tk.Tk()
    root.title(title)
    root.geometry(f"{WIN_W}x{WIN_H}")
    root.minsize(MIN_W, MIN_H)
    root.resizable(resizable, resizable)
    root.configure(bg=BG)
    return root
