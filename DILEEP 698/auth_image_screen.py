# =============================================================
#  Calico Games — Auth Image Screen Base Class
#  Root fix: grab release order + single binding (no accumulation)
# =============================================================

from pathlib import Path
import tkinter as tk
from PIL import Image, ImageTk
from utils import ResizableScreen, draw_pill, round_rect
from calico_popup import calico_popup

HERE = Path(__file__).resolve().parent


class AuthImageScreen(ResizableScreen):
    IMAGE_NAME    = ""
    INLINE_FIELDS = set()
    INPUT_SPECS   = {}
    ACTION_REGION = None
    FOOTER_REGION = None
    ACTION_LABEL  = ""
    DESIGN_W      = 1294
    DESIGN_H      = 750

    def __init__(self, root, primary_action=None, secondary_action=None,
                 back_action=None):
        super().__init__(root)
        self._primary_action   = primary_action
        self._secondary_action = secondary_action
        self._back_action      = back_action
        self._entries          = {}
        self._saved_values     = {}
        self._photo            = None
        self._image_path       = HERE / self.IMAGE_NAME
        self._scaled_action    = None
        self._scaled_footer    = None
        self._scaled_back      = None
        self._click_bound      = False   # ensure we only bind once

    # ── Public helpers ────────────────────────────────────────

    def get_field(self, name: str) -> str:
        entry = self._entries.get(name)
        return entry.get().strip() if entry else self._saved_values.get(name, "")

    def clear_all_fields(self):
        for entry in self._entries.values():
            try:
                entry.delete(0, "end")
            except Exception:
                pass
        self._saved_values.clear()

    def _show_error(self, message: str):
        calico_popup(self.root, "Error", message, kind="error")

    def _show_success(self, message: str):
        calico_popup(self.root, "Success", message, kind="success")

    # ── Resize / redraw ───────────────────────────────────────

    def _redraw(self, w, h):
        for name, entry in self._entries.items():
            try:
                self._saved_values[name] = entry.get()
            except Exception:
                pass
        super()._redraw(w, h)

    def build(self, W, H):
        sx = W / self.DESIGN_W
        sy = H / self.DESIGN_H
        self.canvas.configure(bg="#0d1b2e")

        # Background image
        if self._image_path.exists():
            img = Image.open(self._image_path).resize(
                (max(1, W), max(1, H)), Image.LANCZOS)
            self._photo = ImageTk.PhotoImage(img)
            self.canvas.create_image(0, 0, anchor="nw", image=self._photo)
        else:
            self.canvas.create_rectangle(0, 0, W, H, fill="#0d1b2e", outline="")
            self.canvas.create_text(W // 2, H // 2,
                                    text=f"{self.IMAGE_NAME} not found",
                                    fill="#f8c059", font=("Georgia", 20, "bold"))

        # Entry widgets
        self._entries = {}
        for field_name, spec in self.INPUT_SPECS.items():
            if field_name in self.INLINE_FIELDS:
                entry = self._create_entry(field_name, spec, sx, sy)
                if entry:
                    self._entries[field_name] = entry

        # Action button overlay
        if self.ACTION_REGION and self.ACTION_LABEL:
            x1, y1, x2, y2 = self.ACTION_REGION
            bx1, by1 = x1*sx, y1*sy
            bx2, by2 = x2*sx, y2*sy
            # Solid rect first — erases any PNG button bleed-through above the pill
            self.canvas.create_rectangle(bx1, by1, bx2, by2, fill="#E8F25E", outline="")
            # Rounded-rectangle pill on top
            r = max(8, int((by2 - by1) * 0.45))
            round_rect(self.canvas, bx1, by1, bx2, by2, r=r, fill="#E8F25E", outline="")
            self.canvas.create_text(
                (bx1+bx2)/2, (by1+by2)/2,
                text=self.ACTION_LABEL,
                font=("Georgia", max(13, int(20*sx)), "bold"),
                fill="#224766")
            self._scaled_action = (bx1, by1, bx2, by2)
        elif self.ACTION_REGION:
            x1, y1, x2, y2 = self.ACTION_REGION
            self._scaled_action = (x1*sx, y1*sy, x2*sx, y2*sy)
        else:
            self._scaled_action = None

        # Footer region
        if self.FOOTER_REGION:
            x1, y1, x2, y2 = self.FOOTER_REGION
            self._scaled_footer = (x1*sx, y1*sy, x2*sx, y2*sy)
        else:
            self._scaled_footer = None

        # Back button
        if self._back_action:
            bw, bh = 110*sx, 36*sy
            bx1, by1 = 16*sx, 16*sy
            bx2, by2 = bx1+bw, by1+bh
            draw_pill(self.canvas, bx1, by1, bx2, by2, fill="#1a2c5b")
            self.canvas.create_text(
                (bx1+bx2)/2, (by1+by2)/2,
                text="← Back",
                font=("Georgia", max(9, int(13*sx)), "bold"),
                fill="#f8c059")
            self._scaled_back = (bx1, by1, bx2, by2)
        else:
            self._scaled_back = None

        # Bind once — unbind old before adding new to avoid accumulation
        self.canvas.unbind("<Button-1>")
        self.canvas.unbind("<Motion>")
        self.canvas.bind("<Button-1>", self._on_canvas_click)
        self.canvas.bind("<Motion>",   self._on_canvas_motion)

    # ── Click & motion ────────────────────────────────────────

    def _point_in_any_entry(self, x, y) -> bool:
        for entry in self._entries.values():
            try:
                ex = entry.winfo_x(); ey = entry.winfo_y()
                ew = entry.winfo_width(); eh = entry.winfo_height()
                if ex <= x <= ex+ew and ey <= y <= ey+eh:
                    return True
            except Exception:
                pass
        return False

    def _on_canvas_click(self, event):
        # Let Entry widgets handle their own clicks
        if self._point_in_any_entry(event.x, event.y):
            return
        x, y = event.x, event.y
        if self._scaled_back:
            x1,y1,x2,y2 = self._scaled_back
            if x1<=x<=x2 and y1<=y<=y2:
                self._back_action(); return
        if self._scaled_action:
            x1,y1,x2,y2 = self._scaled_action
            if x1<=x<=x2 and y1<=y<=y2:
                self._on_primary_action(); return
        if self._scaled_footer:
            x1,y1,x2,y2 = self._scaled_footer
            if x1<=x<=x2 and y1<=y<=y2:
                self._on_secondary_action(); return

    def _on_canvas_motion(self, event):
        if self._point_in_any_entry(event.x, event.y):
            self.canvas.config(cursor="xterm"); return
        for region in [self._scaled_back, self._scaled_action, self._scaled_footer]:
            if region:
                x1,y1,x2,y2 = region
                if x1<=event.x<=x2 and y1<=event.y<=y2:
                    self.canvas.config(cursor="hand2"); return
        self.canvas.config(cursor="")

    # ── Entry creation ────────────────────────────────────────

    def _create_entry(self, field_name, spec, sx, sy):
        x1, y1, x2, y2 = spec["region"]
        pad_y      = spec.get("pad_y", 0)
        font_scale = spec.get("font_scale", 13)
        show_char  = "*" if spec.get("mask") else ""

        cx      = (x1+x2)/2 * sx
        cy      = ((y1+y2)/2 + pad_y) * sy
        entry_w = max(40, (x2-x1-8) * sx)
        entry_h = max(16, (y2-y1-4) * sy)
        font_sz = max(9, int(font_scale * min(sx, 1.0)))

        entry = tk.Entry(
            self.canvas,
            bg="#E8F25E", fg="#224766",
            relief="flat", bd=0,
            font=("Georgia", font_sz),
            show=show_char,
            insertbackground="#224766",
            highlightthickness=0,
        )
        if field_name in self._saved_values:
            entry.insert(0, self._saved_values[field_name])
        entry.bind("<Return>", lambda e: self._on_primary_action())

        max_len = spec.get("max_length")
        if max_len:
            vcmd = (self.canvas.register(lambda P, ml=max_len: len(P)<=ml), "%P")
            entry.config(validate="key", validatecommand=vcmd)

        allowed = spec.get("allowed_chars")
        if allowed:
            vcmd2 = (self.canvas.register(
                lambda P, ac=allowed: all(c in ac for c in P)), "%P")
            entry.config(validate="key", validatecommand=vcmd2)

        self.canvas.create_window(cx, cy, window=entry,
                                  width=entry_w, height=entry_h)
        self._widgets.append(entry)
        return entry

    def _on_primary_action(self):
        if self._primary_action: self._primary_action()

    def _on_secondary_action(self):
        if self._secondary_action: self._secondary_action()

    # ── Popup helper (used by subclasses) ─────────────────────

    def _release_and_restore(self, popup):
        """
        Call this to properly close any modal popup and restore
        full keyboard + click access to all entry fields.
        Must be called BEFORE popup.destroy().
        """
        try:
            popup.grab_release()
        except Exception:
            pass
        try:
            popup.destroy()
        except Exception:
            pass
        # Force the root window to reclaim focus
        self.root.winfo_toplevel().focus_force()
        # Re-bind canvas click (ensure clean single binding)
        self.canvas.unbind("<Button-1>")
        self.canvas.bind("<Button-1>", self._on_canvas_click)
        # Focus first entry after Tk settles
        def _focus_first():
            first = next(iter(self._entries.values()), None)
            if first:
                try:
                    first.focus_set()
                except Exception:
                    pass
        self.root.after(100, _focus_first)