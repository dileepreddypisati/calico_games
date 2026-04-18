from pathlib import Path
import calendar
import tkinter as tk
from datetime import datetime

from PIL import Image, ImageTk

from utils import ResizableScreen, WIN_W, WIN_H, MIN_W, MIN_H

HERE = Path(__file__).resolve().parent
SALES_IMAGE = HERE / "SALES_REPORT_PAGE.png"

class SalesReportPage(ResizableScreen):
    DESIGN_W = 1294
    DESIGN_H = 750

    def __init__(self, root, on_show_checkout=None, on_show_weekly_report=None):
        super().__init__(root)
        self.on_show_checkout = on_show_checkout or (lambda: None)
        self.on_show_weekly_report = on_show_weekly_report or (lambda report_type='weekly': None)
        self.from_date = ''
        self.to_date = ''
        self.report_type = 'weekly'
        self._photo = None

    def build(self, W, H):
        self.canvas.configure(bg='#0b1123')
        if SALES_IMAGE.exists():
            image = Image.open(SALES_IMAGE).resize((max(1, W), max(1, H)), Image.LANCZOS)
            self._photo = ImageTk.PhotoImage(image)
            self.canvas.create_image(0, 0, anchor='nw', image=self._photo)
        else:
            self.canvas.create_rectangle(0, 0, W, H, fill='#0b1123', outline='')

        self._draw_date_values(W, H)
        self._draw_report_type_buttons(W, H)
        self._bind_regions(W, H)

    def _bind_regions(self, W, H):
        sx = W / self.DESIGN_W
        sy = H / self.DESIGN_H
        self._click_region(34, 42, 255, 138, sx, sy, self.on_show_checkout)
        self._click_region(1210, 43, 1280, 142, sx, sy, lambda: self._show_info_popup('Account', 'Account page can be connected next.'))
        self._click_region(510, 272, 775, 315, sx, sy, lambda: self._pick_date('from'))
        self._click_region(510, 329, 775, 372, sx, sy, lambda: self._pick_date('to'))
        self._click_region(575, 428, 771, 483, sx, sy, lambda: self._set_report_type('weekly'))
        self._click_region(791, 428, 987, 483, sx, sy, lambda: self._set_report_type('monthly'))
        self._click_region(476, 590, 1240, 689, sx, sy, self._generate_report)

    def _click_region(self, x1, y1, x2, y2, sx, sy, command):
        hit = self.canvas.create_rectangle(x1 * sx, y1 * sy, x2 * sx, y2 * sy, outline='', fill='')
        self.canvas.tag_bind(hit, '<Button-1>', lambda e, cb=command: cb())
        self.canvas.tag_bind(hit, '<Enter>', lambda e: self.canvas.config(cursor='hand2'))
        self.canvas.tag_bind(hit, '<Leave>', lambda e: self.canvas.config(cursor=''))

    def _draw_date_values(self, W, H):
        sx = W / self.DESIGN_W
        sy = H / self.DESIGN_H
        for value, y in ((self.from_date, 292), (self.to_date, 349)):
            if value:
                self.canvas.create_text(575 * sx, (y - 4) * sy, text=value, fill='#203000', font=('Georgia', max(10, int(18 * sx)), 'bold'), anchor='w')

    def _draw_report_type_buttons(self, W, H):
        sx = W / self.DESIGN_W
        sy = H / self.DESIGN_H
        defs = [('weekly', 575, 'Weekly'), ('monthly', 791, 'Monthly')]
        for key, x, label in defs:
            selected = self.report_type == key
            fill = '#f2ff4b' if selected else '#9ca95d'
            txt = '#203c78'
            x1 = x * sx
            y1 = 428 * sy
            x2 = (x + 196) * sx
            y2 = 483 * sy
            r = (y2 - y1) / 2
            self.canvas.create_oval(x1, y1, x1 + 2 * r, y2, fill=fill, outline='')
            self.canvas.create_oval(x2 - 2 * r, y1, x2, y2, fill=fill, outline='')
            self.canvas.create_rectangle(x1 + r, y1, x2 - r, y2, fill=fill, outline='')
            self.canvas.create_text((x1 + x2) / 2, (y1 + y2) / 2, text=label, fill=txt, font=('Georgia', max(10, int(18 * sx)), 'bold'))

    def _set_report_type(self, report_type):
        self.report_type = report_type
        self._redraw(self.canvas.winfo_width(), self.canvas.winfo_height())

    def _generate_report(self):
        if not self.from_date or not self.to_date:
            self._show_info_popup('Sales Report', 'Please select both FROM and TO dates.')
            return
        self.on_show_weekly_report(self.report_type)

    def _pick_date(self, field_name):
        popup = self._open_popup('Sales Report Date', '430x620')
        container = tk.Frame(popup, bg='#274610', highlightthickness=0)
        container.place(relx=0.5, rely=0.5, anchor='center', relwidth=0.94, relheight=0.94)
        self._popup_header(container, '', top_pad=10, show_title=False, close_command=popup.destroy)

        title = 'Select FROM Date' if field_name == 'from' else 'Select TO Date'
        body = tk.Frame(container, bg='#345713')
        body.pack(fill='both', expand=True, padx=12, pady=(8, 12))
        tk.Label(body, text=title, bg='#345713', fg='#72e8ff', font=('Georgia', 18, 'bold')).pack(pady=(14, 8))

        now = datetime.now()
        year = now.year
        month = now.month
        selected = {'value': None}
        month_var = tk.StringVar(value=f"{calendar.month_name[month]} {year}")
        selected_var = tk.StringVar(value='Selected: none')

        def redraw_days():
            month_var.set(f"{calendar.month_name[month]} {year}")
            for child in grid.winfo_children():
                child.destroy()
            for idx, name in enumerate(['Mo', 'Tu', 'We', 'Th', 'Fr', 'Sa', 'Su']):
                tk.Label(grid, text=name, bg='#4b791a', fg='#72e8ff', font=('Georgia', 10, 'bold')).grid(row=0, column=idx, padx=4, pady=(0, 8))
            cal = calendar.monthcalendar(year, month)
            for r, week in enumerate(cal, start=1):
                for c, day in enumerate(week):
                    if day == 0:
                        tk.Label(grid, text='', bg='#4b791a').grid(row=r, column=c, padx=2, pady=2)
                        continue
                    def select_day(d=day):
                        value = f'{month:02d}/{d:02d}/{year}'
                        selected['value'] = value
                        selected_var.set(f'Selected: {value}')
                    tk.Button(grid, text=str(day), command=select_day, bg='#f2ff4b', fg='#203000', font=('Georgia', 11, 'bold'), relief='flat', bd=0, width=4).grid(row=r, column=c, padx=1, pady=1, ipadx=6, ipady=6)

        nav = tk.Frame(body, bg='#4b791a')
        nav.pack(fill='x', padx=18, pady=(6, 4))
        def prev_month():
            nonlocal month, year
            month -= 1
            if month < 1:
                month = 12
                year -= 1
            redraw_days()
        def next_month():
            nonlocal month, year
            month += 1
            if month > 12:
                month = 1
                year += 1
            redraw_days()
        tk.Button(nav, text='<', command=prev_month, bg='#f2ff4b', fg='#203000', font=('Georgia', 12, 'bold'), relief='flat', bd=0, width=3).pack(side='left')
        tk.Label(nav, textvariable=month_var, bg='#4b791a', fg='#f2ff4b', font=('Georgia', 16, 'bold')).pack(side='left', expand=True)
        tk.Button(nav, text='>', command=next_month, bg='#f2ff4b', fg='#203000', font=('Georgia', 12, 'bold'), relief='flat', bd=0, width=3).pack(side='right')

        tk.Label(body, textvariable=selected_var, bg='#345713', fg='#f2ff4b', font=('Georgia', 10, 'bold')).pack(pady=(0, 8))
        grid = tk.Frame(body, bg='#4b791a')
        grid.pack(padx=18, pady=(0, 8), fill='x')
        redraw_days()

        def confirm():
            if not selected['value']:
                self._show_info_popup('Sales Report', 'Please select a date first.')
                return
            if field_name == 'from':
                self.from_date = selected['value']
            else:
                self.to_date = selected['value']
            popup.destroy()
            self._redraw(self.canvas.winfo_width(), self.canvas.winfo_height())

        button_wrap = tk.Frame(body, bg='#345713')
        button_wrap.pack(pady=(10, 20))
        tk.Button(button_wrap, text='OK', command=confirm, bg='#f2ff4b', fg='#203000', font=('Georgia', 12, 'bold'), relief='flat', bd=0, width=12, activebackground='#f2ff4b', activeforeground='#203000').pack(ipady=6)

    def _show_info_popup(self, title, message):
        popup = self._open_popup(title, '420x250')
        container = tk.Frame(popup, bg='#274610', highlightthickness=0)
        container.place(relx=0.5, rely=0.5, anchor='center', relwidth=0.94, relheight=0.94)
        self._popup_header(container, '', top_pad=10, show_title=False, close_command=popup.destroy)
        body = tk.Frame(container, bg='#345713')
        body.pack(fill='both', expand=True, padx=12, pady=(8, 12))
        tk.Label(body, text=title, bg='#345713', fg='#72e8ff', font=('Georgia', 18, 'bold')).pack(pady=(18, 18))
        tk.Label(body, text=message, bg='#345713', fg='#f2ff4b', font=('Georgia', 12, 'bold'), justify='center').pack(pady=(0, 18))
        button_wrap = tk.Frame(body, bg='#345713')
        button_wrap.pack(pady=(0, 16))
        tk.Button(button_wrap, text='OK', command=popup.destroy, bg='#f2ff4b', fg='#203000', font=('Georgia', 12, 'bold'), relief='flat', bd=0, width=12, activebackground='#f2ff4b', activeforeground='#203000').pack(ipady=6)

    def _open_popup(self, title, geometry):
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

    def _popup_header(self, parent, title, top_pad=8, show_title=True, close_command=None):
        header = tk.Frame(parent, bg='#355214', height=32)
        header.pack(fill='x', padx=10, pady=(top_pad, 6))
        header.pack_propagate(False)
        if show_title:
            tk.Label(header, text=title, bg='#355214', fg='#72e8ff', font=('Georgia', 12, 'bold')).pack(side='left', padx=10)
        tk.Button(header, text='X', command=close_command, bg='#355214', fg='#f2ff4b', font=('Georgia', 12, 'bold'), relief='flat', bd=0, activebackground='#355214', activeforeground='#f2ff4b', cursor='hand2').pack(side='right', padx=8)
        return header

if __name__ == '__main__':
    root = tk.Tk()
    root.title('Calico Sales Report')
    root.geometry(f'{WIN_W}x{WIN_H}')
    root.minsize(MIN_W, MIN_H)
    screen = SalesReportPage(root)
    screen.canvas.pack(fill='both', expand=True)
    root.mainloop()
