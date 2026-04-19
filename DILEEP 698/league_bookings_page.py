# =============================================================
#  Calico Games — League Bookings Page
#  Fixed: Approve button for Pending bookings, DB refresh
# =============================================================

from pathlib import Path
import tkinter as tk
from PIL import Image, ImageTk
from utils import ResizableScreen, WIN_W, WIN_H, MIN_W, MIN_H, enable_windows_dpi_awareness
import session

HERE = Path(__file__).resolve().parent
LEAGUE_BOOKINGS_IMAGE = HERE / "CART_VIEW_PAGE 2.png"


class LeagueBookingsPage(ResizableScreen):
    DESIGN_W = 1294
    DESIGN_H = 750

    def __init__(self, root, on_show_checkout=None, on_show_home=None):
        super().__init__(root)
        self._screen_photo = None
        self.bookings = []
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
        src   = Image.open(LEAGUE_BOOKINGS_IMAGE)
        scale = min(W / self.DESIGN_W, H / self.DESIGN_H)
        draw_w = max(1, int(self.DESIGN_W * scale))
        draw_h = max(1, int(self.DESIGN_H * scale))
        offset_x = (W - draw_w) / 2
        offset_y = (H - draw_h) / 2
        resized = src.resize((draw_w, draw_h), Image.LANCZOS)
        self._screen_photo = ImageTk.PhotoImage(resized)
        self.canvas.create_image(offset_x, offset_y, anchor="nw",
                                 image=self._screen_photo)
        self._mask_sample_data(scale, offset_x, offset_y)
        self._draw_booking_values(scale, offset_x, offset_y)
        self._bind_header_regions(scale, offset_x, offset_y)
        self._bind_action_regions(scale, offset_x, offset_y)

    def _mask_sample_data(self, scale, offset_x, offset_y):
        for x1,y1,x2,y2 in [(92,355,1160,463)]:
            self.canvas.create_rectangle(
                offset_x+x1*scale, offset_y+y1*scale,
                offset_x+x2*scale, offset_y+y2*scale,
                fill="#14988a", outline="#14988a")

    def _draw_booking_values(self, scale, offset_x, offset_y):
        row_font    = ("Georgia", max(10, int(18*scale)), "bold")
        status_font = ("Georgia", max(8, int(11*scale)), "bold")
        btn_font    = ("Georgia", max(8, int(10*scale)), "bold")
        color       = "#224766"
        row_gap     = 63 * scale
        start_y     = offset_y + 379 * scale

        name_x      = offset_x + 98  * scale
        part_x      = offset_x + 502 * scale
        type_x      = offset_x + 788 * scale
        status_x1   = offset_x + 960 * scale
        status_x2   = offset_x + 1100 * scale
        status_h    = 36 * scale

        for idx, booking in enumerate(self.bookings[:4], start=1):
            y          = start_y + (idx-1) * row_gap
            team_name  = booking.get("team_name") or ""
            parts      = str(booking.get("participants") or "")
            btype      = booking.get("type") or ""
            status     = (booking.get("status") or "Pending").strip()
            booking_id = booking.get("booking_id")

            self.canvas.create_text(name_x, y,
                text=f"{idx}. {team_name}", fill=color,
                font=row_font, anchor="w")
            self.canvas.create_text(part_x, y,
                text=parts, fill=color, font=row_font, anchor="center")
            self.canvas.create_text(type_x, y,
                text=btype, fill=color, font=row_font, anchor="center")

            y1s = y - status_h/2
            y2s = y + status_h/2

            if status == "Pending" and booking_id:
                # Green Approve button
                self._draw_approve_btn(status_x1, y1s, status_x2, y2s,
                                       booking_id, btn_font)
            else:
                # Coloured status pill
                pill_color = "#55cc55" if status == "Approved" else "#f2ff4b"
                txt_color  = "#0a3a0a"  if status == "Approved" else "#cf2d1d"
                self._draw_pill(status_x1, y1s, status_x2, y2s,
                                pill_color, status, txt_color, status_font)

    def _draw_pill(self, x1,y1,x2,y2, fill, text, txt_color, font):
        r = (y2-y1)/2
        self.canvas.create_oval(x1,y1,x1+2*r,y2, fill=fill, outline="")
        self.canvas.create_rectangle(x1+r,y1,x2-r,y2, fill=fill, outline="")
        self.canvas.create_oval(x2-2*r,y1,x2,y2, fill=fill, outline="")
        self.canvas.create_text((x1+x2)/2,(y1+y2)/2, text=text,
                                fill=txt_color, font=font, anchor="center")

    def _draw_approve_btn(self, x1,y1,x2,y2, booking_id, font):
        """Draw a green Approve button and bind click to approve_booking()."""
        r = (y2-y1)/2
        clr = "#22cc44"
        self.canvas.create_oval(x1,y1,x1+2*r,y2, fill=clr, outline="")
        self.canvas.create_rectangle(x1+r,y1,x2-r,y2, fill=clr, outline="")
        self.canvas.create_oval(x2-2*r,y1,x2,y2, fill=clr, outline="")
        txt = self.canvas.create_text((x1+x2)/2,(y1+y2)/2,
                                      text="✓ Approve",
                                      fill="#ffffff", font=font, anchor="center")
        hit = self.canvas.create_rectangle(x1,y1,x2,y2, fill="", outline="")
        for item in (txt, hit):
            self.canvas.tag_bind(item, "<Button-1>",
                lambda e, bid=booking_id: self._approve(bid))
            self.canvas.tag_bind(item, "<Enter>",
                lambda e: self.canvas.config(cursor="hand2"))
            self.canvas.tag_bind(item, "<Leave>",
                lambda e: self.canvas.config(cursor=""))

    def _approve(self, booking_id):
        staff_id = session.get_staff_id()
        if not staff_id:
            self._show_popup("Not Authorised",
                             ["You must be logged in as Admin to approve bookings."])
            return
        from calico_functions import approve_booking
        ok, msg = approve_booking(booking_id, staff_id)
        if ok:
            self._show_popup("Approved", ["Booking has been approved successfully!"])
            # Refresh bookings from DB
            from calico_functions import get_bookings_for_admin
            raw = get_bookings_for_admin()
            display = [{
                "team_name":  b.get("Team_Name",""),
                "participants": "—",
                "type":       (b.get("Booking_Type") or "").upper(),
                "status":     b.get("Status","Pending"),
                "booking_id": b.get("Booking_ID"),
            } for b in raw[:4]]
            self.set_bookings(display)
        else:
            self._show_popup("Error", [msg])

    def _bind_header_regions(self, scale, offset_x, offset_y):
        for name,(x1,y1,x2,y2),cb in [
            ("home",    (28,34,252,123),  self.on_show_home),
            ("account", (1212,23,1287,126),lambda: self._show_popup("Account",["Account clicked."])),
        ]:
            hit = self.canvas.create_rectangle(
                offset_x+x1*scale, offset_y+y1*scale,
                offset_x+x2*scale, offset_y+y2*scale, outline="", fill="")
            self.canvas.tag_bind(hit,"<Button-1>",lambda e,c=cb: c())
            self.canvas.tag_bind(hit,"<Enter>",   lambda e: self.canvas.config(cursor="hand2"))
            self.canvas.tag_bind(hit,"<Leave>",   lambda e: self.canvas.config(cursor=""))

    def _bind_action_regions(self, scale, offset_x, offset_y):
        hit = self.canvas.create_rectangle(
            offset_x+467*scale, offset_y+548*scale,
            offset_x+824*scale, offset_y+621*scale, outline="", fill="")
        self.canvas.tag_bind(hit,"<Button-1>",lambda e: self.on_show_home())
        self.canvas.tag_bind(hit,"<Enter>",   lambda e: self.canvas.config(cursor="hand2"))
        self.canvas.tag_bind(hit,"<Leave>",   lambda e: self.canvas.config(cursor=""))

    # ── Popup ─────────────────────────────────────────────────
    def _show_popup(self, title, lines):
        top = tk.Toplevel(self.root); top.withdraw()
        top.overrideredirect(True); top.configure(bg="#1d1033")
        top.transient(self.root.winfo_toplevel()); top.grab_set()
        w,h = 420,220
        par = self.root.winfo_toplevel()
        x = par.winfo_rootx()+max(0,(par.winfo_width()-w)//2)
        y = par.winfo_rooty()+max(0,(par.winfo_height()-h)//2)
        top.geometry(f"{w}x{h}+{x}+{y}"); top.deiconify()
        container = tk.Frame(top,bg="#28103f"); container.pack(fill="both",expand=True,padx=16,pady=16)
        hdr=tk.Frame(container,bg="#3b1f52",height=32); hdr.pack(fill="x",padx=10,pady=(10,6)); hdr.pack_propagate(False)
        tk.Label(hdr,text=title,font=("Georgia",12,"bold"),fg="#9be9ff",bg="#3b1f52").pack(side="left",padx=10)
        tk.Button(hdr,text="X",command=top.destroy,bg="#3b1f52",fg="#f08aae",
                  relief="flat",bd=0,cursor="hand2",font=("Georgia",12,"bold"),
                  activebackground="#3b1f52",activeforeground="#f08aae").pack(side="right",padx=8)
        body=tk.Frame(container,bg="#3b1f52"); body.pack(fill="both",expand=True,padx=12,pady=(0,12))
        tk.Label(body,text=title,font=("Georgia",18,"bold"),fg="#8fe9ff",bg="#3b1f52").pack(pady=(6,10))
        for line in lines:
            tk.Label(body,text=line,font=("Georgia",12,"bold"),fg="#ffd0d5",bg="#3b1f52",
                     wraplength=310,justify="center").pack(pady=4)
        tk.Button(body,text="OK",command=top.destroy,bg="#ea84ad",fg="#223a63",
                  relief="flat",bd=0,font=("Georgia",12,"bold"),width=12,
                  activebackground="#f29ac0",activeforeground="#223a63").pack(pady=(16,0),ipady=6)

    def _draw_fallback(self, W, H):
        self.canvas.create_rectangle(0,0,W,H,fill="#0d1b2e",outline="")
        self.canvas.create_text(W/2,H/2,text="CART_VIEW_PAGE 2.png not found",
                                fill="#f8c059",font=("Georgia",24,"bold"))


if __name__ == "__main__":
    enable_windows_dpi_awareness()
    root = tk.Tk(); root.title("Calico League Bookings")
    root.geometry(f"{WIN_W}x{WIN_H}"); root.minsize(MIN_W,MIN_H)
    root.configure(bg="#0b1123")
    screen = LeagueBookingsPage(root)
    screen.canvas.pack(fill="both",expand=True)
    root.mainloop()