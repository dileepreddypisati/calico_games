# =============================================================
#  Calico Games — Customer Register
#  Fixed: popup X releases grab properly, fields work after close
# =============================================================

import tkinter as tk
from PIL import Image, ImageDraw, ImageTk
from auth_image_screen import AuthImageScreen
from calico_functions import register_customer
from calico_popup import calico_popup
from calico_validators import (
    validate_name, validate_email, validate_phone,
    validate_password, validate_confirm_password, validate_dob, validate_zip
)
from utils import base_window


def _eye_icon(open_eye: bool, size=22) -> ImageTk.PhotoImage:
    img  = Image.new("RGBA", (size, size), (0,0,0,0))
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


class CustomerRegisterScreen(AuthImageScreen):
    IMAGE_NAME    = "Customer_Register.png"
    INLINE_FIELDS = {"first_name","last_name","email","phone","password"}
    INPUT_SPECS   = {
        "first_name": {"region":(529,280,847,314),"pad_y":0},
        "last_name":  {"region":(529,352,847,386),"pad_y":-11},
        "email":      {"region":(529,410,847,444),"pad_y":-13},
        "phone":      {"region":(529,474,847,508),"pad_y":-22,
                       "allowed_chars":"0123456789+-"},
        "password":   {"region":(529,504,847,538),"mask":True,"pad_y":2},
    }
    ACTION_REGION = (530,558,845,616)
    FOOTER_REGION = (530,627,846,660)
    ACTION_LABEL  = "Continue  →"

    def __init__(self, root, navigate_to_login=None,
                 navigate_to_home=None, navigate_to_opening=None):
        self._nav_home    = navigate_to_home
        self._popup_open  = False
        self.pw_visible   = False
        self._eye_open_tk = None
        self._eye_cls_tk  = None
        self._eye_btn     = None

        def _handle():
            if self._popup_open:
                return
            fn = self.get_field("first_name")
            ln = self.get_field("last_name")
            em = self.get_field("email")
            ph = self.get_field("phone")
            pw = self.get_field("password")
            for v, f in [
                (fn, lambda v: validate_name(v,"First name")),
                (ln, lambda v: validate_name(v,"Last name")),
                (em, validate_email),
                (ph, validate_phone),
                (pw, validate_password),
            ]:
                ok, msg = f(v)
                if not ok:
                    self._show_error(msg); return
            self._open_popup(fn, ln, em, ph, pw)

        super().__init__(root,
                         primary_action=_handle,
                         secondary_action=navigate_to_login,
                         back_action=navigate_to_opening)

    # ── Build: draw entries + eye button each resize ──────────

    def build(self, W, H):
        super().build(W, H)
        self._build_eye(W, H)

    def _build_eye(self, W, H):
        sx = W / self.DESIGN_W
        sy = H / self.DESIGN_H
        _, py1, px2, py2 = self.INPUT_SPECS["password"]["region"]
        pad_y    = self.INPUT_SPECS["password"].get("pad_y", 0)
        btn_x    = (px2 + 16) * sx
        btn_y    = ((py1+py2)/2 + pad_y) * sy
        btn_size = max(18, int(22*sx))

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

    def _toggle_pw(self):
        self.pw_visible = not self.pw_visible
        pw_entry = self._entries.get("password")
        if pw_entry:
            pw_entry.config(show="" if self.pw_visible else "*")
        new_img = self._eye_open_tk if self.pw_visible else self._eye_cls_tk
        if self._eye_btn:
            self._eye_btn.config(image=new_img)
            self._eye_btn._img = new_img

    # ── Second-step registration popup ───────────────────────

    def _open_popup(self, fn, ln, em, ph, pw):
        self._popup_open = True

        P = tk.Toplevel(self.root)
        P.withdraw(); P.overrideredirect(True)
        P.configure(bg="#0d1b2e")
        P.transient(self.root.winfo_toplevel())
        P.grab_set()

        popup_w, popup_h = 460, 590
        self.root.update_idletasks()
        par = self.root.winfo_toplevel()
        x = par.winfo_rootx() + max(0,(par.winfo_width()-popup_w)//2)
        y = par.winfo_rooty() + max(0,(par.winfo_height()-popup_h)//2)
        x = max(0, min(x, par.winfo_screenwidth()-popup_w))
        y = max(0, min(y, par.winfo_screenheight()-popup_h-40))
        P.geometry(f"{popup_w}x{popup_h}+{x}+{y}")
        P.deiconify()

        def _close():
            self._popup_open = False
            # ── THE critical fix: release BEFORE destroy ──────
            self._release_and_restore(P)

        # Header
        hdr = tk.Frame(P, bg="#1a2c5b", height=44)
        hdr.pack(fill="x", side="top"); hdr.pack_propagate(False)
        tk.Label(hdr, text="Complete Registration",
                 bg="#1a2c5b", fg="#f8c059",
                 font=("Georgia",13,"bold")).pack(side="left", padx=14, pady=10)
        tk.Button(hdr, text="X", command=_close,
                  bg="#1a2c5b", fg="#f8c059",
                  relief="flat", bd=0, cursor="hand2",
                  font=("Georgia",13,"bold"),
                  activebackground="#1a2c5b",
                  activeforeground="#ffffff").pack(side="right", padx=10)

        # Register button — pinned to bottom so always visible
        bot = tk.Frame(P, bg="#0d1b2e", pady=10)
        bot.pack(fill="x", side="bottom")
        err_var = tk.StringVar(value="")
        tk.Label(bot, textvariable=err_var,
                 bg="#0d1b2e", fg="#ff5555",
                 font=("Georgia",9,"bold"),
                 wraplength=430, justify="center"
                 ).pack(fill="x", padx=12, pady=(0,4))
        tk.Button(bot, text="Register",
                  bg="#f8c059", fg="#224766",
                  relief="flat", bd=0, cursor="hand2",
                  font=("Georgia",14,"bold"), width=20,
                  activebackground="#e0a835", activeforeground="#224766",
                  command=lambda: _submit()
                  ).pack(ipady=9)

        # Scrollable fields body
        body = tk.Frame(P, bg="#112040")
        body.pack(fill="both", expand=True, padx=2)

        LKW = dict(bg="#112040", fg="#f8c059",
                   font=("Georgia",10,"bold"), anchor="w")
        EKW = dict(bg="#E8F25E", fg="#224766",
                   relief="flat", bd=0, font=("Georgia",11),
                   insertbackground="#224766",
                   highlightthickness=1, highlightbackground="#c8d860",
                   highlightcolor="#f8c059")

        hints = {
            "dob":      "e.g. 1998-06-15",
            "street":   "e.g. 123 Main St",
            "city":     "e.g. Mount Pleasant",
            "state":    "e.g. MI",
            "zip_code": "e.g. 48858",
        }

        fields = {}
        for key, lbl, is_pw in [
            ("confirm_pw", "Confirm Password",            True),
            ("dob",        "Date of Birth (YYYY-MM-DD)", False),
            ("street",     "Street Address",              False),
            ("city",       "City",                        False),
            ("state",      "State (2-letter)",            False),
            ("zip_code",   "Zip Code (5 digits)",         False),
        ]:
            row = tk.Frame(body, bg="#112040")
            row.pack(fill="x", padx=16, pady=(5,0))
            tk.Label(row, text=lbl, **LKW).pack(fill="x")

            # For confirm_pw: row + eye checkbox on same line
            if is_pw:
                pw_row = tk.Frame(row, bg="#112040")
                pw_row.pack(fill="x")
                e = tk.Entry(pw_row, **EKW, show="*")
                e.pack(side="left", fill="x", expand=True, ipady=5)
                show_var = tk.BooleanVar(value=False)
                def _toggle_cpw(var=show_var, entry=e):
                    entry.config(show="" if var.get() else "*")
                tk.Checkbutton(pw_row, text="👁", variable=show_var,
                               command=_toggle_cpw,
                               bg="#112040", fg="#f8c059",
                               selectcolor="#1a2c5b",
                               activebackground="#112040",
                               activeforeground="#f8c059",
                               font=("Georgia",11), bd=0,
                               highlightthickness=0,
                               cursor="hand2"
                               ).pack(side="left", padx=(4,0))
            else:
                e = tk.Entry(row, **EKW); e.pack(fill="x", ipady=5)
                h = hints.get(key,"")
                if h:
                    e.insert(0, h); e.config(fg="#888844")
                    def _fi(ev, w=e, ht=h):
                        if w.get()==ht:
                            w.delete(0,"end"); w.config(fg="#224766")
                    def _fo(ev, w=e, ht=h):
                        if not w.get().strip():
                            w.insert(0,ht); w.config(fg="#888844")
                    e.bind("<FocusIn>",  _fi)
                    e.bind("<FocusOut>", _fo)

            fields[key] = e

        tk.Label(body,
                 text="Password: uppercase+number+8 chars  |  DOB: YYYY-MM-DD  |  Zip: 5 digits",
                 bg="#112040", fg="#7799bb",
                 font=("Georgia",8), wraplength=430, justify="center"
                 ).pack(padx=10, pady=(6,0))

        # ── Validation & DB submit ────────────────────────────

        def _gv(k):
            v = fields[k].get().strip()
            return "" if v == hints.get(k,"") else v

        def _submit():
            err_var.set("")
            cpw      = fields["confirm_pw"].get()
            dob      = _gv("dob")
            street   = _gv("street")
            city     = _gv("city")
            state    = _gv("state")
            zip_code = _gv("zip_code")

            ok, msg = validate_confirm_password(pw, cpw)
            if not ok:
                err_var.set("⚠ "+msg)
                fields["confirm_pw"].focus_set(); return

            ok, msg = validate_dob(dob)
            if not ok:
                err_var.set("⚠ Date of Birth: "+msg)
                fields["dob"].focus_set(); return

            ok, msg = validate_zip(zip_code)
            if not ok:
                err_var.set("⚠ Zip Code: "+msg)
                fields["zip_code"].focus_set(); return

            for fk, fl in [("street","Street"),("city","City"),("state","State")]:
                if not _gv(fk):
                    err_var.set(f"⚠ {fl} cannot be empty.")
                    fields[fk].focus_set(); return

            ok, msg = register_customer(
                first_name=fn, last_name=ln,
                email=em, password=pw,
                confirm_password=cpw,
                dob=dob, phone=ph,
                street=street, city=city,
                state=state, zip_code=zip_code,
            )
            if ok:
                _close()
                self._show_success(
                    f"Welcome, {fn.title()}!\n\n"
                    "Account created successfully.\nPlease log in."
                )
                self.clear_all_fields()
                if self._nav_home:
                    self._nav_home()
            else:
                err_var.set("⚠ "+msg)

        P.bind("<Return>", lambda e: _submit())
        fields["confirm_pw"].focus_set()


if __name__ == "__main__":
    root = base_window("Calico Customer Register")
    screen = CustomerRegisterScreen(root)
    screen.canvas.pack(fill="both", expand=True)
    root.mainloop()