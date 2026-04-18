from pathlib import Path
import tkinter as tk
from PIL import Image, ImageTk

from utils import ResizableScreen, WIN_W, WIN_H, MIN_W, MIN_H

HERE = Path(__file__).resolve().parent
REPORT_IMAGE = HERE / "SALES_REPORT_PAGE 2.png"

class WeeklySalesReportPage(ResizableScreen):
    DESIGN_W = 1294
    DESIGN_H = 750

    def __init__(self, root, on_show_home=None, on_show_orders=None):
        super().__init__(root)
        self.on_show_home = on_show_home or (lambda: None)
        self.on_show_orders = on_show_orders or (lambda: None)
        self.report_type = 'weekly'
        self.from_date = ''
        self.to_date = ''
        self._photo = None

    def set_report_type(self, report_type):
        self.report_type = report_type or 'weekly'
        self._redraw(self.canvas.winfo_width(), self.canvas.winfo_height())

    def set_date_range(self, from_date, to_date):
        self.from_date = from_date or ''
        self.to_date = to_date or ''
        self._redraw(self.canvas.winfo_width(), self.canvas.winfo_height())

    def build(self, W, H):
        self.canvas.configure(bg='#0b1123')
        if REPORT_IMAGE.exists():
            image = Image.open(REPORT_IMAGE).resize((max(1, W), max(1, H)), Image.LANCZOS)
            self._photo = ImageTk.PhotoImage(image)
            self.canvas.create_image(0, 0, anchor='nw', image=self._photo)
        else:
            self.canvas.create_rectangle(0, 0, W, H, fill='#0b1123', outline='')
        if self.report_type == 'monthly':
            self._draw_monthly_title(W, H)
        self._bind_regions(W, H)

    def _draw_monthly_title(self, W, H):
        sx = W / self.DESIGN_W
        sy = H / self.DESIGN_H
        self.canvas.create_rectangle(296 * sx, 198 * sy, 995 * sx, 248 * sy, fill='white', outline='white')
        self.canvas.create_text(646 * sx, 223 * sy, text='Monthly Revenue Sales Report', fill='#6f6f6f', font=('Arial', max(10, int(20 * sx)), 'bold'))

    def _bind_regions(self, W, H):
        sx = W / self.DESIGN_W
        sy = H / self.DESIGN_H
        self._click_region(33, 40, 253, 140, sx, sy, self.on_show_home)
        self._click_region(1210, 43, 1280, 142, sx, sy, lambda: self._show_info_popup('Account', 'Account page can be connected next.'))
        self._click_region(355, 557, 940, 657, sx, sy, self._download_report)

    def _click_region(self, x1, y1, x2, y2, sx, sy, command):
        hit = self.canvas.create_rectangle(x1 * sx, y1 * sy, x2 * sx, y2 * sy, outline='', fill='')
        self.canvas.tag_bind(hit, '<Button-1>', lambda e, cb=command: cb())
        self.canvas.tag_bind(hit, '<Enter>', lambda e: self.canvas.config(cursor='hand2'))
        self.canvas.tag_bind(hit, '<Leave>', lambda e: self.canvas.config(cursor=''))

    def _download_report(self):
        if not self.from_date or not self.to_date:
            self._show_info_popup('Download Report', 'Date range not available.')
            return
        self._show_info_popup('Download Report', f'Download successful.\nFROM: {self.from_date}\nTO: {self.to_date}')

    def _show_info_popup(self, title, message):
        popup = self._open_popup('420x250')
        container = tk.Frame(popup, bg='#274610', highlightthickness=0)
        container.place(relx=0.5, rely=0.5, anchor='center', relwidth=0.94, relheight=0.94)
        self._popup_header(container, close_command=popup.destroy)
        body = tk.Frame(container, bg='#345713')
        body.pack(fill='both', expand=True, padx=12, pady=(8, 12))
        tk.Label(body, text=title, bg='#345713', fg='#72e8ff', font=('Georgia', 18, 'bold')).pack(pady=(18, 18))
        tk.Label(body, text=message, bg='#345713', fg='#f2ff4b', font=('Georgia', 12, 'bold'), justify='center').pack(pady=(0, 18))
        button_wrap = tk.Frame(body, bg='#345713')
        button_wrap.pack(pady=(0, 16))
        tk.Button(button_wrap, text='OK', command=popup.destroy, bg='#f2ff4b', fg='#203000', font=('Georgia', 12, 'bold'), relief='flat', bd=0, width=12, activebackground='#f2ff4b', activeforeground='#203000').pack(ipady=6)

    def _open_popup(self, geometry):
        top = tk.Toplevel(self.root)
        top.withdraw()
        top.overrideredirect(True)
        top.configure(bg='#274610')
        top.transient(self.root.winfo_toplevel())
        top.grab_set()
        self.root.update_idletasks()
        width, height = [int(v) for v in geometry.split('x')]
        root = self.root.winfo_toplevel()
        x = root.winfo_rootx() + max(0, (root.winfo_width() - width) // 2)
        y = root.winfo_rooty() + max(0, (root.winfo_height() - height) // 2)
        x = max(0, min(x, root.winfo_screenwidth() - width))
        y = max(0, min(y, root.winfo_screenheight() - height))
        top.geometry(f'{width}x{height}+{x}+{y}')
        top.deiconify()
        return top

    def _popup_header(self, parent, close_command=None):
        header = tk.Frame(parent, bg='#355214', height=32)
        header.pack(fill='x', padx=10, pady=(10, 6))
        header.pack_propagate(False)
        tk.Button(header, text='X', command=close_command, bg='#355214', fg='#f2ff4b', font=('Georgia', 12, 'bold'), relief='flat', bd=0, activebackground='#355214', activeforeground='#f2ff4b', cursor='hand2').pack(side='right', padx=8)
        return header

if __name__ == '__main__':
    root = tk.Tk()
    root.title('Calico Weekly Report')
    root.geometry(f'{WIN_W}x{WIN_H}')
    root.minsize(MIN_W, MIN_H)
    screen = WeeklySalesReportPage(root)
    screen.canvas.pack(fill='both', expand=True)
    root.mainloop()
