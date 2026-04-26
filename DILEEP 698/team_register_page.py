# =============================================================
#  Calico Games — Team Register Page
#  File: team_register_page.py
#  Changes: _confirm_spot calls DB book_table() to save booking
# =============================================================

from pathlib import Path
import tkinter as tk
import tkinter.font as tkfont
from PIL import Image, ImageTk
from utils import ResizableScreen, WIN_W, WIN_H, MIN_W, MIN_H, enable_windows_dpi_awareness
import session

HERE            = Path(__file__).resolve().parent
TEAM_PAGE_IMAGE = HERE / "Book_Table_Page team.png"


class TeamRegisterScreen(ResizableScreen):
    DESIGN_W = 1294
    DESIGN_H = 750

    def __init__(self, root, on_show_checkout=None, on_show_browse_games=None,
                 on_show_book_table=None, on_show_team=None, on_show_cart=None,
                 on_show_account=None, on_show_wish=None):
        super().__init__(root)
        self.team_name          = ""
        self.member_count       = ""
        self.additional_queries = ""
        self.booking_date       = ""
        self.booking_time       = ""
        self.active_field       = None
        self._screen_photo      = None

        # booking_type_id: 1 = Card Games, 2 = Esports
        # This is set by the BookTableScreen before navigating here
        self.booking_type_id    = 1

        self.on_show_checkout     = on_show_checkout     or (lambda: None)
        self.on_show_browse_games = on_show_browse_games or (lambda: None)
        self.on_show_book_table   = on_show_book_table   or (lambda: None)
        self.on_show_team         = on_show_team         or (lambda: None)
        self.on_show_cart         = on_show_cart         or (lambda: None)
        self.on_show_account      = on_show_account      or (lambda: None)
        self.on_show_wish         = on_show_wish         or (lambda: None)

        self.canvas.bind("<Key>", self._handle_keypress)
        self.root.winfo_toplevel().bind_all("<Key>", self._handle_keypress, add="+")

    def build(self, W, H):
        self.canvas.configure(bg="#0b1123")
        if TEAM_PAGE_IMAGE.exists():
            self._draw_from_reference(W, H)
        else:
            self._draw_fallback(W, H)

    def _draw_from_reference(self, W, H):
        src     = Image.open(TEAM_PAGE_IMAGE)
        scale   = min(W/self.DESIGN_W, H/self.DESIGN_H)
        draw_w  = max(1, int(self.DESIGN_W * scale))
        draw_h  = max(1, int(self.DESIGN_H * scale))
        offset_x = (W - draw_w) / 2
        offset_y = (H - draw_h) / 2
        resized  = src.resize((draw_w, draw_h), Image.LANCZOS)
        self._screen_photo = ImageTk.PhotoImage(resized)
        self.canvas.create_image(offset_x, offset_y, anchor="nw", image=self._screen_photo)
        self._bind_header_regions(scale, offset_x, offset_y)
        self._draw_inline_values(scale, offset_x, offset_y)
        self._bind_form_regions(scale, offset_x, offset_y)

    def _bind_header_regions(self, scale, offset_x, offset_y):
        regions = {
            "home":    (28,34,252,123),  "browse": (278,32,637,123),
            "book":    (669,29,1004,121),"cart":   (1043,24,1131,126),
            "wish":    (1134,23,1212,126),"account":(1212,23,1287,126),
        }
        callbacks = {
            "home": self.on_show_checkout, "browse": self.on_show_browse_games,
            "book": self.on_show_book_table,"cart":  self.on_show_cart,
            "wish": self.on_show_wish,     "account":self.on_show_account,
        }
        for name,(x1,y1,x2,y2) in regions.items():
            hit=self.canvas.create_rectangle(offset_x+x1*scale,offset_y+y1*scale,
                                             offset_x+x2*scale,offset_y+y2*scale,outline="",fill="")
            cb=callbacks[name]
            self.canvas.tag_bind(hit,"<Button-1>",lambda e,cb=cb: cb())
            self.canvas.tag_bind(hit,"<Enter>",   lambda e: self.canvas.config(cursor="hand2"))
            self.canvas.tag_bind(hit,"<Leave>",   lambda e: self.canvas.config(cursor=""))

    def _bind_form_regions(self, scale, offset_x, offset_y):
        self._click_region(469,329,724,376,scale,offset_x,offset_y,lambda: self._activate_field("team_name"))
        self._click_region(469,387,724,434,scale,offset_x,offset_y,lambda: self._activate_field("member_count"))
        self._click_region(469,446,724,493,scale,offset_x,offset_y,lambda: self._activate_field("additional_queries"))
        self._click_region(406,534,847,582,scale,offset_x,offset_y,self._confirm_spot)

    def _click_region(self, x1,y1,x2,y2,scale,offset_x,offset_y,command):
        hit=self.canvas.create_rectangle(offset_x+x1*scale,offset_y+y1*scale,
                                         offset_x+x2*scale,offset_y+y2*scale,outline="",fill="")
        self.canvas.tag_bind(hit,"<Button-1>",lambda e,cb=command: cb())
        self.canvas.tag_bind(hit,"<Enter>",   lambda e: self.canvas.config(cursor="hand2"))
        self.canvas.tag_bind(hit,"<Leave>",   lambda e: self.canvas.config(cursor=""))

    def _draw_inline_values(self, scale, offset_x, offset_y):
        fields=[
            ("team_name",         (469,329,724,376), {"max_length":18,"font_scale":15,"allowed_chars":None}),
            ("member_count",      (469,387,724,434), {"max_length":2,"font_scale":15,"allowed_chars":"0123456789"}),
            ("additional_queries",(469,446,724,493), {"max_length":22,"font_scale":13,"allowed_chars":None}),
        ]
        for key,(x1,y1,x2,y2),spec in fields:
            value=getattr(self,key)
            x=offset_x+(x1+16)*scale
            y=offset_y+((y1+y2)/2-2)*scale
            fsz=max(10,int(spec["font_scale"]*scale))
            text_font=("Georgia",fsz,"bold")
            font_obj=tkfont.Font(self.root,font=text_font)
            max_x=offset_x+(x2-14)*scale
            display=self._fit_text_to_width(value,font_obj,max_x-x)
            self.canvas.create_text(x,y,text=display,fill="#4f2b60",font=text_font,anchor="w")
            if key==self.active_field:
                cx=min(x+font_obj.measure(display)+3*scale,max_x)
                h=max(7*scale,((y2-y1)*scale)/4)
                self.canvas.create_line(cx,y-h,cx,y+h,fill="#4f2b60",width=max(1,int(2*scale)))

    def _activate_field(self, key):
        self.active_field=key
        self.canvas.focus_set()
        self._redraw(self.canvas.winfo_width(),self.canvas.winfo_height())

    def _handle_keypress(self, event):
        if self.active_field not in {"team_name","member_count","additional_queries"}:
            return
        value=getattr(self,self.active_field)
        specs={"team_name":{"max_length":18,"allowed_chars":None},
               "member_count":{"max_length":2,"allowed_chars":"0123456789"},
               "additional_queries":{"max_length":22,"allowed_chars":None}}
        spec=specs[self.active_field]
        if event.keysym=="BackSpace":
            setattr(self,self.active_field,value[:-1])
        elif event.keysym=="space":
            if spec["allowed_chars"] is not None and " " not in spec["allowed_chars"]: return "break"
            if len(value)>=spec["max_length"]: return "break"
            setattr(self,self.active_field,value+" ")
        elif event.keysym in {"Return","Escape"}:
            if event.keysym=="Escape": self.active_field=None
            self._redraw(self.canvas.winfo_width(),self.canvas.winfo_height()); return
        elif len(event.char)==1 and event.char.isprintable():
            if spec["allowed_chars"] is not None and event.char not in spec["allowed_chars"]: return "break"
            if len(value)>=spec["max_length"]: return "break"
            setattr(self,self.active_field,value+event.char)
        else: return
        self._redraw(self.canvas.winfo_width(),self.canvas.winfo_height())
        return "break"

    def _fit_text_to_width(self, text, font_obj, max_width):
        if not text or max_width<=0: return ""
        fitted=text
        while fitted and font_obj.measure(fitted)>max_width: fitted=fitted[1:]
        return fitted

    # ──────────────────────────────────────────────────────────
    #  CONFIRM SPOT — wired to DB
    # ──────────────────────────────────────────────────────────

    def _confirm_spot(self):
        self.active_field = None

        if not self.team_name:
            self._show_info_popup("Missing Info", ["Please enter a team name."])
            return
        if not self.member_count or not self.member_count.isdigit():
            self._show_info_popup("Missing Info", ["Please enter a valid number of members."])
            return

        customer_id = session.get_customer_id()

        if not customer_id:
            self._show_info_popup("Not Logged In", ["Please log in as a customer to book a table."])
            return

        # Use today's date as booking date if not set via book table screen
        from datetime import date
        booking_date = self.booking_date or date.today().isoformat()

        from calico_functions import book_table, get_booking_types
        # Determine fee based on booking type (fetch from DB)
        booking_types = get_booking_types()
        fee = 25.00  # default
        booking_type_id = self.booking_type_id
        for bt in booking_types:
            if bt.get("Booking_Type_ID") == booking_type_id:
                break

        ok, msg = book_table(
            customer_id=customer_id,
            team_name=self.team_name,
            booking_date=booking_date,
            booking_type_id=booking_type_id,
            fee=fee,
        )

        if ok:
            confirmed_team = self.team_name
            confirmed_members = self.member_count
            self.team_name = ""
            self.member_count = ""
            self.additional_queries = ""
            self._show_info_popup(
                "Team Registered",
                [
                    f"Team: {confirmed_team}",
                    f"Members: {confirmed_members}",
                    msg,
                ],
                on_ok=self.on_show_checkout,
            )
        else:
            self._show_info_popup("Booking Failed", [msg])

    # ── Popup helpers ─────────────────────────────────────────

    def _show_info_popup(self, title, lines, on_ok=None):
        h = 260 + max(0, len(lines) - 1) * 42
        top = self._open_popup(title, f"480x{h}")
        container = tk.Frame(top, bg="#241235")
        container.pack(fill="both", expand=True, padx=16, pady=12)

        header = tk.Frame(container, bg="#3b1f52", height=32)
        header.pack(fill="x", padx=10, pady=(8, 6))
        header.pack_propagate(False)

        def _close_popup():
            top.destroy()
            self.canvas.focus_set()

        tk.Button(header, text="X", command=_close_popup, bg="#3b1f52", fg="#f08aae",
                  relief="flat", bd=0, cursor="hand2", font=("Georgia", 12, "bold"),
                  activebackground="#3b1f52", activeforeground="#f08aae").pack(side="right", padx=8)

        body = tk.Frame(container, bg="#3b1f52")
        body.pack(fill="both", expand=True, padx=12, pady=(0, 10))

        tk.Label(body, text=title, font=("Georgia", 18, "bold"),
                 fg="#9be9ff", bg="#3b1f52").pack(pady=(10, 10))

        for line in lines:
            tk.Label(body, text=line, font=("Georgia", 13, "bold"),
                     fg="#f6b6cc", bg="#3b1f52",
                     wraplength=420, justify="center").pack(pady=3)

        def _ok():
            top.destroy()
            self.canvas.focus_set()
            if on_ok:
                self.root.after(10, on_ok)

        tk.Button(body, text="OK", bg="#f08aae", fg="#2f2955",
                  font=("Georgia", 11, "bold"), width=12, cursor="hand2",
                  relief="flat", bd=0, command=_ok,
                  activebackground="#f08aae",
                  activeforeground="#2f2955").pack(pady=(14, 10), ipady=6)

    def _open_popup(self, title, size):
        w,h=[int(p) for p in size.split("x")]
        top=tk.Toplevel(self.root); top.withdraw(); top.resizable(False,False)
        top.configure(bg="#241235"); top.transient(self.root.winfo_toplevel())
        top.update_idletasks(); parent=self.root.winfo_toplevel(); parent.update_idletasks()
        px=parent.winfo_rootx(); py=parent.winfo_rooty()
        pw=parent.winfo_width(); ph=parent.winfo_height()
        sw=parent.winfo_screenwidth(); sh=parent.winfo_screenheight()
        x=px+max(0,(pw-w)//2); y=py+max(0,(ph-h)//2)
        x=max(0,min(x,sw-w)); y=max(0,min(y,sh-h-40))
        top.geometry(f"{w}x{h}+{x}+{y}"); top.overrideredirect(True)
        top.deiconify(); top.lift(); top.focus_force(); top.grab_set()
        return top

    def _draw_fallback(self, W, H):
        self.canvas.create_rectangle(0,0,W,H,fill="#0d1b2e",outline="")
        self.canvas.create_text(W/2,H/2-20,text="Book_Table_Page team.png not found",
                                fill="#f8c059",font=("Georgia",24,"bold"))


if __name__ == "__main__":
    enable_windows_dpi_awareness()
    root = tk.Tk(); root.title("Calico Register Team")
    root.geometry(f"{WIN_W}x{WIN_H}"); root.minsize(MIN_W,MIN_H)
    screen = TeamRegisterScreen(root); screen.canvas.pack(fill="both",expand=True)
    root.mainloop()