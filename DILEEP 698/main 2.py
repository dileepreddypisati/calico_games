
import tkinter as tk
from utils import WIN_W, WIN_H, MIN_W, MIN_H, BG, TITLE_CLR, LF, _ensure_lakki

from calico_customer_register import CustomerRegisterScreen
from calico_admin_register     import AdminRegisterScreen
from calico_customer_login     import CustomerLoginScreen
from calico_admin_login        import AdminLoginScreen

class CalicoGamesApp:
    NAV_H = 36

    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Calico Games")
        self.root.geometry(f"{WIN_W}x{WIN_H + self.NAV_H}")
        self.root.minsize(MIN_W, MIN_H + self.NAV_H)
        self.root.resizable(True, True)
        self.root.configure(bg=BG)

        _ensure_lakki()

        self._build_nav()

        self.container = tk.Frame(self.root, bg=BG)
        self.container.pack(side="top", fill="both", expand=True)

        self._build_screens()
        self.current_screen = None
        self.show("customer_login")

    def _build_nav(self):
        nav = tk.Frame(self.root, bg="#0a1520", height=self.NAV_H)
        nav.pack(side="top", fill="x")
        nav.pack_propagate(False)
        tabs = [
            ("Customer Login",    "customer_login"),
            ("Customer Register", "customer_register"),
            ("Admin Login",       "admin_login"),
            ("Admin Register",    "admin_register"),
        ]
        for label, key in tabs:
            b = tk.Button(nav, text=label,
                          bg="#162840", fg=TITLE_CLR,
                          relief="flat", font=(_ensure_lakki(), 10),
                          padx=10, pady=4, cursor="hand2",
                          activebackground="#1e3a60",
                          activeforeground=TITLE_CLR,
                          command=lambda k=key: self.show(k))
            b.pack(side="left", padx=3, pady=4)

    def _build_screens(self):
   
        self.screens = {
            "customer_login":    CustomerLoginScreen(self.container,
                                     navigate_to_register=lambda: self.show("customer_register")),
            "customer_register": CustomerRegisterScreen(self.container,
                                     navigate_to_login=lambda: self.show("customer_login")),
            "admin_login":       AdminLoginScreen(self.container,
                                     navigate_to_register=lambda: self.show("admin_register")),
            "admin_register":    AdminRegisterScreen(self.container,
                                     navigate_to_login=lambda: self.show("admin_login")),
        }
        # Hide all canvases initially
        for s in self.screens.values():
            s.canvas.pack_forget()

    def show(self, name):
        if self.current_screen:
            self.current_screen.canvas.pack_forget()
        screen = self.screens[name]
        # place=False is wrong — use pack into container, force a redraw
        screen.canvas.pack(fill="both", expand=True)
        # Force geometry update so canvas gets correct W/H immediately
        self.root.update_idletasks()
        # Manually trigger a redraw with the correct current size
        w = screen.canvas.winfo_width()
        h = screen.canvas.winfo_height()
        if w > 1 and h > 1:
            screen._redraw(w, h)
        self.current_screen = screen

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    CalicoGamesApp().run()
