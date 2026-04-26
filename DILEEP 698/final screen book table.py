from pathlib import Path
import calendar
from datetime import datetime
import tkinter as tk
import tkinter.font as tkfont

import customtkinter as ctk
from PIL import Image, ImageTk

from utils import ResizableScreen, WIN_W, WIN_H, MIN_W, MIN_H
from calico_header import CommonHeader


HERE = Path(__file__).resolve().parent
BOOK_TABLE_IMAGE = HERE / "book_table_page.png"


class BookTableScreen(ResizableScreen):
    DESIGN_W = 1294
    DESIGN_H = 750
    HEADER_H = 142

    def __init__(self, root, on_show_home=None, on_show_browse_games=None, on_show_book_table=None, on_show_cart=None, on_show_team=None, on_show_wish=None):
        super().__init__(root)
        self.header = CommonHeader(BOOK_TABLE_IMAGE)
        self.left_date = ""
        self.left_time = ""
        self.right_date = ""
        self.right_time = ""
        self.right_games = ""
        self.active_field = None
        self.active_game_dropdown = False
        self.right_game_options = ["Valorant", "FIFA", "Tekken", "COD"]
        self._body_photo = None
        self.on_show_home = on_show_home or (lambda: None)
        self.on_show_browse_games = on_show_browse_games or (lambda: None)
        self.on_show_book_table = on_show_book_table or (lambda: None)
        self.on_show_cart = on_show_cart or (lambda: None)
        self.on_show_team = on_show_team or (lambda: None)
        self.on_show_wish = on_show_wish or (lambda: None)
        now = datetime.now()
        self._calendar_year = now.year
        self._calendar_month = now.month
        self.canvas.bind("<Key>", self._handle_keypress)
        self.root.winfo_toplevel().bind_all("<Key>", self._handle_keypress, add="+")

    def build(self, W, H):
        self.canvas.configure(bg="#0b1123")
        if BOOK_TABLE_IMAGE.exists():
            self._draw_from_reference(W, H)
        else:
            self._draw_fallback(W, H)

    def _draw_from_reference(self, W, H):
        header_h = max(56, int(self.HEADER_H * H / self.DESIGN_H))
        self.header.draw(self.canvas, W, header_h, callbacks=self._header_callbacks())

        src = Image.open(BOOK_TABLE_IMAGE)
        body = src.crop((0, self.HEADER_H, src.width, src.height))
        resized = body.resize((max(1, W), max(1, H - header_h)), Image.LANCZOS)
        self._body_photo = ImageTk.PhotoImage(resized)
        self.canvas.create_image(0, header_h, anchor="nw", image=self._body_photo)

        self._bind_regions(W, H, header_h)
        self._draw_values(W, H, header_h)

    def _header_callbacks(self):
        return {
            "home": self.on_show_home,
            "browse": self.on_show_browse_games,
            "book": self.on_show_book_table,
            "cart": self.on_show_cart,
            "wish": self.on_show_wish,
            "account": lambda: self._notify("Account"),
        }

    def _bind_regions(self, W, H, header_h):
        sx = W / self.DESIGN_W
        sy = H / self.DESIGN_H

        self._click_region(287, 337, 473, 382, sx, sy, header_h, self._select_left_date)
        self._click_region(288, 412, 473, 457, sx, sy, header_h, self._select_left_time)
        self._click_region(276, 560, 451, 611, sx, sy, header_h, self._book_card_table)

        self._click_region(864, 337, 1050, 382, sx, sy, header_h, self._select_right_date)
        self._click_region(864, 412, 1050, 457, sx, sy, header_h, self._select_right_time)
        self._click_region(863, 485, 1005, 530, sx, sy, header_h, self._select_right_games)
        self._click_region(1006, 485, 1051, 530, sx, sy, header_h, self._toggle_right_games_dropdown)
        self._click_region(804, 560, 1000, 611, sx, sy, header_h, self._book_esports_table)

    def _click_region(self, x1, y1, x2, y2, sx, sy, header_h, command):
        by1 = header_h + (y1 - self.HEADER_H) * sy
        by2 = header_h + (y2 - self.HEADER_H) * sy
        hit = self.canvas.create_rectangle(x1 * sx, by1, x2 * sx, by2, outline="", fill="")
        self.canvas.tag_bind(hit, "<Button-1>", lambda e, cb=command: cb())
        self.canvas.tag_bind(hit, "<Enter>", lambda e: self.canvas.config(cursor="hand2"))
        self.canvas.tag_bind(hit, "<Leave>", lambda e: self.canvas.config(cursor=""))

    def _draw_values(self, W, H, header_h):
        sx = W / self.DESIGN_W
        sy = H / self.DESIGN_H
        font_size = max(8, int(10 * sx))
        color = "#4f2b60"
        bold_font = ("Georgia", font_size, "bold")
        font_obj = tkfont.Font(self.root, font=bold_font)

        values = [
            (self.left_date, 380, 359, "center"),
            (self.left_time, 380, 434, "center"),
            (self.right_date, 958, 359, "center"),
            (self.right_time, 958, 434, "center"),
        ]
        for text, x, y, anchor in values:
            if text:
                self.canvas.create_text(
                    x * sx,
                    header_h + (y - self.HEADER_H) * sy,
                    text=text,
                    fill=color,
                    font=bold_font,
                    anchor=anchor,
                )
        self._draw_right_games_value(sx, sy, header_h, font_obj, color, bold_font)
        self._draw_game_dropdown(W, H, header_h)

    def _draw_right_games_value(self, sx, sy, header_h, font_obj, color, bold_font):
        x1, y1, x2, y2 = (863, 485, 1051, 530)
        start_x = (x1 + 52) * sx
        text_y = header_h + ((y1 + y2) / 2 - self.HEADER_H) * sy
        max_text_x = (x2 - 38) * sx
        max_width = max_text_x - start_x
        draw_text = self._fit_text_to_width(self.right_games, font_obj, max_width)
        if draw_text:
            self.canvas.create_text(
                start_x,
                text_y,
                text=draw_text,
                fill=color,
                font=bold_font,
                anchor="w",
            )
        if self.active_field == "right_games":
            caret_x = min(start_x + font_obj.measure(draw_text) + 3 * sx, max_text_x)
            caret_half = max(7 * sy, ((y2 - y1) * sy) / 4)
            self.canvas.create_line(
                caret_x,
                text_y - caret_half,
                caret_x,
                text_y + caret_half,
                fill=color,
                width=max(1, int(2 * sx)),
            )

    def _draw_game_dropdown(self, W, H, header_h):
        if not self.active_game_dropdown:
            return
        sx = W / self.DESIGN_W
        sy = H / self.DESIGN_H
        x1, y1, x2, y2 = (863, 485, 1051, 530)
        panel_x1 = x1 * sx
        panel_x2 = x2 * sx
        row_h = max(20, 30 * sy)
        top = header_h + (y2 - self.HEADER_H + 6) * sy
        for idx, option in enumerate(self.right_game_options):
            oy1 = top + idx * (row_h + 4 * sy)
            oy2 = oy1 + row_h
            fill = "#f6a3c0" if option != self.right_games else "#ffd166"
            rect = self.canvas.create_rectangle(panel_x1, oy1, panel_x2, oy2, fill=fill, outline="")
            txt = self.canvas.create_text((panel_x1 + panel_x2) / 2, (oy1 + oy2) / 2, text=option, fill="#2f2955", font=("Georgia", max(8, int(10 * sx)), "bold"))
            for item in (rect, txt):
                self.canvas.tag_bind(item, "<Button-1>", lambda e, value=option: self._set_right_game(value))
                self.canvas.tag_bind(item, "<Enter>", lambda e: self.canvas.config(cursor="hand2"))
                self.canvas.tag_bind(item, "<Leave>", lambda e: self.canvas.config(cursor=""))

    def _open_picker_window(self, title, size="360x340"):
        width, height = [int(part) for part in size.split("x")]
        top = ctk.CTkToplevel(self.root)
        top.withdraw()
        top.resizable(False, False)
        top.configure(fg_color="#241235")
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
        top.grab_set()
        return top

    def _open_date_picker(self, title, assign):
        top = self._open_picker_window(title, "360x420")
        container = ctk.CTkFrame(top, fg_color="#241235")
        container.pack(fill="both", expand=True, padx=16, pady=16)

        header = ctk.CTkFrame(container, fg_color="transparent")
        header.pack(fill="x", pady=(0, 8))

        month_label = ctk.CTkLabel(
            header,
            text="",
            font=("Georgia", 20, "bold"),
            text_color="#f6b6cc",
        )
        month_label.pack(side="top", pady=(0, 8))

        days_frame = ctk.CTkFrame(container, fg_color="#3b1f52", corner_radius=16)
        days_frame.pack(fill="both", expand=True)

        ctk.CTkButton(
            container,
            text="✕  Cancel",
            command=top.destroy,
            fg_color="#6a1a3a",
            hover_color="#8b2a4a",
            text_color="#f6b6cc",
            corner_radius=18,
            width=140,
        ).pack(pady=(8, 0))

        def render():
            for widget in days_frame.winfo_children():
                widget.destroy()
            month_label.configure(
                text=f"{calendar.month_name[self._calendar_month]} {self._calendar_year}"
            )
            nav = ctk.CTkFrame(days_frame, fg_color="transparent")
            nav.pack(fill="x", pady=(10, 6), padx=10)
            ctk.CTkButton(
                nav,
                text="<",
                width=36,
                command=prev_month,
                fg_color="#f08aae",
                hover_color="#df709a",
                text_color="#2f2955",
            ).pack(side="left")
            ctk.CTkButton(
                nav,
                text=">",
                width=36,
                command=next_month,
                fg_color="#f08aae",
                hover_color="#df709a",
                text_color="#2f2955",
            ).pack(side="right")

            week = ctk.CTkFrame(days_frame, fg_color="transparent")
            week.pack(fill="x", padx=12)
            for day_name in ["Mo", "Tu", "We", "Th", "Fr", "Sa", "Su"]:
                ctk.CTkLabel(
                    week,
                    text=day_name,
                    width=44,
                    text_color="#9be9ff",
                    font=("Georgia", 12, "bold"),
                ).pack(side="left", padx=2, pady=(0, 4))

            cal = calendar.monthcalendar(self._calendar_year, self._calendar_month)
            for row in cal:
                row_frame = ctk.CTkFrame(days_frame, fg_color="transparent")
                row_frame.pack(fill="x", padx=12, pady=2)
                for day in row:
                    text = "" if day == 0 else str(day)
                    button = ctk.CTkButton(
                        row_frame,
                        text=text,
                        width=44,
                        height=34,
                        fg_color="#f08aae" if day else "#3b1f52",
                        hover_color="#df709a" if day else "#3b1f52",
                        text_color="#2f2955" if day else "#3b1f52",
                        command=(lambda d=day: select_day(d)) if day else None,
                    )
                    button.pack(side="left", padx=2)

        def prev_month():
            self._calendar_month -= 1
            if self._calendar_month == 0:
                self._calendar_month = 12
                self._calendar_year -= 1
            render()

        def next_month():
            self._calendar_month += 1
            if self._calendar_month == 13:
                self._calendar_month = 1
                self._calendar_year += 1
            render()

        def select_day(day):
            assign(f"{self._calendar_month:02d}/{day:02d}/{self._calendar_year}")
            top.destroy()
            self.canvas.focus_set()
            self._redraw(self.canvas.winfo_width(), self.canvas.winfo_height())

        render()

    def _open_time_picker(self, title, assign):
        top = self._open_picker_window(title, "320x250")
        container = ctk.CTkFrame(top, fg_color="#241235")
        container.pack(fill="both", expand=True, padx=18, pady=18)

        ctk.CTkLabel(
            container,
            text="Select Time",
            font=("Georgia", 20, "bold"),
            text_color="#f6b6cc",
        ).pack(pady=(8, 14))

        now = datetime.now()
        hour_var = ctk.StringVar(value=f"{(now.hour % 12) or 12:02d}")
        minute_var = ctk.StringVar(value=f"{now.minute:02d}")
        ampm_var = ctk.StringVar(value="AM" if now.hour < 12 else "PM")

        selectors = ctk.CTkFrame(container, fg_color="transparent")
        selectors.pack(pady=10)

        hour_menu = ctk.CTkOptionMenu(
            selectors,
            values=[f"{i:02d}" for i in range(1, 13)],
            variable=hour_var,
            width=80,
            fg_color="#f08aae",
            button_color="#f08aae",
            button_hover_color="#df709a",
            text_color="#2f2955",
        )
        hour_menu.pack(side="left", padx=6)

        minute_menu = ctk.CTkOptionMenu(
            selectors,
            values=[f"{i:02d}" for i in range(0, 60, 5)],
            variable=minute_var,
            width=80,
            fg_color="#f08aae",
            button_color="#f08aae",
            button_hover_color="#df709a",
            text_color="#2f2955",
        )
        minute_menu.pack(side="left", padx=6)

        ampm_menu = ctk.CTkOptionMenu(
            selectors,
            values=["AM", "PM"],
            variable=ampm_var,
            width=80,
            fg_color="#f08aae",
            button_color="#f08aae",
            button_hover_color="#df709a",
            text_color="#2f2955",
        )
        ampm_menu.pack(side="left", padx=6)

        def confirm():
            assign(f"{hour_var.get()}:{minute_var.get()} {ampm_var.get()}")
            top.destroy()
            self.canvas.focus_set()
            self._redraw(self.canvas.winfo_width(), self.canvas.winfo_height())

        ctk.CTkButton(
            container,
            text="Confirm",
            command=confirm,
            fg_color="#f08aae",
            hover_color="#df709a",
            text_color="#2f2955",
            corner_radius=18,
            width=140,
        ).pack(pady=(18, 8))

    def _open_game_picker(self, title, assign):
        top = self._open_picker_window(title, "360x220")
        container = ctk.CTkFrame(top, fg_color="#241235")
        container.pack(fill="both", expand=True, padx=18, pady=18)

        ctk.CTkLabel(
            container,
            text="Enter Game Name",
            font=("Georgia", 20, "bold"),
            text_color="#f6b6cc",
        ).pack(pady=(6, 14))

        entry = ctk.CTkEntry(
            container,
            width=260,
            height=38,
            corner_radius=18,
            fg_color="#f08aae",
            text_color="#2f2955",
            border_color="#f6b6cc",
            placeholder_text="Game name",
            placeholder_text_color="#7a4764",
        )
        entry.pack(pady=(0, 18))
        entry.focus()

        def confirm():
            value = entry.get().strip()
            if value:
                assign(value)
                top.destroy()
                self.canvas.focus_set()
                self._redraw(self.canvas.winfo_width(), self.canvas.winfo_height())

        ctk.CTkButton(
            container,
            text="Confirm",
            command=confirm,
            fg_color="#f08aae",
            hover_color="#df709a",
            text_color="#2f2955",
            corner_radius=18,
            width=150,
        ).pack()

    def _select_left_date(self):
        self._open_date_picker("Card Leagues Date", lambda value: setattr(self, "left_date", value))

    def _select_left_time(self):
        self._open_time_picker("Card Leagues Time", lambda value: setattr(self, "left_time", value))

    def _select_right_date(self):
        self._open_date_picker("Esports Leagues Date", lambda value: setattr(self, "right_date", value))

    def _select_right_time(self):
        self._open_time_picker("Esports Leagues Time", lambda value: setattr(self, "right_time", value))

    def _select_right_games(self):
        self.active_field = "right_games"
        self.active_game_dropdown = False
        self.canvas.focus_set()
        self._redraw(self.canvas.winfo_width(), self.canvas.winfo_height())

    def _toggle_right_games_dropdown(self):
        self.active_field = None
        self.active_game_dropdown = not self.active_game_dropdown
        self._redraw(self.canvas.winfo_width(), self.canvas.winfo_height())

    def _set_right_game(self, value):
        self.right_games = value
        self.active_field = None
        self.active_game_dropdown = False
        self._redraw(self.canvas.winfo_width(), self.canvas.winfo_height())

    def _close_right_games_dropdown(self, redraw=True):
        if self.active_game_dropdown:
            self.active_game_dropdown = False
            if redraw:
                self._redraw(self.canvas.winfo_width(), self.canvas.winfo_height())

    def _book_card_table(self):
        self.active_field = None
        self._close_right_games_dropdown()
        self.on_show_team()

    def _book_esports_table(self):
        self.active_field = None
        self._close_right_games_dropdown()
        self.on_show_team()

    def _handle_keypress(self, event):
        if self.active_field != "right_games":
            return
        if event.keysym == "BackSpace":
            self.right_games = self.right_games[:-1]
        elif event.keysym == "space":
            if len(self.right_games) >= 18:
                return "break"
            self.right_games += " "
        elif event.keysym in {"Tab", "Return", "Escape", "Shift_L", "Shift_R", "Control_L", "Control_R", "Alt_L", "Alt_R"}:
            if event.keysym == "Escape":
                self.active_field = None
            self._redraw(self.canvas.winfo_width(), self.canvas.winfo_height())
            return "break"
        elif len(event.char) == 1 and event.char.isprintable():
            if len(self.right_games) >= 18:
                return "break"
            self.right_games += event.char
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

    def _notify(self, label):
        self._show_info_popup("Navigation", [f"{label} clicked."])

    def _show_info_popup(self, title, lines):
        height = 210 if len(lines) <= 2 else 235
        top = self._open_picker_window(title, f"360x{height}")
        container = ctk.CTkFrame(top, fg_color="#241235", corner_radius=18)
        container.pack(fill="both", expand=True, padx=16, pady=16)

        ctk.CTkLabel(
            container,
            text=title,
            font=("Georgia", 20, "bold"),
            text_color="#9be9ff",
        ).pack(pady=(10, 12))

        body = ctk.CTkFrame(container, fg_color="#3b1f52", corner_radius=16)
        body.pack(fill="x", padx=16, pady=(0, 14))

        for line in lines:
            ctk.CTkLabel(
                body,
                text=line,
                font=("Georgia", 14, "bold"),
                text_color="#f6b6cc",
                wraplength=250,
                justify="center",
            ).pack(pady=4)

        def _ok():
            top.destroy()
            self.canvas.focus_set()

        ctk.CTkButton(
            container,
            text="OK",
            command=_ok,
            fg_color="#f08aae",
            hover_color="#df709a",
            text_color="#2f2955",
            corner_radius=18,
            width=140,
        ).pack(pady=(0, 10))

    def _draw_fallback(self, W, H):
        self.canvas.create_rectangle(0, 0, W, H, fill="#0d1b2e", outline="")
        self.canvas.create_text(
            W / 2,
            H / 2 - 30,
            text="book_table_page.png not found",
            fill="#f8c059",
            font=("Georgia", 24, "bold"),
        )
        self.canvas.create_text(
            W / 2,
            H / 2 + 10,
            text="Place the image in the same folder as this file.",
            fill="#ffffff",
            font=("Georgia", 14),
        )


if __name__ == "__main__":
    root = ctk.CTk()
    root.title("Calico Book Table")
    root.geometry(f"{WIN_W}x{WIN_H}")
    root.minsize(MIN_W, MIN_H)
    root.configure(fg_color="#0b1123")
    screen = BookTableScreen(root)
    screen.canvas.pack(fill="both", expand=True)
    root.mainloop()
