from pathlib import Path
import tkinter as tk
import tkinter.font as tkfont

from PIL import Image, ImageTk

from utils import ResizableScreen, base_window


class AuthImageScreen(ResizableScreen):
    DESIGN_W = 1294
    DESIGN_H = 750
    IMAGE_NAME = ""
    INPUT_SPECS = {}
    ACTION_REGION = None
    FOOTER_REGION = None
    INPUT_PAD_X = 14
    INPUT_PAD_Y = 12
    POPUP_OUTER = "#8f6d31"
    POPUP_HEADER = "#6f531f"
    POPUP_BODY = "#be9b55"
    POPUP_TITLE = "#274066"
    POPUP_TEXT = "#274066"
    POPUP_INPUT = "#f08bb2"
    POPUP_INPUT_TEXT = "#2b1750"
    POPUP_BUTTON = "#f2ff4b"
    POPUP_BUTTON_TEXT = "#203000"
    INLINE_FIELDS = set()
    CARET_COLOR = "#274066"

    def __init__(self, root, primary_action=None, secondary_action=None):
        super().__init__(root)
        self.primary_action = primary_action or (lambda: None)
        self.secondary_action = secondary_action or (lambda: None)
        self.values = {key: "" for key in self.INPUT_SPECS}
        self.show_masked = {key: True for key, spec in self.INPUT_SPECS.items() if spec.get("mask")}
        self.active_field = None
        self._photo = None
        self._image_path = Path(__file__).resolve().parent / self.IMAGE_NAME
        self.canvas.bind("<Key>", self._handle_keypress)
        self.root.winfo_toplevel().bind_all("<Key>", self._handle_keypress, add="+")

    def build(self, W, H):
        self.canvas.configure(bg="#0b1123")
        if self._image_path.exists():
            image = Image.open(self._image_path).resize((max(1, W), max(1, H)), Image.LANCZOS)
            self._photo = ImageTk.PhotoImage(image)
            self.canvas.create_image(0, 0, anchor="nw", image=self._photo)
        else:
            self.canvas.create_rectangle(0, 0, W, H, fill="#0b1123", outline="")

        self._draw_values(W, H)
        self._draw_eye_toggles(W, H)
        self._bind_regions(W, H)

    def _draw_values(self, W, H):
        sx = W / self.DESIGN_W
        sy = H / self.DESIGN_H
        for key, spec in self.INPUT_SPECS.items():
            value = self.values.get(key, "")
            if not value:
                display = ""
            else:
                display = "*" * len(value) if spec.get("mask") and self.show_masked.get(key, True) else value
            x1, y1, x2, y2 = spec["region"]
            x = (x1 + 18) * sx
            y = (((y1 + y2) / 2) + spec.get("pad_y", 0)) * sy
            font_size = max(10, int(spec.get("font_scale", 15) * sx))
            text_font = ("Georgia", font_size, "bold")
            font_obj = tkfont.Font(self.root, font=text_font)
            max_text_x = (x2 - (48 if spec.get("mask") else 14)) * sx
            display = self._fit_text_to_pill(display, font_obj, max_text_x - x)
            text_id = self.canvas.create_text(
                x,
                y,
                text=display,
                fill="#274066",
                font=text_font,
                anchor="w",
            )
            if key == self.active_field and key in self.INLINE_FIELDS:
                bbox = self.canvas.bbox(text_id)
                caret_x = min((bbox[2] if bbox else x) + 3 * sx, max_text_x)
                caret_center_y = (((y1 + y2) / 2) + spec.get("caret_pad_y", spec.get("pad_y", 0))) * sy
                caret_half_height = max(6 * sy, ((y2 - y1) * sy) / 4)
                self.canvas.create_line(
                    caret_x,
                    caret_center_y - caret_half_height,
                    caret_x,
                    caret_center_y + caret_half_height,
                    fill=self.CARET_COLOR,
                    width=max(1, int(2 * sx)),
                )

    def _fit_text_to_pill(self, text, font_obj, max_width):
        if not text or max_width <= 0:
            return ""
        fitted = text
        while fitted and font_obj.measure(fitted) > max_width:
            fitted = fitted[1:]
        return fitted

    def _draw_eye_toggles(self, W, H):
        sx = W / self.DESIGN_W
        sy = H / self.DESIGN_H
        for key, spec in self.INPUT_SPECS.items():
            if not spec.get("mask"):
                continue
            spec = self.INPUT_SPECS[key]
            x1, y1, x2, y2 = spec["region"]
            self._draw_eye_toggle(key, x1, y1, x2, y2, sx, sy)

    def _draw_eye_toggle(self, key, x1, y1, x2, y2, sx, sy):
        cx = (x2 - 24) * sx
        cy = ((y1 + y2) / 2) * sy
        w = 12 * sx
        h = 7 * sy
        eye = self.canvas.create_oval(cx - w, cy - h, cx + w, cy + h, outline="#274066", width=max(1, int(2 * sx)))
        pupil = self.canvas.create_oval(cx - 3 * sx, cy - 3 * sy, cx + 3 * sx, cy + 3 * sy, fill="#274066", outline="#274066")
        items = [eye, pupil]
        if not self.show_masked.get(key, True):
            strike = self.canvas.create_line(cx - 10 * sx, cy + 7 * sy, cx + 10 * sx, cy - 7 * sy, fill="#274066", width=max(1, int(2 * sx)))
            items.append(strike)
        hit = self.canvas.create_rectangle((x2 - 42) * sx, (y1 + 2) * sy, (x2 - 6) * sx, (y2 - 2) * sy, outline="", fill="")
        items.append(hit)
        for item in items:
            self.canvas.tag_bind(item, "<Button-1>", lambda e, k=key: self._toggle_mask(k))
            self.canvas.tag_bind(item, "<Enter>", lambda e: self.canvas.config(cursor="hand2"))
            self.canvas.tag_bind(item, "<Leave>", lambda e: self.canvas.config(cursor=""))

    def _toggle_mask(self, key):
        self.show_masked[key] = not self.show_masked.get(key, True)
        self.active_field = key
        self.canvas.focus_set()
        self._redraw(self.canvas.winfo_width(), self.canvas.winfo_height())

    def _bind_regions(self, W, H):
        sx = W / self.DESIGN_W
        sy = H / self.DESIGN_H
        for key, spec in self.INPUT_SPECS.items():
            if key in self.INLINE_FIELDS:
                x1, y1, x2, y2 = spec["region"]
                if spec.get("mask"):
                    self._click_region(x1, y1, x2 - 44, y2, sx, sy, lambda k=key: self._activate_inline_field(k))
                else:
                    self._click_region(x1, y1, x2, y2, sx, sy, lambda k=key: self._activate_inline_field(k))
            else:
                self._click_region(*spec["region"], sx, sy, lambda k=key: self._open_input(k))
        if self.ACTION_REGION:
            self._click_region(*self.ACTION_REGION, sx, sy, self.primary_action)
        if self.FOOTER_REGION:
            self._click_region(*self.FOOTER_REGION, sx, sy, self.secondary_action)

    def _click_region(self, x1, y1, x2, y2, sx, sy, command):
        hit = self.canvas.create_rectangle(x1 * sx, y1 * sy, x2 * sx, y2 * sy, outline="", fill="")
        self.canvas.tag_bind(hit, "<Button-1>", lambda e, cb=command: cb())
        self.canvas.tag_bind(hit, "<Enter>", lambda e: self.canvas.config(cursor="hand2"))
        self.canvas.tag_bind(hit, "<Leave>", lambda e: self.canvas.config(cursor=""))

    def _activate_inline_field(self, key):
        self.active_field = key
        self.canvas.focus_set()
        self._redraw(self.canvas.winfo_width(), self.canvas.winfo_height())

    def _handle_keypress(self, event):
        key = self.active_field
        if key not in self.INLINE_FIELDS:
            return
        spec = self.INPUT_SPECS.get(key, {})
        if event.keysym == "BackSpace":
            self.values[key] = self.values.get(key, "")[:-1]
        elif event.keysym == "space":
            if " " in spec.get("allowed_chars", " "):
                self.values[key] = self.values.get(key, "") + " "
            else:
                return "break"
        elif event.keysym in {"Tab", "Return", "Escape", "Shift_L", "Shift_R", "Control_L", "Control_R", "Alt_L", "Alt_R"}:
            if event.keysym == "Tab":
                keys = [k for k in self.INPUT_SPECS if k in self.INLINE_FIELDS]
                if key in keys:
                    idx = (keys.index(key) + 1) % len(keys)
                    self.active_field = keys[idx]
            elif event.keysym == "Escape":
                self.active_field = None
            self._redraw(self.canvas.winfo_width(), self.canvas.winfo_height())
            return
        elif len(event.char) == 1 and event.char.isprintable():
            allowed_chars = spec.get("allowed_chars")
            if allowed_chars is not None and event.char not in allowed_chars:
                return "break"
            max_length = spec.get("max_length")
            if max_length is not None and len(self.values.get(key, "")) >= max_length:
                return "break"
            self.values[key] = self.values.get(key, "") + event.char
        else:
            return
        self._redraw(self.canvas.winfo_width(), self.canvas.winfo_height())
        return "break"

    def _open_input(self, key):
        spec = self.INPUT_SPECS[key]
        top = tk.Toplevel(self.root)
        top.overrideredirect(True)
        top.transient(self.root)
        top.configure(bg=self.POPUP_OUTER)

        popup_w, popup_h = 430, 300
        self.root.update_idletasks()
        rx = self.root.winfo_rootx()
        ry = self.root.winfo_rooty()
        rw = self.root.winfo_width()
        rh = self.root.winfo_height()
        x = max(rx + 20, rx + (rw - popup_w) // 2)
        y = max(ry + 20, ry + (rh - popup_h) // 2)
        top.geometry(f"{popup_w}x{popup_h}+{x}+{y}")
        top.grab_set()

        header = tk.Frame(top, bg=self.POPUP_HEADER, height=44)
        header.pack(fill="x", padx=16, pady=(14, 8))
        header.pack_propagate(False)
        tk.Label(
            header,
            text=spec["title"],
            bg=self.POPUP_HEADER,
            fg="#86ecff",
            font=("Georgia", 18, "bold"),
        ).pack(side="left", padx=(16, 0))
        tk.Button(
            header,
            text="X",
            command=top.destroy,
            bg=self.POPUP_HEADER,
            fg="#ff95b7",
            activebackground=self.POPUP_HEADER,
            activeforeground="#ff95b7",
            relief="flat",
            bd=0,
            font=("Georgia", 18, "bold"),
            cursor="hand2",
        ).pack(side="right", padx=(0, 14))

        body = tk.Frame(top, bg=self.POPUP_BODY)
        body.pack(fill="both", expand=True, padx=24, pady=(0, 20))

        tk.Label(
            body,
            text=spec["title"],
            bg=self.POPUP_BODY,
            fg="#86ecff",
            font=("Georgia", 24, "bold"),
        ).pack(pady=(18, 12))

        entry_var = tk.StringVar(value=self.values.get(key, ""))
        entry = tk.Entry(
            body,
            textvariable=entry_var,
            bg=self.POPUP_INPUT,
            fg=self.POPUP_INPUT_TEXT,
            relief="flat",
            bd=0,
            font=("Georgia", 18, "bold"),
            insertbackground=self.POPUP_INPUT_TEXT,
            justify="left",
            show="*" if spec.get("mask") and self.show_masked.get(key, True) else "",
        )
        entry.pack(fill="x", padx=28, pady=(0, 20), ipady=10)
        entry.focus_set()

        def submit():
            self.values[key] = entry_var.get().strip()
            top.destroy()
            self._redraw(self.canvas.winfo_width(), self.canvas.winfo_height())

        entry.bind("<Return>", lambda e: submit())

        tk.Button(
            body,
            text="OK",
            command=submit,
            bg=self.POPUP_BUTTON,
            fg=self.POPUP_BUTTON_TEXT,
            activebackground=self.POPUP_BUTTON,
            activeforeground=self.POPUP_BUTTON_TEXT,
            relief="flat",
            bd=0,
            font=("Georgia", 18, "bold"),
            cursor="hand2",
            padx=36,
            pady=10,
        ).pack(pady=(0, 18))


if __name__ == "__main__":
    root = base_window("Auth Image Screen")
    canvas = tk.Canvas(root, bg="#0b1123", highlightthickness=0)
    canvas.pack(fill="both", expand=True)
    canvas.create_text(
        647,
        320,
        text="AuthImageScreen is a shared base class.",
        fill="#86ecff",
        font=("Georgia", 24, "bold"),
    )
    canvas.create_text(
        647,
        370,
        text="Run calico_customer_register.py or calico_admin_register.py to view an actual form.",
        fill="#f2ff4b",
        font=("Georgia", 15, "bold"),
    )
    root.mainloop()
