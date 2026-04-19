# =============================================================
#  Calico Games — Customer Landing Page
#  Added: on_show_account (for logout popup)
# =============================================================

from pathlib import Path
import tkinter as tk
from PIL import Image, ImageTk
from utils import ResizableScreen, base_window

HERE       = Path(__file__).resolve().parent
IMAGE_PATH = HERE / "Landing_Page.png"


class CustomerLandingScreen(ResizableScreen):
    DESIGN_W = 1294
    DESIGN_H = 750
    POPUP_OUTER  = '#10203b'; POPUP_HEADER = '#183155'; POPUP_BODY = '#1f3658'
    POPUP_TITLE  = '#f8c059'; POPUP_TEXT   = '#f8c059'
    POPUP_BUTTON = '#c7a458'; POPUP_BUTTON_TEXT = '#17345e'

    def __init__(self, root, on_show_home=None, on_show_checkout=None,
                 on_show_book_table=None, on_show_cart=None,
                 on_show_browse_games=None, on_show_wish=None,
                 on_show_account=None):
        super().__init__(root)
        self.on_show_home         = on_show_home         or (lambda: None)
        self.on_show_checkout     = on_show_checkout     or (lambda: None)
        self.on_show_book_table   = on_show_book_table   or (lambda: None)
        self.on_show_cart         = on_show_cart         or (lambda: None)
        self.on_show_browse_games = on_show_browse_games or (lambda: None)
        self.on_show_wish         = on_show_wish         or (lambda: None)
        self.on_show_account      = on_show_account      or (lambda: self._show_info_popup("Account",""))
        self._photo = None

    def build(self, W, H):
        self.canvas.configure(bg='#0b1123')
        if IMAGE_PATH.exists():
            image = Image.open(IMAGE_PATH).resize((max(1,W),max(1,H)), Image.LANCZOS)
            self._photo = ImageTk.PhotoImage(image)
            self.canvas.create_image(0,0,anchor='nw',image=self._photo)
        else:
            self.canvas.create_rectangle(0,0,W,H,fill='#0b1123',outline='')
        self._bind_regions(W, H)

    def _bind_regions(self, W, H):
        sx = W/self.DESIGN_W; sy = H/self.DESIGN_H
        self._click_region(26,31,254,139,     sx,sy,self.on_show_home)
        self._click_region(279,31,636,139,    sx,sy,self.on_show_browse_games)
        self._click_region(669,31,1005,139,   sx,sy,self.on_show_book_table)
        self._click_region(1046,24,1132,132,  sx,sy,self.on_show_cart)
        self._click_region(1133,24,1214,132,  sx,sy,self.on_show_wish)
        self._click_region(1211,23,1288,137,  sx,sy,self.on_show_account)   # account/logout
        self._click_region(100,343,522,406,   sx,sy,self.on_show_browse_games)
        self._click_region(698,343,1133,407,  sx,sy,self.on_show_book_table)

    def _click_region(self,x1,y1,x2,y2,sx,sy,command):
        hit=self.canvas.create_rectangle(x1*sx,y1*sy,x2*sx,y2*sy,outline='',fill='')
        self.canvas.tag_bind(hit,'<Button-1>',lambda e,cb=command: cb())
        self.canvas.tag_bind(hit,'<Enter>',   lambda e: self.canvas.config(cursor='hand2'))
        self.canvas.tag_bind(hit,'<Leave>',   lambda e: self.canvas.config(cursor=''))

    def _show_info_popup(self, title, message):
        top=tk.Toplevel(self.root); top.withdraw(); top.overrideredirect(True)
        top.configure(bg=self.POPUP_OUTER); top.transient(self.root.winfo_toplevel()); top.grab_set()
        self.root.update_idletasks(); width,height=420,240
        root=self.root.winfo_toplevel()
        x=root.winfo_rootx()+max(0,(root.winfo_width()-width)//2)
        y=root.winfo_rooty()+max(0,(root.winfo_height()-height)//2)
        top.geometry(f'{width}x{height}+{x}+{y}'); top.deiconify()
        box=tk.Frame(top,bg=self.POPUP_OUTER); box.place(relx=0.5,rely=0.5,anchor='center',relwidth=0.94,relheight=0.94)
        header=tk.Frame(box,bg=self.POPUP_HEADER,height=30); header.pack(fill='x',padx=10,pady=(10,6)); header.pack_propagate(False)
        tk.Button(header,text='X',command=top.destroy,bg=self.POPUP_HEADER,fg=self.POPUP_BUTTON,
                  font=('Georgia',12,'bold'),relief='flat',bd=0,
                  activebackground=self.POPUP_HEADER,activeforeground=self.POPUP_BUTTON).pack(side='right',padx=8)
        body=tk.Frame(box,bg=self.POPUP_BODY); body.pack(fill='both',expand=True,padx=12,pady=(0,12))
        tk.Label(body,text=title,bg=self.POPUP_BODY,fg=self.POPUP_TITLE,font=('Georgia',18,'bold')).pack(pady=(20,16))
        if message:
            tk.Label(body,text=message,bg=self.POPUP_BODY,fg=self.POPUP_TEXT,font=('Georgia',12,'bold'),justify='center').pack(pady=(0,16))
        tk.Button(body,text='OK',command=top.destroy,bg=self.POPUP_BUTTON,fg=self.POPUP_BUTTON_TEXT,
                  font=('Georgia',12,'bold'),relief='flat',bd=0,width=12,
                  activebackground=self.POPUP_BUTTON,activeforeground=self.POPUP_BUTTON_TEXT).pack(ipady=6)


if __name__ == '__main__':
    root = base_window('Calico Customer Landing')
    screen = CustomerLandingScreen(root)
    screen.canvas.pack(fill='both', expand=True)
    root.mainloop()