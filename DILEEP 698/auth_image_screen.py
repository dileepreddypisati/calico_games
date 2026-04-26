# =============================================================
#  Calico Games — Auth Image Screen Base Class
#  Fixed: back button, action button overlay, click detection
# =============================================================

from pathlib import Path
import re
import tkinter as tk
from PIL import Image, ImageTk
from utils import LF, ResizableScreen, draw_pill

HERE = Path(__file__).resolve().parent


class AuthImageScreen(ResizableScreen):
    IMAGE_NAME    = ""
    INLINE_FIELDS = set()
    INPUT_SPECS   = {}
    ACTION_REGION = None
    FOOTER_REGION = None
    ACTION_LABEL  = "Submit"   # Text drawn on the action button overlay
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
        self._mask_states      = {}
        self._photo            = None
        self._image_path       = HERE / self.IMAGE_NAME
        # Scaled hit regions — rebuilt every draw
        self._scaled_action = None
        self._scaled_footer = None
        self._scaled_back   = None
        self._eye_regions   = {}

    # ── Public helpers ────────────────────────────────────────

    def get_field(self, name: str) -> str:
        entry = self._entries.get(name)
        return entry.get().strip() if entry else self._saved_values.get(name, "")

    def clear_all_fields(self):
        for entry in self._entries.values():
            entry.delete(0, "end")
        self._saved_values.clear()

    def _show_error(self, message: str):
        self._show_themed_popup("Error", message)

    def _show_success(self, message: str):
        self._show_themed_popup("Success", message, title_bg="#1a2c5b", panel_bg="#c89b4b", text_fg="#224766")

    def _show_themed_popup(self, title: str, message: str, title_bg="#1a2c5b", panel_bg="#c89b4b", text_fg="#224766"):
        top = tk.Toplevel(self.root.winfo_toplevel())
        top.withdraw()
        top.overrideredirect(True)
        top.configure(bg="#b88939")
        top.transient(self.root.winfo_toplevel())
        top.grab_set()

        w, h = 420, 220
        parent = self.root.winfo_toplevel()
        parent.update_idletasks()
        x = parent.winfo_rootx() + max(0, (parent.winfo_width() - w) // 2)
        y = parent.winfo_rooty() + max(0, (parent.winfo_height() - h) // 2)
        top.geometry(f"{w}x{h}+{x}+{y}")
        top.deiconify()

        outer = tk.Frame(top, bg="#b88939", padx=3, pady=3)
        outer.pack(fill="both", expand=True)

        hdr = tk.Frame(outer, bg=title_bg, height=44)
        hdr.pack(fill="x")
        hdr.pack_propagate(False)
        tk.Label(hdr, text=title, bg=title_bg, fg="#f8c059", font=LF(13, bold=True)).pack(side="left", padx=14, pady=10)
        tk.Button(
            hdr, text="X", command=top.destroy,
            bg=title_bg, fg="#f8c059", relief="flat", bd=0,
            activebackground=title_bg, activeforeground="#fff",
            cursor="hand2", font=LF(12, bold=True)
        ).pack(side="right", padx=10)

        body = tk.Frame(outer, bg=panel_bg, padx=18, pady=20)
        body.pack(fill="both", expand=True)
        tk.Label(body, text=message, bg=panel_bg, fg=text_fg, font=LF(11), wraplength=360, justify="center").pack(expand=True)
        tk.Button(
            body, text="OK", command=top.destroy,
            bg="#E8F25E", fg="#224766", relief="flat", bd=0,
            activebackground="#d9e94a", activeforeground="#224766",
            cursor="hand2", font=LF(11, bold=True), width=10
        ).pack(pady=(8, 0), ipady=5)

    # ── ResizableScreen overrides ─────────────────────────────

    def _redraw(self, w, h):
        for name, entry in self._entries.items():
            self._saved_values[name] = entry.get()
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
            self.canvas.create_text(W//2, H//2,
                                    text=f"{self.IMAGE_NAME} not found",
                                    fill="#f8c059", font=LF(20, bold=True))

        # Entry widgets
        self._entries = {}
        self._eye_regions = {}
        for field_name, spec in self.INPUT_SPECS.items():
            if field_name in self.INLINE_FIELDS:
                entry = self._create_entry(field_name, spec, sx, sy)
                if entry:
                    self._entries[field_name] = entry
        self._draw_eye_toggles(sx, sy)

        # ── Action button overlay (drawn over image button) ───
        if self.ACTION_REGION:
            x1, y1, x2, y2 = self.ACTION_REGION
            bx1, by1 = x1*sx, y1*sy
            bx2, by2 = x2*sx, y2*sy
            if self.ACTION_LABEL:
                draw_pill(self.canvas, bx1, by1, bx2, by2, fill="#E8F25E")
                self.canvas.create_text(
                    (bx1+bx2)/2, (by1+by2)/2,
                    text=self.ACTION_LABEL,
                    font=LF(max(13, int(20*sx)), bold=True),
                    fill="#224766",
                )
            self._scaled_action = (bx1, by1, bx2, by2)
        else:
            self._scaled_action = None

        # ── Footer region ─────────────────────────────────────
        if self.FOOTER_REGION:
            x1, y1, x2, y2 = self.FOOTER_REGION
            self._scaled_footer = (x1*sx, y1*sy, x2*sx, y2*sy)
        else:
            self._scaled_footer = None

        # ── Back button (top-left corner) ─────────────────────
        if self._back_action:
            bw = 110*sx; bh = 36*sy
            bx1 = 16*sx; by1 = 16*sy
            bx2 = bx1+bw; by2 = by1+bh
            draw_pill(self.canvas, bx1, by1, bx2, by2, fill="#1a2c5b")
            self.canvas.create_text(
                (bx1+bx2)/2, (by1+by2)/2,
                text="← Back",
                font=LF(max(9, int(13*sx)), bold=True),
                fill="#f8c059",
            )
            self._scaled_back = (bx1, by1, bx2, by2)
        else:
            self._scaled_back = None

        # Canvas-level click & motion bindings
        self.canvas.bind("<Button-1>", self._on_canvas_click)
        self.canvas.bind("<Motion>",   self._on_canvas_motion)

    # ── Click & motion handlers ───────────────────────────────

    def _on_canvas_click(self, event):
        x, y = event.x, event.y
        for key, region in self._eye_regions.items():
            x1,y1,x2,y2 = region
            if x1<=x<=x2 and y1<=y<=y2:
                self._toggle_password(key); return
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
        x, y = event.x, event.y
        for region in self._eye_regions.values():
            x1,y1,x2,y2 = region
            if x1<=x<=x2 and y1<=y<=y2:
                self.canvas.config(cursor="hand2"); return
        for region in [self._scaled_back, self._scaled_action, self._scaled_footer]:
            if region:
                x1,y1,x2,y2 = region
                if x1<=x<=x2 and y1<=y<=y2:
                    self.canvas.config(cursor="hand2"); return
        self.canvas.config(cursor="")

    # ── Entry widget creation ─────────────────────────────────

    def _create_entry(self, field_name, spec, sx, sy):
        x1, y1, x2, y2 = spec["region"]
        pad_y      = spec.get("pad_y", 0)
        font_scale = spec.get("font_scale", 13)
        is_masked  = spec.get("mask", False)
        inner_pad_x = spec.get("inner_pad_x", 28)
        inner_pad_y = spec.get("inner_pad_y", 5)
        text_pad_y  = spec.get("text_pad_y", 1)

        cx      = (x1+x2)/2 * sx
        cy      = ((y1+y2)/2 + pad_y + text_pad_y) * sy
        eye_space = 42 * sx if is_masked else 0
        entry_w = max(40, (x2-x1-(inner_pad_x*2)) * sx - eye_space)
        entry_h = max(22, (y2-y1-(inner_pad_y*2)) * sy)
        font_sz = max(9, int(font_scale * min(sx, 1.0)))

        entry = tk.Entry(
            self.canvas,
            bg="#E8F25E", fg="#224766",
            relief="flat", bd=0,
            font=LF(font_sz),
            show="*" if is_masked and self._mask_states.get(field_name, True) else "",
            insertbackground="#224766",
            highlightthickness=0,
        )
        if field_name in self._saved_values:
            entry.insert(0, self._saved_values[field_name])
        if is_masked:
            self._mask_states.setdefault(field_name, True)
        entry.bind("<Return>", lambda e: self._on_primary_action())

        validator = self._build_input_validator(field_name, spec)
        if validator:
            vcmd = (self.canvas.register(validator), "%P")
            entry.config(validate="key", validatecommand=vcmd)

        if is_masked:
            toggle = tk.Button(
                text="👁",
                bg="#E8F25E", fg="#224766",
                relief="flat", bd=0,
                activebackground="#E8F25E", activeforeground="#224766",
                cursor="hand2",
                font=LF(max(10, font_sz - 1)),
                command=lambda n=field_name: self._toggle_password(n),
                takefocus=0,
            )
        self.canvas.create_window(
            cx - (eye_space / 2 if is_masked else 0),
            cy,
            window=entry,
            width=entry_w,
            height=entry_h,
        )
        self._widgets.append(entry)
        return entry

    def _draw_eye_toggles(self, sx, sy):
        for key, spec in self.INPUT_SPECS.items():
            if not spec.get("mask"):
                continue
            x1, y1, x2, y2 = spec["region"]
            self._draw_eye_toggle(key, x1, y1, x2, y2, sx, sy)

    def _draw_eye_toggle(self, key, x1, y1, x2, y2, sx, sy):
        cx = (x2 - 24) * sx
        cy = ((y1 + y2) / 2) * sy
        w = 12 * sx
        h = 7 * sy
        self.canvas.create_oval(
            cx - w, cy - h, cx + w, cy + h,
            outline="#274066", width=max(1, int(2 * sx))
        )
        self.canvas.create_oval(
            cx - 3 * sx, cy - 3 * sy, cx + 3 * sx, cy + 3 * sy,
            fill="#274066", outline="#274066"
        )
        if not self._mask_states.get(key, True):
            self.canvas.create_line(
                cx - 10 * sx, cy + 7 * sy,
                cx + 10 * sx, cy - 7 * sy,
                fill="#274066", width=max(1, int(2 * sx))
            )
        self._eye_regions[key] = (
            (x2 - 42) * sx,
            (y1 + 2) * sy,
            (x2 - 6) * sx,
            (y2 - 2) * sy,
        )

    def _build_input_validator(self, field_name, spec):
        max_len = spec.get("max_length")
        allowed = spec.get("allowed_chars")
        field_type = spec.get("field_type", field_name)

        def _validator(proposed):
            if max_len and len(proposed) > max_len:
                return False
            if allowed and any(ch not in allowed for ch in proposed):
                return False
            if field_type == "email":
                return self._is_valid_email_partial(proposed)
            return True

        if max_len or allowed or field_type == "email":
            return _validator
        return None

    def _is_valid_email_partial(self, value):
        if not value:
            return True
        if len(value) > 50 or " " in value or value.count("@") > 1:
            return False
        if not re.fullmatch(r"[A-Za-z0-9._%+\-@]*", value):
            return False
        if "@" in value:
            local, domain = value.split("@", 1)
            if not local or local.startswith(".") or local.endswith("."):
                return False
            if ".." in local or ".." in domain:
                return False
            if "_" in domain:
                return False
            if domain.startswith((".", "-")):
                return False
        return True

    def _toggle_password(self, field_name):
        entry = self._entries.get(field_name)
        if not entry:
            return
        self._mask_states[field_name] = not self._mask_states.get(field_name, True)
        entry.config(show="*" if self._mask_states[field_name] else "")
        entry.focus_set()
        entry.icursor("end")
        self._redraw(self.canvas.winfo_width(), self.canvas.winfo_height())

    def _on_primary_action(self):
        if self._primary_action: self._primary_action()

    def _on_secondary_action(self):
        if self._secondary_action: self._secondary_action()
