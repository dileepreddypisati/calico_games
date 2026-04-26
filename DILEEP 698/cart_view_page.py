# =============================================================
#  Calico Games — Cart View Page
#  Fixed: shows "Your cart is empty" instead of PNG sample games
#  The PNG games area is covered with a dark panel always.
#  Real cart items are drawn on top, or empty message if none.
# =============================================================

import tkinter as tk
from pathlib import Path
from PIL import Image, ImageTk
import session


class CartViewPage:
    def __init__(self, root=None, on_show_home=None, on_show_browse_games=None,
                 on_show_checkout=None, on_show_book_table=None,
                 on_show_cart=None, on_show_account=None, on_show_wish=None,
                 on_remove_item=None):
        self._owns_root = root is None
        self.root = root or tk.Tk()
        if self._owns_root:
            self.root.title("Cart")
            self.root.geometry("1294x750")
            self.root.minsize(980, 620)
            self.root.configure(bg="#0b1021")

        self.on_show_home         = on_show_home         or (lambda: None)
        self.on_show_browse_games = on_show_browse_games or (lambda: None)
        self.on_show_checkout     = on_show_checkout     or (lambda: None)
        self.on_show_book_table   = on_show_book_table   or (lambda: None)
        self.on_show_cart         = on_show_cart         or (lambda: None)
        self.on_show_account      = on_show_account      or (lambda: None)
        self.on_show_wish         = on_show_wish         or (lambda: None)
        self.on_remove_item       = on_remove_item       or (lambda item: None)

        self.image_path        = Path(__file__).with_name("CART_VIEW_PAGE.png")
        self.background_source = None
        self.background_image  = None
        self.current_image     = None
        self.image_width       = 1294
        self.image_height      = 750
        self._load_background()
        self.image_origin = (0, 0)
        self.image_scale  = 1.0

        # Cart data
        self.cart_items = []
        self.cart_total = 0.0

        self.hotspots = {
            "home":        (36,42,245,117),
            "browse_games":(274,37,636,116),
            "book_table":  (683,34,1021,115),
            "cart":        (1049,33,1132,124),
            "wish":        (1136,31,1202,124),
            "account":     (1203,31,1281,124),
            "checkout":    (357,557,938,655),
        }

        self.canvas = tk.Canvas(self.root, bg="#0b1021", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        self.canvas.bind("<Configure>", self._on_resize)
        self.canvas.bind("<Button-1>",  self._handle_click)
        self.canvas.bind("<Motion>",    self._handle_motion)

    # ── Public API ────────────────────────────────────────────

    def set_cart_items(self, items: list):
        self.cart_items = list(items or [])
        self.cart_total = sum(float(i.get("Subtotal",0) or 0) for i in self.cart_items)
        self._redraw()

    def refresh_from_db(self):
        cid = session.get_customer_id()
        if cid:
            from calico_functions import get_cart
            self.set_cart_items(get_cart(cid))

    # ── Drawing ───────────────────────────────────────────────

    def run(self):
        if self._owns_root: self.root.mainloop()

    def _load_background(self):
        try:
            self.background_source = Image.open(self.image_path)
            self.image_width, self.image_height = self.background_source.size
        except Exception:
            self.background_source = None

    def _on_resize(self, event):
        self._redraw(event.width, event.height)

    def _redraw(self, width=None, height=None):
        width  = width  or self.canvas.winfo_width()
        height = height or self.canvas.winfo_height()
        if width < 10 or height < 10: return
        self.canvas.delete("all")
        self._draw_background(width, height)
        self._draw_cart_content(width, height)

    def _draw_background(self, W, H):
        self.canvas.create_rectangle(0,0,W,H,fill="#0b1021",outline="")
        if self.background_source is None:
            self.image_origin = (0,0); self.image_scale = 1.0
            self.canvas.create_text(W//2,H//2,
                text="CART_VIEW_PAGE.png not found",
                fill="#eff94a",font=("Georgia",24,"bold"))
            return
        scale    = min(W/self.image_width, H/self.image_height)
        display_w = max(1,int(self.image_width*scale))
        display_h = max(1,int(self.image_height*scale))
        resized   = self.background_source.resize((display_w,display_h),Image.LANCZOS)
        self.current_image = ImageTk.PhotoImage(resized)
        draw_x = (W - self.current_image.width())  // 2
        draw_y = (H - self.current_image.height()) // 2
        self.image_origin = (draw_x, draw_y)
        self.image_scale  = self.current_image.width() / self.image_width
        self.canvas.create_image(draw_x, draw_y, image=self.current_image, anchor="nw")

    def _draw_cart_content(self, W, H):
        """
        Always cover the PNG's sample-game area with a dark panel,
        then either draw real items or an "empty cart" message.
        """
        sc = self.image_scale
        ox, oy = self.image_origin

        # ── Cover the PNG sample items area completely ─────────
        # The PNG's item list sits roughly between y=155 and y=530 in design coords
        panel_x1 = ox + 60  * sc
        panel_y1 = oy + 150 * sc
        panel_x2 = ox + 1235 * sc
        panel_y2 = oy + 545 * sc
        self.canvas.create_rectangle(panel_x1, panel_y1, panel_x2, panel_y2,
                                     fill="#0d1f3a", outline="#2a4070", width=1)

        if not self.cart_items:
            # ── Empty cart message ─────────────────────────────
            cx = (panel_x1 + panel_x2) / 2
            cy = (panel_y1 + panel_y2) / 2
            icon_size = max(36, int(48 * sc))
            self.canvas.create_text(cx, cy - 40*sc,
                text="🛒",
                font=("Georgia", icon_size),
                fill="#2a4070")
            self.canvas.create_text(cx, cy + 14*sc,
                text="Your cart is empty",
                font=("Georgia", max(18, int(24*sc)), "bold"),
                fill="#9be9ff")
            self.canvas.create_text(cx, cy + 46*sc,
                text="Browse games and add something you love!",
                font=("Georgia", max(11, int(14*sc))),
                fill="#7799bb")

            # "Browse Games" shortcut button
            bw = max(220, int(220*sc)); bh = max(34, int(38*sc))
            bx1 = cx - bw/2
            by1 = min(cy + max(55, int(72*sc)), panel_y2 - bh - 10)
            bx2 = cx + bw/2; by2 = by1 + bh
            self.canvas.create_rectangle(bx1,by1,bx2,by2,
                                         fill="#f8c059",outline="")
            txt = self.canvas.create_text((bx1+bx2)/2,(by1+by2)/2,
                text="Browse Games →",
                font=("Georgia",max(10,int(13*sc)),"bold"),
                fill="#224766")
            hit = self.canvas.create_rectangle(bx1,by1,bx2,by2,
                                               fill="",outline="")
            for item in (txt, hit):
                self.canvas.tag_bind(item,"<Button-1>",
                    lambda e: self.on_show_browse_games())
                self.canvas.tag_bind(item,"<Enter>",
                    lambda e: self.canvas.config(cursor="hand2"))
                self.canvas.tag_bind(item,"<Leave>",
                    lambda e: self.canvas.config(cursor=""))
            return

        # ── Draw real cart items ───────────────────────────────
        font_hdr = ("Georgia", max(9, int(11*sc)), "bold")
        font_row = ("Georgia", max(9, int(11*sc)), "bold")
        font_tot = ("Georgia", max(11, int(14*sc)), "bold")
        hdr_clr  = "#9be9ff"
        row_clr  = "#f2ff4b"
        div_clr  = "#1a3a6a"

        header_y = panel_y1 + 18*sc
        cols = {
            "#":        ox + 80*sc,
            "Game":     ox + 120*sc,
            "Qty":      ox + 680*sc,
            "Price":    ox + 820*sc,
            "Subtotal": ox + 1000*sc,
        }
        del_x = ox + 1180*sc  # column for the × delete button
        for label, x in cols.items():
            self.canvas.create_text(x, header_y, text=label,
                                    fill=hdr_clr, font=font_hdr, anchor="w")

        # Divider
        div_y = header_y + 18*sc
        self.canvas.create_line(panel_x1+10, div_y, panel_x2-10, div_y,
                                fill=div_clr, width=1)

        row_h   = max(32, int(38*sc))
        start_y = div_y + 18*sc
        max_rows = max(1, int((panel_y2 - start_y - 40*sc) / row_h))

        for idx, item in enumerate(self.cart_items[:max_rows]):
            y     = start_y + idx * row_h
            title = (item.get("Title","") or "")[:32]
            qty   = str(item.get("Quantity",1))
            price = f'${float(item.get("Price",0) or 0):.2f}'
            sub   = f'${float(item.get("Subtotal",0) or 0):.2f}'

            num_clr = "#7799bb"
            self.canvas.create_text(cols["#"],        y, text=f"{idx+1}.", fill=num_clr, font=font_row, anchor="w")
            self.canvas.create_text(cols["Game"],     y, text=title,  fill=row_clr, font=font_row, anchor="w")
            self.canvas.create_text(cols["Qty"],      y, text=qty,    fill=row_clr, font=font_row, anchor="w")
            self.canvas.create_text(cols["Price"],    y, text=price,  fill=row_clr, font=font_row, anchor="w")
            self.canvas.create_text(cols["Subtotal"], y, text=sub,    fill=row_clr, font=font_row, anchor="w")

            # ── × delete button ───────────────────────────────
            btn_r = max(10, int(12*sc))
            bx, by = del_x, y
            circle = self.canvas.create_oval(
                bx - btn_r, by - btn_r, bx + btn_r, by + btn_r,
                fill="#8b1a1a", outline="#ff6b6b", width=1)
            cross = self.canvas.create_text(
                bx, by, text="✕",
                fill="#ff9999", font=("Georgia", max(8, int(10*sc)), "bold"))
            for widget in (circle, cross):
                self.canvas.tag_bind(widget, "<Button-1>",
                    lambda e, it=item: self._remove_item(it))
                self.canvas.tag_bind(widget, "<Enter>",
                    lambda e, c=circle: (
                        self.canvas.itemconfig(c, fill="#c0392b"),
                        self.canvas.config(cursor="hand2")))
                self.canvas.tag_bind(widget, "<Leave>",
                    lambda e, c=circle: (
                        self.canvas.itemconfig(c, fill="#8b1a1a"),
                        self.canvas.config(cursor="")))

            # Row divider
            if idx < len(self.cart_items)-1:
                row_div_y = y + row_h//2 + 4
                self.canvas.create_line(panel_x1+20, row_div_y,
                                        panel_x2-20, row_div_y,
                                        fill=div_clr, width=1)

        if len(self.cart_items) > max_rows:
            more = len(self.cart_items) - max_rows
            self.canvas.create_text(
                (panel_x1+panel_x2)/2, start_y + max_rows*row_h + 8,
                text=f"… and {more} more item(s). Scroll or check out to see all.",
                fill="#7799bb", font=("Georgia",max(9,int(10*sc))),
                anchor="center")

        # Total
        total_y = panel_y2 - 22*sc
        self.canvas.create_line(panel_x1+10, total_y-12*sc,
                                panel_x2-10, total_y-12*sc,
                                fill="#2a4070", width=1)
        self.canvas.create_text(cols["Game"], total_y,
            text="TOTAL", fill="#9be9ff", font=font_tot, anchor="w")
        self.canvas.create_text(cols["Subtotal"], total_y,
            text=f"${self.cart_total:.2f}", fill="#f8c059",
            font=font_tot, anchor="w")

    # ── Clicks ────────────────────────────────────────────────

    def _handle_click(self, event):
        hs = self._find_hotspot(event.x, event.y)
        if not hs: return
        actions = {
            "checkout":     self._do_checkout,
            "home":         self.on_show_home,
            "browse_games": self.on_show_browse_games,
            "book_table":   self.on_show_book_table,
            "cart":         self.on_show_cart,
            "account":      self.on_show_account,
            "wish":         self.on_show_wish,
        }
        fn = actions.get(hs)
        if fn: fn()

    def _remove_item(self, item):
        self.on_remove_item(item)
        self.refresh_from_db()

    def _do_checkout(self):
        if not self.cart_items:
            self._popup("Cart Empty","Add games to your cart before checking out.")
            return
        self.on_show_checkout()

    def _handle_motion(self, event):
        self.canvas.configure(
            cursor="hand2" if self._find_hotspot(event.x,event.y) else "")

    def _find_hotspot(self, x, y):
        ox, oy = self.image_origin
        for name, bounds in self.hotspots.items():
            x1,y1,x2,y2 = self._scaled(bounds, ox, oy)
            if x1<=x<=x2 and y1<=y<=y2: return name
        return None

    def _scaled(self, bounds, ox, oy):
        x1,y1,x2,y2 = bounds
        sc = self.image_scale
        return (ox+x1*sc, oy+y1*sc, ox+x2*sc, oy+y2*sc)

    def _popup(self, title, message):
        popup = tk.Toplevel(self.root); popup.withdraw()
        popup.transient(self.root); popup.resizable(False,False)
        popup.configure(bg="#243611")
        pw,ph = 400,180
        self.root.update_idletasks()
        x = self.root.winfo_rootx()+max(0,(self.root.winfo_width()-pw)//2)
        y = self.root.winfo_rooty()+max(0,(self.root.winfo_height()-ph)//2)
        popup.geometry(f"{pw}x{ph}+{x}+{y}")
        popup.overrideredirect(True); popup.deiconify()
        outer = tk.Frame(popup,bg="#243611",
                         highlightbackground="#d8f05b",highlightthickness=2)
        outer.pack(fill="both",expand=True,padx=6,pady=6)
        hdr=tk.Frame(outer,bg="#3d5d16",height=30)
        hdr.pack(fill="x",padx=8,pady=(8,4)); hdr.pack_propagate(False)
        tk.Label(hdr,text=title,bg="#3d5d16",fg="#72e8ff",
                 font=("Georgia",11,"bold")).pack(side="left",padx=10)
        tk.Button(hdr,text="X",command=popup.destroy,bg="#3d5d16",fg="#f2ff4b",
                  relief="flat",bd=0,cursor="hand2",font=("Georgia",11,"bold"),
                  activebackground="#3d5d16",activeforeground="#f2ff4b").pack(side="right",padx=6)
        body=tk.Frame(outer,bg="#345713"); body.pack(fill="both",expand=True,padx=8,pady=(0,8))
        tk.Label(body,text=message,bg="#345713",fg="#72e8ff",
                 font=("Georgia",13,"bold"),wraplength=340,
                 justify="center").pack(expand=True,padx=16,pady=(16,8))
        tk.Button(body,text="OK",command=popup.destroy,bg="#f2ff4b",fg="#203000",
                  relief="flat",bd=0,cursor="hand2",font=("Georgia",11,"bold"),width=10,
                  activebackground="#f2ff4b",activeforeground="#203000").pack(pady=(0,10),ipady=5)
        popup.grab_set(); popup.focus_set()
        popup.bind("<Return>", lambda _: popup.destroy())
        popup.bind("<Escape>", lambda _: popup.destroy())


if __name__ == "__main__":
    CartViewPage().run()