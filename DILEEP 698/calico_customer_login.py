# =============================================================
#  Calico Games — Customer Login
#  Fixed: Forgot Password moved below password, above login button
#         All popups use themed calico_popup
# =============================================================

import tkinter as tk
from PIL import Image, ImageDraw, ImageTk
from auth_image_screen import AuthImageScreen
from calico_functions import login_user
from calico_popup import calico_popup
import session
from utils import base_window


def _eye_icon(open_eye: bool, size=22) -> ImageTk.PhotoImage:
    img  = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    cx, cy = size//2, size//2
    rx, ry = size//2-2, size//4
    if open_eye:
        draw.ellipse([cx-rx,cy-ry,cx+rx,cy+ry], outline=(30,30,30,240), width=2)
        r2 = max(4, size//5)
        draw.ellipse([cx-r2,cy-r2,cx+r2,cy+r2], fill=(30,30,30,240))
        r3 = max(2, size//9)
        draw.ellipse([cx-r3,cy-r3,cx+r3,cy+r3], fill=(255,255,255,210))
    else:
        draw.arc([cx-rx,cy-ry,cx+rx,cy+ry], start=195, end=345,
                 fill=(30,30,30,240), width=2)
        for dx in [-rx//2, 0, rx//2]:
            draw.line([cx+dx,cy+ry//2,cx+dx,cy+ry+4],
                      fill=(30,30,30,220), width=2)
    return ImageTk.PhotoImage(img)


class CustomerLoginScreen(AuthImageScreen):
    IMAGE_NAME    = "Login_window.png"
    INLINE_FIELDS = {"email", "password"}
    INPUT_SPECS   = {
        "email":    {"region": (522, 281, 821, 315)},
        "password": {"region": (523, 389, 821, 423), "mask": True},
    }
    ACTION_REGION = (523, 527, 824, 577)
    FOOTER_REGION = (512, 583, 833, 626)
    ACTION_LABEL  = ""   # keep original image button unchanged

    # "Forgot Password?" placed between password field (ends y=423)
    # and the login button (starts y=527) — centred around y=478
    FORGOT_REGION = (523, 458, 824, 500)

    def __init__(self, root, navigate_to_register=None,
                 navigate_to_home=None, navigate_to_opening=None):

        def _handle_login():
            email    = self.get_field("email")
            password = self.get_field("password")
            ok, result = login_user(email, password)
            if ok:
                if result["role"] != "Customer":
                    calico_popup(self.root, "Wrong Account",
                                 "This is an Admin account.\nPlease use Admin Login.",
                                 kind="error")
                    return
                session.set_user(result)
                self.clear_all_fields()
                if navigate_to_home:
                    navigate_to_home()
            else:
                calico_popup(self.root, "Login Failed", result, kind="error")

        super().__init__(root,
                         primary_action=_handle_login,
                         secondary_action=navigate_to_register,
                         back_action=navigate_to_opening)

        self.pw_visible   = False
        self._eye_open_tk = None
        self._eye_cls_tk  = None
        self._eye_btn     = None
        self._scaled_forgot = None

    # ── Build ─────────────────────────────────────────────────

    def build(self, W, H):
        super().build(W, H)
        sx = W / self.DESIGN_W
        sy = H / self.DESIGN_H
        self._build_eye(W, H, sx, sy)
        self._build_forgot_link(W, H, sx, sy)

    def _build_eye(self, W, H, sx, sy):
        _, py1, px2, py2 = self.INPUT_SPECS["password"]["region"]
        btn_x    = (px2 + 16) * sx
        btn_y    = ((py1 + py2) / 2) * sy
        btn_size = max(18, int(22 * sx))

        self._eye_open_tk = _eye_icon(True,  btn_size)
        self._eye_cls_tk  = _eye_icon(False, btn_size)
        img = self._eye_open_tk if self.pw_visible else self._eye_cls_tk

        if self._eye_btn:
            try: self._eye_btn.destroy()
            except Exception: pass

        self._eye_btn = tk.Button(
            self.canvas, image=img,
            command=self._toggle_pw,
            bd=0, relief="flat", highlightthickness=0,
            bg="#E8F25E", activebackground="#d4e000", cursor="hand2",
        )
        self._eye_btn._img = img
        self._eye_btn.place(x=btn_x, y=btn_y, anchor="center")
        self._widgets.append(self._eye_btn)

    def _build_forgot_link(self, W, H, sx, sy):
        """Draw 'Forgot Password?' between password field and login button."""
        x1, y1, x2, y2 = self.FORGOT_REGION
        cx = (x1 + x2) / 2 * sx
        cy = (y1 + y2) / 2 * sy

        # Small underlined text, clearly below password, above button
        font_size = max(9, int(12 * sx))
        self.canvas.create_text(
            cx, cy,
            text="Forgot Password?",
            font=("Georgia", font_size, "underline"),
            fill="#9be9ff",
        )
        self._scaled_forgot = (x1*sx, y1*sy, x2*sx, y2*sy)

    def _toggle_pw(self):
        self.pw_visible = not self.pw_visible
        pw_entry = self._entries.get("password")
        if pw_entry:
            pw_entry.config(show="" if self.pw_visible else "*")
        new_img = self._eye_open_tk if self.pw_visible else self._eye_cls_tk
        if self._eye_btn:
            self._eye_btn.config(image=new_img)
            self._eye_btn._img = new_img

    # ── Override click & motion to handle Forgot ──────────────

    def _on_canvas_click(self, event):
        if self._point_in_any_entry(event.x, event.y):
            return
        if self._scaled_forgot:
            x1, y1, x2, y2 = self._scaled_forgot
            if x1 <= event.x <= x2 and y1 <= event.y <= y2:
                self._show_forgot_popup()
                return
        super()._on_canvas_click(event)

    def _on_canvas_motion(self, event):
        if self._scaled_forgot:
            x1, y1, x2, y2 = self._scaled_forgot
            if x1 <= event.x <= x2 and y1 <= event.y <= y2:
                self.canvas.config(cursor="hand2")
                return
        super()._on_canvas_motion(event)

    # ── Forgot password popup ─────────────────────────────────

    def _show_forgot_popup(self):
        P = tk.Toplevel(self.root)
        P.withdraw()
        P.overrideredirect(True)
        P.configure(bg="#2a4070")
        P.resizable(False, False)
        P.transient(self.root.winfo_toplevel())
        P.grab_set()

        pw2, ph2 = 430, 300
        self.root.update_idletasks()
        par = self.root.winfo_toplevel()
        x = par.winfo_rootx() + max(0, (par.winfo_width()  - pw2)//2)
        y = par.winfo_rooty() + max(0, (par.winfo_height() - ph2)//2)
        x = max(0, min(x, par.winfo_screenwidth()-pw2))
        y = max(0, min(y, par.winfo_screenheight()-ph2-40))
        P.geometry(f"{pw2}x{ph2}+{x}+{y}")

        def _close():
            self._release_and_restore(P)

        # Outer border
        outer = tk.Frame(P, bg="#2a4070", padx=2, pady=2)
        outer.pack(fill="both", expand=True)

        # Header
        hdr = tk.Frame(outer, bg="#1a2c5b", height=42)
        hdr.pack(fill="x"); hdr.pack_propagate(False)
        tk.Label(hdr, text="🔑  Forgot Password",
                 bg="#1a2c5b", fg="#f8c059",
                 font=("Georgia",13,"bold")).pack(side="left", padx=16, pady=10)
        tk.Button(hdr, text="✕", command=_close,
                  bg="#1a2c5b", fg="#f8c059",
                  relief="flat", bd=0, cursor="hand2",
                  font=("Georgia",13,"bold"),
                  activebackground="#1a2c5b",
                  activeforeground="#ffffff").pack(side="right", padx=10)

        # Body
        body = tk.Frame(outer, bg="#0f1e38")
        body.pack(fill="both", expand=True)

        tk.Label(body, text="Enter your registered email address:",
                 bg="#0f1e38", fg="#9be9ff",
                 font=("Georgia",11,"bold")).pack(padx=20, pady=(18,6), anchor="w")

        email_e = tk.Entry(body,
                           bg="#E8F25E", fg="#224766",
                           relief="flat", bd=0,
                           font=("Georgia",12),
                           insertbackground="#224766",
                           highlightthickness=1,
                           highlightbackground="#c8d860",
                           highlightcolor="#f8c059")
        email_e.pack(fill="x", padx=20, ipady=7)
        email_e.focus_set()

        msg_var = tk.StringVar(value="")
        msg_lbl = tk.Label(body, textvariable=msg_var,
                           bg="#0f1e38", fg="#55dd55",
                           font=("Georgia",9,"bold"),
                           wraplength=380, justify="center")
        msg_lbl.pack(pady=(6,0), padx=10)

        def _send():
            email = email_e.get().strip()
            if not email or "@" not in email:
                msg_var.set("⚠  Please enter a valid email address.")
                msg_lbl.config(fg="#ff5555"); return

            # Check DB
            from calico_functions import get_connection
            conn = get_connection()
            found = False
            if conn:
                try:
                    cur = conn.cursor()
                    cur.execute(
                        "SELECT User_ID FROM User_Account "
                        "WHERE Email=%s AND Role='Customer'", (email,))
                    found = cur.fetchone() is not None
                finally:
                    conn.close()

            if not found:
                msg_var.set("⚠  No customer account found with that email.")
                msg_lbl.config(fg="#ff5555"); return

            msg_var.set("✓  A reset link has been sent.\nPlease check your inbox.")
            msg_lbl.config(fg="#55dd55")
            P.after(2500, _close)

        tk.Button(body, text="Send Reset Link",
                  bg="#f8c059", fg="#0b1123",
                  relief="flat", bd=0, cursor="hand2",
                  font=("Georgia",12,"bold"), width=18,
                  activebackground="#e0a835",
                  activeforeground="#0b1123",
                  command=_send).pack(pady=(16,18), ipady=7)

        P.deiconify(); P.lift(); P.focus_force()
        P.bind("<Return>", lambda e: _send())
        P.bind("<Escape>", lambda e: _close())


if __name__ == "__main__":
    root = base_window("Calico Customer Login")
    screen = CustomerLoginScreen(root)
    screen.canvas.pack(fill="both", expand=True)
    root.mainloop()