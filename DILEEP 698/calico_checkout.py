from pathlib import Path
import calendar
from datetime import datetime
import tkinter as tk
from tkinter import messagebox, ttk

import customtkinter as ctk
from PIL import Image, ImageTk

from utils import ResizableScreen, WIN_W, WIN_H, MIN_W, MIN_H
from calico_header import CommonHeader


HERE = Path(__file__).resolve().parent
CHECKOUT_IMAGE = HERE / "Checkout_page.png"


class CheckoutScreen(ResizableScreen):
    DESIGN_W = 1294
    DESIGN_H = 750
    HEADER_H = 142

    def __init__(self, root, on_show_home=None, on_show_browse_games=None, on_show_book_table=None, on_show_cart=None, on_finish_purchase=None, on_show_account=None, on_show_wish=None):
        super().__init__(root)
        self.header = CommonHeader(CHECKOUT_IMAGE)
        self.payment_mode = "cash"
        self.pickup_value = ""
        self._screen_photo = None
        self.on_show_home = on_show_home or (lambda: None)
        self.on_show_browse_games = on_show_browse_games or (lambda: None)
        self.on_show_book_table = on_show_book_table or (lambda: None)
        self.on_show_cart = on_show_cart or (lambda: None)
        self.on_finish_purchase = on_finish_purchase or (lambda: None)
        self.on_show_account = on_show_account or (lambda: None)
        self.on_show_wish = on_show_wish or (lambda: None)
        now = datetime.now()
        self._calendar_year = now.year
        self._calendar_month = now.month

    def build(self, W, H):
        self.canvas.configure(bg="#0b1123")

        if CHECKOUT_IMAGE.exists():
            self._draw_from_reference(W, H)
        else:
            self._draw_fallback(W, H)

    def _draw_from_reference(self, W, H):
        src = Image.open(CHECKOUT_IMAGE)
        scale = min(W / self.DESIGN_W, H / self.DESIGN_H)
        draw_w = max(1, int(self.DESIGN_W * scale))
        draw_h = max(1, int(self.DESIGN_H * scale))
        offset_x = (W - draw_w) / 2
        offset_y = (H - draw_h) / 2

        resized = src.resize((draw_w, draw_h), Image.LANCZOS)
        self._screen_photo = ImageTk.PhotoImage(resized)
        self.canvas.create_image(offset_x, offset_y, anchor="nw", image=self._screen_photo)

        self._bind_header_regions(scale, offset_x, offset_y)
        self._bind_checkout_regions(scale, offset_x, offset_y)
        if self.pickup_value:
            self._draw_pickup_value(scale, offset_x, offset_y)

    def _header_callbacks(self):
        return {
            "home": self.on_show_home,
            "browse": self.on_show_browse_games,
            "book": self.on_show_book_table,
            "cart": self.on_show_cart,
            "wish": self.on_show_wish,
            "account": self.on_show_account,
        }

    def _bind_header_regions(self, scale, offset_x, offset_y):
        regions = {
            "home": (28, 34, 252, 123),
            "browse": (278, 32, 637, 123),
            "book": (669, 29, 1004, 121),
            "cart": (1043, 24, 1131, 126),
            "wish": (1134, 23, 1212, 126),
            "account": (1212, 23, 1287, 126),
        }
        callbacks = self._header_callbacks()
        for name, (x1, y1, x2, y2) in regions.items():
            hit = self.canvas.create_rectangle(
                offset_x + x1 * scale,
                offset_y + y1 * scale,
                offset_x + x2 * scale,
                offset_y + y2 * scale,
                outline="",
                fill="",
            )
            callback = callbacks.get(name)
            if callback:
                self.canvas.tag_bind(hit, "<Button-1>", lambda e, cb=callback: cb())
                self.canvas.tag_bind(hit, "<Enter>", lambda e: self.canvas.config(cursor="hand2"))
                self.canvas.tag_bind(hit, "<Leave>", lambda e: self.canvas.config(cursor=""))

    def _bind_checkout_regions(self, scale, offset_x, offset_y):
        self._click_region(548, 228, 744, 296, scale, offset_x, offset_y, lambda: self._set_mode("cash"))
        self._click_region(756, 228, 920, 296, scale, offset_x, offset_y, lambda: self._set_mode("card"))
        self._click_region(548, 404, 785, 458, scale, offset_x, offset_y, self._select_pickup_time)
        self._click_region(348, 548, 950, 658, scale, offset_x, offset_y, self._finish_purchase)

    def _click_region(self, x1, y1, x2, y2, scale, offset_x, offset_y, command):
        hit = self.canvas.create_rectangle(
            offset_x + x1 * scale,
            offset_y + y1 * scale,
            offset_x + x2 * scale,
            offset_y + y2 * scale,
            outline="",
            fill=""
        )
        self.canvas.tag_bind(hit, "<Button-1>", lambda e, cb=command: cb())
        self.canvas.tag_bind(hit, "<Enter>", lambda e: self.canvas.config(cursor="hand2"))
        self.canvas.tag_bind(hit, "<Leave>", lambda e: self.canvas.config(cursor=""))

    def _draw_pickup_value(self, scale, offset_x, offset_y):
        x = offset_x + 625 * scale
        y = offset_y + 431 * scale
        size = max(7, int(10 * scale))
        display_value = self.pickup_value
        try:
            parsed = datetime.strptime(self.pickup_value, "%m/%d/%Y %I:%M %p")
            display_value = parsed.strftime("%m/%d %I:%M %p").replace(" 0", " ")
        except ValueError:
            if len(display_value) > 16:
                display_value = display_value[:16]
        self.canvas.create_text(
            x,
            y,
            text=display_value,
            fill="#213000",
            font=("Georgia", size, "bold"),
            anchor="w",
        )

    def _set_mode(self, mode):
        self.payment_mode = mode
        if mode == "card":
            self._show_card_popup()

    def _show_card_popup(self):
        top = self._open_popup("Card Payment", "420x220")
        container = tk.Frame(top, bg="#314b17", padx=18, pady=18)
        container.pack(fill="both", expand=True, padx=14, pady=14)
        self._popup_header(container, "Card Payment", top)

        tk.Label(
            container,
            text="This mode of payment is only available in store.",
            font=("Georgia", 10, "bold"),
            fg="#f2ff4b",
            bg="#314b17",
            wraplength=330,
            justify="center",
        ).pack(pady=(18, 16))

        tk.Button(
            container,
            text="OK",
            command=top.destroy,
            bg="#f2ff4b",
            fg="#22350f",
            activebackground="#dbe83f",
            activeforeground="#22350f",
            relief="flat",
            font=("Georgia", 10, "bold"),
            width=12,
        ).pack(ipady=6)

    def _show_warning_popup(self, title, message):
        top = self._open_popup(title, "420x220")
        container = tk.Frame(top, bg="#314b17", padx=18, pady=18)
        container.pack(fill="both", expand=True, padx=14, pady=14)
        self._popup_header(container, title, top)

        tk.Label(
            container,
            text=message,
            font=("Georgia", 10, "bold"),
            fg="#f2ff4b",
            bg="#314b17",
            wraplength=330,
            justify="center",
        ).pack(pady=(18, 16))

        tk.Button(
            container,
            text="OK",
            command=top.destroy,
            bg="#f2ff4b",
            fg="#22350f",
            activebackground="#dbe83f",
            activeforeground="#22350f",
            relief="flat",
            font=("Georgia", 10, "bold"),
            width=12,
        ).pack(ipady=6)

    def _open_popup(self, title, size, show_header_title=True):
        width, height = [int(part) for part in size.split("x")]
        top = tk.Toplevel(self.root)
        top.withdraw()
        top.resizable(False, False)
        top.configure(bg="#22350f")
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

    def _popup_header(self, parent, title, top, show_title=True):
        header = tk.Frame(parent, bg="#314b17", height=28)
        header.pack(fill="x", pady=(0, 10))
        header.pack_propagate(False)

        tk.Label(
            header,
            text=title if show_title else "",
            bg="#314b17",
            fg="#67e8ff",
            font=("Georgia", 11, "bold"),
        ).pack(side="left", padx=4, pady=2)

        close_btn = tk.Label(
            header,
            text="X",
            bg="#314b17",
            fg="#f2ff4b",
            font=("Georgia", 11, "bold"),
            cursor="hand2",
        )
        close_btn.pack(side="right", padx=4, pady=2)
        close_btn.bind("<Button-1>", lambda e: top.destroy())

    def _select_pickup_time(self):
        top = self._open_popup("Pickup Schedule", "500x660", show_header_title=False)
        container = tk.Frame(top, bg="#314b17", padx=10, pady=8)
        container.pack(fill="both", expand=True, padx=10, pady=8)
        self._popup_header(container, "Pickup Schedule", top, show_title=False)

        tk.Label(
            container,
            text="Select Pickup Schedule",
            font=("Georgia", 17, "bold"),
            fg="#67e8ff",
            bg="#314b17",
        ).pack(pady=(4, 4))

        month_label = tk.Label(
            container,
            text="",
            font=("Georgia", 15, "bold"),
            fg="#f2ff4b",
            bg="#314b17",
        )
        month_label.pack()

        selected_label = tk.Label(
            container,
            text="Selected: none",
            font=("Georgia", 9, "bold"),
            fg="#f2ff4b",
            bg="#314b17",
            wraplength=380,
            justify="center",
        )
        selected_label.pack(pady=(2, 2))

        calendar_box = tk.Frame(container, bg="#496b1f", padx=7, pady=6)
        calendar_box.pack(fill="x", padx=8, pady=(4, 4))

        time_box = tk.Frame(container, bg="#496b1f", padx=10, pady=10)
        time_box.pack(fill="x", padx=8, pady=(0, 4))

        selected = {"date": None}

        def render_calendar():
            for widget in calendar_box.winfo_children():
                widget.destroy()

            month_label.configure(
                text=f"{calendar.month_name[self._calendar_month]} {self._calendar_year}"
            )

            nav = tk.Frame(calendar_box, bg="#496b1f")
            nav.pack(fill="x", padx=10, pady=(4, 4))

            tk.Button(
                nav,
                text="<",
                width=3,
                bg="#f2ff4b",
                fg="#22350f",
                activebackground="#dbe83f",
                activeforeground="#22350f",
                relief="flat",
                command=prev_month,
            ).pack(side="left")
            tk.Button(
                nav,
                text=">",
                width=3,
                bg="#f2ff4b",
                fg="#22350f",
                activebackground="#dbe83f",
                activeforeground="#22350f",
                relief="flat",
                command=next_month,
            ).pack(side="right")

            row = tk.Frame(calendar_box, bg="#496b1f")
            row.pack(fill="x", padx=8)
            for day_name in ["Mo", "Tu", "We", "Th", "Fr", "Sa", "Su"]:
                tk.Label(
                    row,
                    text=day_name,
                    width=4,
                    fg="#67e8ff",
                    bg="#496b1f",
                    font=("Georgia", 10, "bold"),
                ).pack(side="left", padx=1, pady=(0, 3))

            for week in calendar.monthcalendar(self._calendar_year, self._calendar_month):
                week_row = tk.Frame(calendar_box, bg="#496b1f")
                week_row.pack(fill="x", padx=8, pady=0)
                for day in week:
                    label = "" if day == 0 else str(day)
                    button = tk.Button(
                        week_row,
                        text=label,
                        width=5,
                        bg="#f2ff4b" if day else "#496b1f",
                        fg="#22350f" if day else "#496b1f",
                        activebackground="#dbe83f" if day else "#496b1f",
                        activeforeground="#22350f" if day else "#496b1f",
                        relief="flat",
                        font=("Georgia", 10, "bold"),
                        command=(lambda d=day: pick_day(d)) if day else None,
                    )
                    button.pack(side="left", padx=1, ipadx=2, ipady=1)

        def prev_month():
            self._calendar_month -= 1
            if self._calendar_month == 0:
                self._calendar_month = 12
                self._calendar_year -= 1
            render_calendar()

        def next_month():
            self._calendar_month += 1
            if self._calendar_month == 13:
                self._calendar_month = 1
                self._calendar_year += 1
            render_calendar()

        def pick_day(day):
            selected["date"] = f"{self._calendar_month:02d}/{day:02d}/{self._calendar_year}"
            month_label.configure(text=f"{calendar.month_name[self._calendar_month]} {day}, {self._calendar_year}")
            selected_label.configure(
                text=f"Selected: {selected['date']} {hour_var.get()}:{minute_var.get()} {ampm_var.get()}"
            )

        render_calendar()

        tk.Label(
            time_box,
            text="Select Time",
            font=("Georgia", 18, "bold"),
            fg="#67e8ff",
            bg="#496b1f",
        ).pack(pady=(6, 10))

        now = datetime.now()
        hour_var = tk.StringVar(value=f"{(now.hour % 12) or 12:02d}")
        minute_var = tk.StringVar(value=f"{(now.minute // 5) * 5:02d}")
        ampm_var = tk.StringVar(value="AM" if now.hour < 12 else "PM")

        style = ttk.Style(top)
        style.theme_use("clam")
        style.configure(
            "Calico.TCombobox",
            fieldbackground="#f2ff4b",
            background="#f2ff4b",
            foreground="#22350f",
            arrowcolor="#22350f",
            bordercolor="#496b1f",
            lightcolor="#f2ff4b",
            darkcolor="#f2ff4b",
            padding=4,
            arrowsize=14,
        )
        style.map(
            "Calico.TCombobox",
            fieldbackground=[("readonly", "#f2ff4b")],
            background=[("readonly", "#f2ff4b")],
            foreground=[("readonly", "#22350f")],
        )

        time_row = tk.Frame(time_box, bg="#496b1f")
        time_row.pack(pady=(0, 6))

        for values, variable in [
            ([f"{i:02d}" for i in range(1, 13)], hour_var),
            ([f"{i:02d}" for i in range(0, 60, 5)], minute_var),
            (["AM", "PM"], ampm_var),
        ]:
            combo = ttk.Combobox(
                time_row,
                values=values,
                textvariable=variable,
                width=6,
                state="readonly",
                style="Calico.TCombobox",
                font=("Georgia", 11, "bold"),
            )
            combo.pack(side="left", padx=4)
            combo.bind(
                "<<ComboboxSelected>>",
                lambda e: selected_label.configure(
                    text=(
                        "Selected: "
                        + (
                            f"{selected['date']} {hour_var.get()}:{minute_var.get()} {ampm_var.get()}"
                            if selected["date"]
                            else f"none ({hour_var.get()}:{minute_var.get()} {ampm_var.get()})"
                        )
                    )
                ),
            )

        def confirm():
            if not selected["date"]:
                self._show_warning_popup("Pickup Schedule", "Please select a date first.")
                return
            self.pickup_value = (
                f"{selected['date']} {hour_var.get()}:{minute_var.get()} {ampm_var.get()}"
            )
            top.destroy()
            self._redraw(self.canvas.winfo_width(), self.canvas.winfo_height())

        tk.Button(
            container,
            text="OK",
            command=confirm,
            bg="#f2ff4b",
            fg="#22350f",
            activebackground="#dbe83f",
            activeforeground="#22350f",
            relief="flat",
            width=16,
            font=("Georgia", 11, "bold"),
        ).pack(pady=(6, 2), ipady=7)

    def _finish_purchase(self):
        pickup = self.pickup_value or "Not selected"
        top = self._open_popup("Purchase Summary", "430x270", show_header_title=False)
        container = tk.Frame(top, bg="#314b17", padx=18, pady=18)
        container.pack(fill="both", expand=True, padx=14, pady=14)
        self._popup_header(container, "Purchase Summary", top, show_title=False)

        tk.Label(
            container,
            text="Purchase Summary",
            font=("Georgia", 16, "bold"),
            fg="#67e8ff",
            bg="#314b17",
        ).pack(pady=(4, 10))

        tk.Label(
            container,
            text=f"Mode: {self.payment_mode.title()}",
            font=("Georgia", 11, "bold"),
            fg="#f2ff4b",
            bg="#314b17",
        ).pack(pady=(0, 6))

        tk.Label(
            container,
            text=f"Pickup: {pickup}",
            font=("Georgia", 11, "bold"),
            fg="#f2ff4b",
            bg="#314b17",
            wraplength=340,
            justify="center",
        ).pack(pady=(0, 16))

        tk.Button(
            container,
            text="OK",
            command=top.destroy,
            bg="#f2ff4b",
            fg="#22350f",
            activebackground="#dbe83f",
            activeforeground="#22350f",
            relief="flat",
            font=("Georgia", 10, "bold"),
            width=12,
        ).pack(pady=(6, 0), ipady=8)

    def _close_purchase_popup(self, top):
        top.destroy()
        self.on_finish_purchase()

    def _notify(self, label):
        messagebox.showinfo("Navigation", f"{label} clicked.")

    def _draw_fallback(self, W, H):
        self.canvas.create_rectangle(0, 0, W, H, fill="#0d1b2e", outline="")
        self.canvas.create_text(
            W / 2,
            H / 2 - 40,
            text="Checkout_page.png not found",
            fill="#f8c059",
            font=("Georgia", 28, "bold"),
        )
        self.canvas.create_text(
            W / 2,
            H / 2 + 10,
            text="Place the image in the same folder as this file.",
            fill="#ffffff",
            font=("Georgia", 16),
        )


if __name__ == "__main__":
    root = ctk.CTk()
    root.title("Calico Checkout")
    root.geometry(f"{WIN_W}x{WIN_H}")
    root.minsize(MIN_W, MIN_H)
    root.configure(fg_color="#0b1123")
    screen = CheckoutScreen(root)
    screen.canvas.pack(fill="both", expand=True)
    root.mainloop()
