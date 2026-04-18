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
ORDERS_IMAGE = HERE / "ORDERS_PAGE.png"


class OrdersPageScreen(ResizableScreen):
    DESIGN_W = 1294
    DESIGN_H = 750

    def __init__(self, root, on_show_checkout=None):
        super().__init__(root)
        self._screen_photo = None
        self.orders = []
        self.use_reference_data = True
        self.on_show_checkout = on_show_checkout or (lambda: None)

    def set_orders(self, orders):
        self.orders = list(orders or [])
        self.use_reference_data = not bool(self.orders)
        self._redraw(self.canvas.winfo_width(), self.canvas.winfo_height())

    def build(self, W, H):
        self.canvas.configure(bg="#0b1123")
        if ORDERS_IMAGE.exists():
            self._draw_from_reference(W, H)
        else:
            self._draw_fallback(W, H)

    def _draw_from_reference(self, W, H):
        src = Image.open(ORDERS_IMAGE)
        scale = min(W / self.DESIGN_W, H / self.DESIGN_H)
        draw_w = max(1, int(self.DESIGN_W * scale))
        draw_h = max(1, int(self.DESIGN_H * scale))
        offset_x = (W - draw_w) / 2
        offset_y = (H - draw_h) / 2

        resized = src.resize((draw_w, draw_h), Image.LANCZOS)
        self._screen_photo = ImageTk.PhotoImage(resized)
        self.canvas.create_image(offset_x, offset_y, anchor="nw", image=self._screen_photo)

        if not self.use_reference_data:
            self._mask_sample_data(scale, offset_x, offset_y)
            self._draw_order_values(scale, offset_x, offset_y)
        self._bind_header_regions(scale, offset_x, offset_y)
        self._bind_action_regions(scale, offset_x, offset_y)

    def _mask_sample_data(self, scale, offset_x, offset_y):
        panel_fill = "#49b9c7"
        masks = [
            (82, 344, 1206, 436),
            (936, 454, 1206, 504),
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

    def _draw_order_values(self, scale, offset_x, offset_y):
        font = ("Georgia", max(10, int(18 * scale)), "bold")
        color = "#224766"
        line_gap = 58 * scale
        start_y = offset_y + 366 * scale

        items_x = offset_x + 98 * scale
        cust_x = offset_x + 420 * scale
        name_x = offset_x + 606 * scale
        qty_x = offset_x + 826 * scale
        price_x = offset_x + 1086 * scale

        total = 0.0
        for idx, order in enumerate(self.orders[:5], start=1):
            y = start_y + (idx - 1) * line_gap
            item = order.get("item", "")
            cust_id = str(order.get("cust_id", ""))
            name = order.get("name", "")
            quantity = str(order.get("quantity", ""))
            price = order.get("price", "")

            self.canvas.create_text(items_x, y, text=f"{idx}. {item}", fill=color, font=font, anchor="w")
            self.canvas.create_text(cust_x, y, text=cust_id, fill=color, font=font, anchor="center")
            self.canvas.create_text(name_x, y, text=name, fill=color, font=font, anchor="center")
            self.canvas.create_text(qty_x, y, text=quantity, fill=color, font=font, anchor="center")
            self.canvas.create_text(price_x, y, text=str(price), fill=color, font=font, anchor="left")

            try:
                numeric = float(str(price).replace("$", ""))
                total += numeric
            except ValueError:
                pass

        if self.orders:
            total_y = offset_y + 478 * scale
            total_text = f"${total:0.2f}"
            self.canvas.create_text(price_x, total_y, text=total_text, fill=color, font=font, anchor="left")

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
        self._click_region(356, 556, 941, 655, scale, offset_x, offset_y, self._complete_order)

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
        top.configure(bg="#314b17")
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
        top = self._open_popup(title, "420x240")
        container = tk.Frame(top, bg="#314b17")
        container.pack(fill="both", expand=True, padx=16, pady=16)

        header = tk.Frame(container, bg="#355214", height=32)
        header.pack(fill="x", padx=10, pady=(10, 6))
        header.pack_propagate(False)
        tk.Button(
            header,
            text="X",
            command=top.destroy,
            bg="#355214",
            fg="#f2ff4b",
            activebackground="#355214",
            activeforeground="#f2ff4b",
            relief="flat",
            bd=0,
            cursor="hand2",
            font=("Georgia", 12, "bold"),
        ).pack(side="right", padx=8)

        body = tk.Frame(container, bg="#314b17")
        body.pack(fill="both", expand=True, padx=12, pady=(0, 12))

        tk.Label(
            body,
            text=title,
            font=("Georgia", 18, "bold"),
            fg="#67e8ff",
            bg="#314b17",
        ).pack(pady=(4, 12))

        for line in lines:
            tk.Label(
                body,
                text=line,
                font=("Georgia", 11, "bold"),
                fg="#f2ff4b",
                bg="#314b17",
                wraplength=300,
                justify="center",
            ).pack(pady=4)

        tk.Button(
            body,
            text="OK",
            command=top.destroy,
            bg="#f2ff4b",
            fg="#22350f",
            activebackground="#dbe83f",
            activeforeground="#22350f",
            relief="flat",
            bd=0,
            font=("Georgia", 11, "bold"),
            width=12,
        ).pack(pady=(18, 0), ipady=6)

    def _complete_order(self):
        if not self.orders:
            self._show_info_popup("Order Completed", ["No order data yet."])
            return
        items = ", ".join(order.get("item", "") for order in self.orders if order.get("item"))
        customer = self.orders[0].get("name", "Not selected")
        total = 0.0
        for order in self.orders:
            try:
                total += float(str(order.get("price", "")).replace("$", ""))
            except ValueError:
                pass
        self._show_info_popup(
            "Order Completed",
            [
                f"Customer: {customer}",
                f"Items: {items or 'Not selected'}",
                f"Total: ${total:0.2f}",
            ],
        )

    def _draw_fallback(self, W, H):
        self.canvas.create_rectangle(0, 0, W, H, fill="#0d1b2e", outline="")
        self.canvas.create_text(
            W / 2,
            H / 2 - 20,
            text="ORDERS_PAGE.png not found",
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
    root.title("Calico Orders Page")
    root.geometry(f"{WIN_W}x{WIN_H}")
    root.minsize(MIN_W, MIN_H)
    root.configure(bg="#0b1123")
    screen = OrdersPageScreen(root)
    screen.canvas.pack(fill="both", expand=True)
    root.mainloop()
