from pathlib import Path
import tkinter as tk
import tkinter.font as tkfont

from PIL import Image, ImageTk

from utils import (
    ResizableScreen,
    WIN_W,
    WIN_H,
    MIN_W,
    MIN_H,
    enable_windows_dpi_awareness,
)


HERE = Path(__file__).resolve().parent
TEAM_PAGE_IMAGE = HERE / "Book_Table_Page team.png"


class TeamRegisterScreen(ResizableScreen):
    DESIGN_W = 1294
    DESIGN_H = 750

    def __init__(self, root, on_show_checkout=None, on_show_browse_games=None, on_show_book_table=None, on_show_team=None, on_show_cart=None, on_show_account=None, on_show_wish=None):
        super().__init__(root)
        self.team_name = ""
        self.member_count = ""
        self.additional_queries = ""
        self.booking_date = ""
        self.booking_time = ""
        self.active_field = None
        self._screen_photo = None
        self.on_show_checkout = on_show_checkout or (lambda: None)
        self.on_show_browse_games = on_show_browse_games or (lambda: None)
        self.on_show_book_table = on_show_book_table or (lambda: None)
        self.on_show_team = on_show_team or (lambda: None)
        self.on_show_cart = on_show_cart or (lambda: None)
        self.on_show_account = on_show_account or (lambda: None)
        self.on_show_wish = on_show_wish or (lambda: None)
        self.canvas.bind("<Key>", self._handle_keypress)
        self.root.winfo_toplevel().bind_all("<Key>", self._handle_keypress, add="+")

    def build(self, W, H):
        self.canvas.configure(bg="#0b1123")
        if TEAM_PAGE_IMAGE.exists():
            self._draw_from_reference(W, H)
        else:
            self._draw_fallback(W, H)

    def _draw_from_reference(self, W, H):
        src = Image.open(TEAM_PAGE_IMAGE)
        scale = min(W / self.DESIGN_W, H / self.DESIGN_H)
        draw_w = max(1, int(self.DESIGN_W * scale))
        draw_h = max(1, int(self.DESIGN_H * scale))
        offset_x = (W - draw_w) / 2
        offset_y = (H - draw_h) / 2

        resized = src.resize((draw_w, draw_h), Image.LANCZOS)
        self._screen_photo = ImageTk.PhotoImage(resized)
        self.canvas.create_image(offset_x, offset_y, anchor="nw", image=self._screen_photo)

        self._bind_header_regions(scale, offset_x, offset_y)
        self._draw_inline_values(scale, offset_x, offset_y)
        self._bind_form_regions(scale, offset_x, offset_y)

    def _bind_header_regions(self, scale, offset_x, offset_y):
        regions = {
            "home": (28, 34, 252, 123),
            "browse": (278, 32, 637, 123),
            "book": (669, 29, 1004, 121),
            "cart": (1043, 24, 1131, 126),
            "wish": (1134, 23, 1212, 126),
            "account": (1212, 23, 1287, 126),
        }
        callbacks = {
            "home": self.on_show_checkout,
            "browse": self.on_show_browse_games,
            "book": self.on_show_book_table,
            "cart": self.on_show_cart,
            "wish": self.on_show_wish,
            "account": self.on_show_account,
        }
        for name, (x1, y1, x2, y2) in regions.items():
            hit = self.canvas.create_rectangle(
                offset_x + x1 * scale,
                offset_y + y1 * scale,
                offset_x + x2 * scale,
                offset_y + y2 * scale,
                outline="",
                fill="",
            )
            callback = callbacks[name]
            self.canvas.tag_bind(hit, "<Button-1>", lambda e, cb=callback: cb())
            self.canvas.tag_bind(hit, "<Enter>", lambda e: self.canvas.config(cursor="hand2"))
            self.canvas.tag_bind(hit, "<Leave>", lambda e: self.canvas.config(cursor=""))

    def _bind_form_regions(self, scale, offset_x, offset_y):
        self._click_region(469, 329, 724, 376, scale, offset_x, offset_y, lambda: self._activate_field("team_name"))
        self._click_region(469, 387, 724, 434, scale, offset_x, offset_y, lambda: self._activate_field("member_count"))
        self._click_region(469, 446, 724, 493, scale, offset_x, offset_y, lambda: self._activate_field("additional_queries"))
        self._click_region(406, 534, 847, 582, scale, offset_x, offset_y, self._confirm_spot)

    def _click_region(self, x1, y1, x2, y2, scale, offset_x, offset_y, command):
        hit = self.canvas.create_rectangle(
            offset_x + x1 * scale,
            offset_y + y1 * scale,
            offset_x + x2 * scale,
            offset_y + y2 * scale,
            outline="",
            fill="",
        )
        self.canvas.tag_bind(hit, "<Button-1>", lambda e, cb=command: cb())
        self.canvas.tag_bind(hit, "<Enter>", lambda e: self.canvas.config(cursor="hand2"))
        self.canvas.tag_bind(hit, "<Leave>", lambda e: self.canvas.config(cursor=""))

    def _draw_inline_values(self, scale, offset_x, offset_y):
        fields = [
            ("team_name", (469, 329, 724, 376), {"max_length": 18, "font_scale": 15, "allowed_chars": None}),
            ("member_count", (469, 387, 724, 434), {"max_length": 2, "font_scale": 15, "allowed_chars": "0123456789"}),
            ("additional_queries", (469, 446, 724, 493), {"max_length": 22, "font_scale": 13, "allowed_chars": None}),
        ]
        for key, (x1, y1, x2, y2), spec in fields:
            value = getattr(self, key)
            x = offset_x + (x1 + 16) * scale
            y = offset_y + ((y1 + y2) / 2 - 2) * scale
            font_size = max(10, int(spec["font_scale"] * scale))
            text_font = ("Georgia", font_size, "bold")
            font_obj = tkfont.Font(self.root, font=text_font)
            max_text_x = offset_x + (x2 - 14) * scale
            display_value = self._fit_text_to_width(value, font_obj, max_text_x - x)
            self.canvas.create_text(
                x,
                y,
                text=display_value,
                fill="#4f2b60",
                font=text_font,
                anchor="w",
            )
            if key == self.active_field:
                caret_x = min(x + font_obj.measure(display_value) + 3 * scale, max_text_x)
                self.canvas.create_line(
                    caret_x,
                    y - max(7 * scale, ((y2 - y1) * scale) / 4),
                    caret_x,
                    y + max(7 * scale, ((y2 - y1) * scale) / 4),
                    fill="#4f2b60",
                    width=max(1, int(2 * scale)),
                )

    def _activate_field(self, key):
        self.active_field = key
        self.canvas.focus_set()
        self._redraw(self.canvas.winfo_width(), self.canvas.winfo_height())

    def _handle_keypress(self, event):
        if self.active_field not in {"team_name", "member_count", "additional_queries"}:
            return
        value = getattr(self, self.active_field)
        field_specs = {
            "team_name": {"max_length": 18, "allowed_chars": None},
            "member_count": {"max_length": 2, "allowed_chars": "0123456789"},
            "additional_queries": {"max_length": 22, "allowed_chars": None},
        }
        spec = field_specs[self.active_field]
        if event.keysym == "BackSpace":
            setattr(self, self.active_field, value[:-1])
        elif event.keysym == "space":
            if spec["allowed_chars"] is not None and " " not in spec["allowed_chars"]:
                return "break"
            if len(value) >= spec["max_length"]:
                return "break"
            setattr(self, self.active_field, value + " ")
        elif event.keysym in {"Return", "Escape"}:
            if event.keysym == "Escape":
                self.active_field = None
            self._redraw(self.canvas.winfo_width(), self.canvas.winfo_height())
            return
        elif len(event.char) == 1 and event.char.isprintable():
            if spec["allowed_chars"] is not None and event.char not in spec["allowed_chars"]:
                return "break"
            if len(value) >= spec["max_length"]:
                return "break"
            setattr(self, self.active_field, value + event.char)
        else:
            return
        self._redraw(self.canvas.winfo_width(), self.canvas.winfo_height())
        return "break"

    def _fit_text_to_width(self, text, font_obj, max_width):
        if not text or max_width <= 0:
            return ""
        fitted = text
        while fitted and font_obj.measure(fitted) > max_width:
            fitted = fitted[1:]
        return fitted

    def _open_popup(self, title, size):
        width, height = [int(part) for part in size.split("x")]
        top = tk.Toplevel(self.root)
        top.withdraw()
        top.resizable(False, False)
        top.configure(bg="#241235")
        top.transient(self.root.winfo_toplevel())
        top.update_idletasks()

        parent = self.root.winfo_toplevel()
        parent.update_idletasks()
        px = parent.winfo_rootx()
        py = parent.winfo_rooty()
        pw = parent.winfo_width()
        ph = parent.winfo_height()
        sw = parent.winfo_screenwidth()
        sh = parent.winfo_screenheight()

        x = px + max(0, (pw - width) // 2)
        y = py + max(0, (ph - height) // 2)
        x = max(0, min(x, sw - width))
        y = max(0, min(y, sh - height - 40))

        top.geometry(f"{width}x{height}+{x}+{y}")
        top.overrideredirect(True)
        top.deiconify()
        top.lift()
        top.focus_force()
        top.grab_set()
        return top

    def _open_input_popup(self, title, label, current_value, assign):
        top = self._open_popup(title, "440x300")
        container = tk.Frame(top, bg="#241235")
        container.pack(fill="both", expand=True, padx=16, pady=16)

        header = tk.Frame(container, bg="#3b1f52", height=32)
        header.pack(fill="x", padx=10, pady=(10, 6))
        header.pack_propagate(False)
        tk.Button(
            header,
            text="X",
            command=top.destroy,
            bg="#3b1f52",
            fg="#f08aae",
            activebackground="#3b1f52",
            activeforeground="#f08aae",
            relief="flat",
            bd=0,
            cursor="hand2",
            font=("Georgia", 12, "bold"),
        ).pack(side="right", padx=8)

        body = tk.Frame(container, bg="#3b1f52")
        body.pack(fill="both", expand=True, padx=12, pady=(0, 12))

        tk.Label(
            body,
            text=title,
            font=("Georgia", 18, "bold"),
            fg="#9be9ff",
            bg="#3b1f52",
        ).pack(pady=(4, 10))

        tk.Label(
            body,
            text=label,
            font=("Georgia", 11, "bold"),
            fg="#f6b6cc",
            bg="#3b1f52",
        ).pack(pady=(0, 10))

        entry = tk.Entry(
            body,
            bg="#f08aae",
            fg="#2f2955",
            relief="flat",
            font=("Georgia", 12, "bold"),
            justify="center",
            insertbackground="#2f2955",
            width=28,
        )
        entry.pack(ipady=7)
        entry.insert(0, current_value)
        entry.focus()

        def confirm():
            assign(entry.get().strip())
            top.destroy()
            self._redraw(self.canvas.winfo_width(), self.canvas.winfo_height())
        self._popup_action_button(body, "OK", confirm)

    def _open_multiline_popup(self, title, label, current_value, assign):
        top = self._open_popup(title, "470x360")
        container = tk.Frame(top, bg="#241235")
        container.pack(fill="both", expand=True, padx=16, pady=16)

        header = tk.Frame(container, bg="#3b1f52", height=32)
        header.pack(fill="x", padx=10, pady=(10, 6))
        header.pack_propagate(False)
        tk.Button(
            header,
            text="X",
            command=top.destroy,
            bg="#3b1f52",
            fg="#f08aae",
            activebackground="#3b1f52",
            activeforeground="#f08aae",
            relief="flat",
            bd=0,
            cursor="hand2",
            font=("Georgia", 12, "bold"),
        ).pack(side="right", padx=8)

        body = tk.Frame(container, bg="#3b1f52")
        body.pack(fill="both", expand=True, padx=12, pady=(0, 12))

        tk.Label(
            body,
            text=title,
            font=("Georgia", 18, "bold"),
            fg="#9be9ff",
            bg="#3b1f52",
        ).pack(pady=(4, 10))

        tk.Label(
            body,
            text=label,
            font=("Georgia", 11, "bold"),
            fg="#f6b6cc",
            bg="#3b1f52",
        ).pack(pady=(0, 10))

        text_box = tk.Text(
            body,
            bg="#f08aae",
            fg="#2f2955",
            relief="flat",
            font=("Georgia", 11, "bold"),
            height=5,
            width=34,
            insertbackground="#2f2955",
            wrap="word",
        )
        text_box.pack(pady=(0, 4))
        text_box.insert("1.0", current_value)
        text_box.focus()

        def confirm():
            assign(text_box.get("1.0", "end-1c").strip())
            top.destroy()
            self._redraw(self.canvas.winfo_width(), self.canvas.winfo_height())

        self._popup_action_button(body, "OK", confirm)

    def _show_info_popup(self, title, lines):
        height = 250 if len(lines) <= 2 else 290
        top = self._open_popup(title, f"480x{height}")
        container = tk.Frame(top, bg="#241235")
        container.pack(fill="both", expand=True, padx=16, pady=16)

        header = tk.Frame(container, bg="#3b1f52", height=32)
        header.pack(fill="x", padx=10, pady=(10, 6))
        header.pack_propagate(False)
        tk.Button(
            header,
            text="X",
            command=top.destroy,
            bg="#3b1f52",
            fg="#f08aae",
            activebackground="#3b1f52",
            activeforeground="#f08aae",
            relief="flat",
            bd=0,
            cursor="hand2",
            font=("Georgia", 12, "bold"),
        ).pack(side="right", padx=8)

        body = tk.Frame(container, bg="#3b1f52")
        body.pack(fill="both", expand=True, padx=12, pady=(0, 12))

        tk.Label(
            body,
            text=title,
            font=("Georgia", 22, "bold"),
            fg="#9be9ff",
            bg="#3b1f52",
        ).pack(pady=(10, 16))

        for line in lines:
            tk.Label(
                body,
                text=line,
                font=("Georgia", 14, "bold"),
                fg="#f6b6cc",
                bg="#3b1f52",
                wraplength=360,
                justify="center",
            ).pack(pady=5)

        self._popup_action_button(body, "OK", top.destroy)

    def _popup_action_button(self, parent, text, command):
        button_wrap = tk.Frame(parent, bg="#3b1f52")
        button_wrap.pack(pady=(20, 8), side="bottom")

        button = tk.Button(
            button_wrap,
            text=text,
            bg="#f08aae",
            fg="#2f2955",
            font=("Georgia", 11, "bold"),
            width=12,
            height=1,
            cursor="hand2",
            relief="flat",
            bd=0,
            activebackground="#f08aae",
            activeforeground="#2f2955",
            command=command,
        )
        button.pack(ipady=6)

    def _edit_team_name(self):
        self._open_input_popup(
            "Register Team",
            "Enter team name",
            self.team_name,
            lambda value: setattr(self, "team_name", value),
        )

    def _edit_member_count(self):
        self._open_input_popup(
            "Register Team",
            "Enter number of members",
            self.member_count,
            lambda value: setattr(self, "member_count", value),
        )

    def _edit_queries(self):
        self._open_multiline_popup(
            "Register Team",
            "Enter additional queries",
            self.additional_queries,
            lambda value: setattr(self, "additional_queries", value),
        )

    def _confirm_spot(self):
        self._show_info_popup(
            "Team Registered",
            [
                f"Team: {self.team_name or 'Not selected'}",
                f"Members: {self.member_count or 'Not selected'}",
            ],
        )

    def _draw_fallback(self, W, H):
        self.canvas.create_rectangle(0, 0, W, H, fill="#0d1b2e", outline="")
        self.canvas.create_text(
            W / 2,
            H / 2 - 20,
            text="Book_Table_Page team.png not found",
            fill="#f8c059",
            font=("Georgia", 24, "bold"),
        )
        self.canvas.create_text(
            W / 2,
            H / 2 + 15,
            text="Place the image in the same folder as this file.",
            fill="#ffffff",
            font=("Georgia", 14),
        )


if __name__ == "__main__":
    enable_windows_dpi_awareness()
    root = tk.Tk()
    root.title("Calico Register Team")
    root.geometry(f"{WIN_W}x{WIN_H}")
    root.minsize(MIN_W, MIN_H)
    root.configure(bg="#0b1123")
    screen = TeamRegisterScreen(root)
    screen.canvas.pack(fill="both", expand=True)
    root.mainloop()
