from pathlib import Path
import tkinter as tk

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
LEAGUE_BOOKINGS_IMAGE = HERE / "CART_VIEW_PAGE 2.png"


class LeagueBookingsPage(ResizableScreen):
    DESIGN_W = 1294
    DESIGN_H = 750

    def __init__(self, root, on_show_checkout=None, on_show_home=None):
        super().__init__(root)
        self._screen_photo = None
        self.bookings = [
            {
                "team_name": "Jhon Doe",
                "participants": 3,
                "type": "CARD GAMES",
                "status": "Approved",
            },
            {
                "team_name": "Jack Eliot",
                "participants": 1,
                "type": "ESPORTS",
                "status": "Pending",
            },
        ]
        self.on_show_checkout = on_show_checkout or (lambda: None)
        self.on_show_home = on_show_home or self.on_show_checkout

    def set_bookings(self, bookings):
        self.bookings = list(bookings or [])
        self._redraw(self.canvas.winfo_width(), self.canvas.winfo_height())

    def build(self, W, H):
        self.canvas.configure(bg="#0b1123")
        if LEAGUE_BOOKINGS_IMAGE.exists():
            self._draw_from_reference(W, H)
        else:
            self._draw_fallback(W, H)

    def _draw_from_reference(self, W, H):
        src = Image.open(LEAGUE_BOOKINGS_IMAGE)
        scale = min(W / self.DESIGN_W, H / self.DESIGN_H)
        draw_w = max(1, int(self.DESIGN_W * scale))
        draw_h = max(1, int(self.DESIGN_H * scale))
        offset_x = (W - draw_w) / 2
        offset_y = (H - draw_h) / 2

        resized = src.resize((draw_w, draw_h), Image.LANCZOS)
        self._screen_photo = ImageTk.PhotoImage(resized)
        self.canvas.create_image(offset_x, offset_y, anchor="nw", image=self._screen_photo)

        self._mask_sample_data(scale, offset_x, offset_y)
        self._draw_booking_values(scale, offset_x, offset_y)
        self._bind_header_regions(scale, offset_x, offset_y)
        self._bind_action_regions(scale, offset_x, offset_y)

    def _mask_sample_data(self, scale, offset_x, offset_y):
        panel_fill = "#14988a"
        masks = [
            (92, 355, 1160, 463),
        ]
        for x1, y1, x2, y2 in masks:
            self.canvas.create_rectangle(
                offset_x + x1 * scale,
                offset_y + y1 * scale,
                offset_x + x2 * scale,
                offset_y + y2 * scale,
                fill=panel_fill,
                outline=panel_fill,
            )

    def _draw_booking_values(self, scale, offset_x, offset_y):
        row_font = ("Georgia", max(10, int(18 * scale)), "bold")
        status_font = ("Georgia", max(9, int(12 * scale)), "bold")
        color = "#224766"
        row_gap = 63 * scale
        start_y = offset_y + 379 * scale

        name_x = offset_x + 98 * scale
        participant_x = offset_x + 502 * scale
        type_x = offset_x + 788 * scale
        status_x1 = offset_x + 978 * scale
        status_x2 = offset_x + 1124 * scale
        status_h = 42 * scale

        for idx, booking in enumerate(self.bookings[:4], start=1):
            y = start_y + (idx - 1) * row_gap
            team_name = booking.get("team_name") or booking.get("name") or ""
            participants = str(booking.get("participants") or booking.get("members") or "")
            league_type = booking.get("type") or ""
            status = (booking.get("status") or "").strip()

            self.canvas.create_text(
                name_x,
                y,
                text=f"{idx}. {team_name}" if team_name else "",
                fill=color,
                font=row_font,
                anchor="w",
            )
            self.canvas.create_text(
                participant_x,
                y,
                text=participants,
                fill=color,
                font=row_font,
                anchor="center",
            )
            self.canvas.create_text(
                type_x,
                y,
                text=league_type,
                fill=color,
                font=row_font,
                anchor="center",
            )

            if status:
                y1 = y - status_h / 2
                y2 = y + status_h / 2
                self._draw_status_pill(status_x1, y1, status_x2, y2, status, status_font)

    def _draw_status_pill(self, x1, y1, x2, y2, status, font):
        self.canvas.create_oval(x1, y1, x1 + (y2 - y1), y2, fill="#f2ff4b", outline="")
        self.canvas.create_rectangle(
            x1 + (y2 - y1) / 2,
            y1,
            x2 - (y2 - y1) / 2,
            y2,
            fill="#f2ff4b",
            outline="",
        )
        self.canvas.create_oval(x2 - (y2 - y1), y1, x2, y2, fill="#f2ff4b", outline="")
        self.canvas.create_text(
            (x1 + x2) / 2,
            (y1 + y2) / 2,
            text=status,
            fill="#cf2d1d",
            font=font,
            anchor="center",
        )

    def _bind_header_regions(self, scale, offset_x, offset_y):
        regions = {
            "home": (28, 34, 252, 123),
            "account": (1212, 23, 1287, 126),
        }
        callbacks = {
            "home": self.on_show_checkout,
            "account": lambda: self._show_info_popup("Account", ["Account clicked."]),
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

    def _bind_action_regions(self, scale, offset_x, offset_y):
        self._click_region(467, 548, 824, 621, scale, offset_x, offset_y, self._exit_page)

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

    def _open_popup(self, title, size):
        width, height = [int(part) for part in size.split("x")]
        top = tk.Toplevel(self.root)
        top.withdraw()
        top.resizable(False, False)
        top.configure(bg="#1d1033")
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

    def _show_info_popup(self, title, lines):
        top = self._open_popup(title, "420x250")
        container = tk.Frame(top, bg="#28103f")
        container.pack(fill="both", expand=True, padx=16, pady=16)

        header = tk.Frame(container, bg="#3b1f52", height=32)
        header.pack(fill="x", padx=10, pady=(10, 6))
        header.pack_propagate(False)
        tk.Label(
            header,
            text=title,
            font=("Georgia", 12, "bold"),
            fg="#9be9ff",
            bg="#3b1f52",
        ).pack(side="left", padx=10)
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
            font=("Georgia", 19, "bold"),
            fg="#8fe9ff",
            bg="#3b1f52",
        ).pack(pady=(6, 14))

        for line in lines:
            tk.Label(
                body,
                text=line,
                font=("Georgia", 12, "bold"),
                fg="#ffd0d5",
                bg="#3b1f52",
                wraplength=310,
                justify="center",
            ).pack(pady=4)

        tk.Button(
            body,
            text="OK",
            command=top.destroy,
            bg="#ea84ad",
            fg="#223a63",
            activebackground="#f29ac0",
            activeforeground="#223a63",
            relief="flat",
            bd=0,
            font=("Georgia", 12, "bold"),
            width=12,
        ).pack(pady=(20, 0), ipady=6)

    def _exit_page(self):
        self.on_show_home()

    def _draw_fallback(self, W, H):
        self.canvas.create_rectangle(0, 0, W, H, fill="#0d1b2e", outline="")
        self.canvas.create_text(
            W / 2,
            H / 2 - 20,
            text="CART_VIEW_PAGE 2.png not found",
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
    root.title("Calico League Bookings")
    root.geometry(f"{WIN_W}x{WIN_H}")
    root.minsize(MIN_W, MIN_H)
    root.configure(bg="#0b1123")
    screen = LeagueBookingsPage(root)
    screen.canvas.pack(fill="both", expand=True)
    root.mainloop()
