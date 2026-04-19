import tkinter as tk
from auth_image_screen import AuthImageScreen
from calico_functions import create_staff
from calico_validators import (
    validate_name, validate_email, validate_phone,
    validate_password, validate_confirm_password, validate_dob, validate_zip
)
from utils import base_window


class AdminRegisterScreen(AuthImageScreen):
    IMAGE_NAME    = "Admin_Register.png"
    INLINE_FIELDS = {"first_name","last_name","email","phone","password"}
    INPUT_SPECS   = {
        "first_name": {"region":(529,280,847,314),"pad_y":0,"max_length":15},
        "last_name":  {"region":(529,352,847,386),"pad_y":-10,"max_length":15},
        "email":      {"region":(529,410,847,444),"pad_y":-12,"max_length":30,"font_scale":11},
        "phone":      {"region":(529,474,847,508),"pad_y":-22,"allowed_chars":"0123456789+-","max_length":15},
        "password":   {"region":(529,504,847,538),"mask":True,"pad_y":0},
    }
    ACTION_REGION = (530,558,846,616)
    FOOTER_REGION = (531,627,845,660)
    ACTION_LABEL  = "Continue  →"

    def __init__(self, root, navigate_to_login=None,
                 navigate_to_home=None, navigate_to_opening=None):
        self._nav_home   = navigate_to_home
        self._popup_open = False

        def _handle():
            if self._popup_open: return
            fn=self.get_field("first_name"); ln=self.get_field("last_name")
            em=self.get_field("email");      ph=self.get_field("phone")
            pw=self.get_field("password")
            for v,f in [(fn,lambda v:validate_name(v,"First name")),
                        (ln,lambda v:validate_name(v,"Last name")),
                        (em,validate_email),(ph,validate_phone),(pw,validate_password)]:
                ok,msg=f(v)
                if not ok: self._show_error(msg); return
            self._open_popup(fn,ln,em,ph,pw)

        super().__init__(root,primary_action=_handle,
                         secondary_action=navigate_to_login,
                         back_action=navigate_to_opening)

    def _open_popup(self, fn,ln,em,ph,pw):
        self._popup_open = True
        P = tk.Toplevel(self.root)
        P.withdraw(); P.overrideredirect(True)
        P.configure(bg="#0d1b2e")
        P.transient(self.root.winfo_toplevel()); P.grab_set()

        pw2,ph2 = 460,560
        self.root.update_idletasks()
        par = self.root.winfo_toplevel()
        x = par.winfo_rootx()+max(0,(par.winfo_width()-pw2)//2)
        y = par.winfo_rooty()+max(0,(par.winfo_height()-ph2)//2)
        x = max(0,min(x,par.winfo_screenwidth()-pw2))
        y = max(0,min(y,par.winfo_screenheight()-ph2-40))
        P.geometry(f"{pw2}x{ph2}+{x}+{y}"); P.deiconify()

        def _close():
            self._popup_open = False
            P.grab_release(); P.destroy()
            self.root.after(50, self.canvas.focus_set)

        # Header
        hdr = tk.Frame(P,bg="#2c1a5b",height=44)
        hdr.pack(fill="x",side="top"); hdr.pack_propagate(False)
        tk.Label(hdr,text="Complete Staff Registration",bg="#2c1a5b",fg="#f8c059",
                 font=("Georgia",13,"bold")).pack(side="left",padx=14,pady=10)
        tk.Button(hdr,text="X",command=_close,bg="#2c1a5b",fg="#f8c059",
                  relief="flat",bd=0,cursor="hand2",font=("Georgia",13,"bold"),
                  activebackground="#2c1a5b",activeforeground="#fff").pack(side="right",padx=10)

        # Register button pinned to BOTTOM
        bot = tk.Frame(P,bg="#0d1b2e",pady=10)
        bot.pack(fill="x",side="bottom")
        err_var = tk.StringVar(value="")
        tk.Label(bot,textvariable=err_var,bg="#0d1b2e",fg="#ff5555",
                 font=("Georgia",9,"bold"),wraplength=430,justify="center").pack(fill="x",padx=12,pady=(0,4))
        tk.Button(bot,text="Create Staff Account",bg="#f8c059",fg="#224766",
                  relief="flat",bd=0,cursor="hand2",
                  font=("Georgia",13,"bold"),width=22,
                  activebackground="#e0a835",activeforeground="#224766",
                  command=lambda:_submit()).pack(ipady=9)

        # Fields
        body = tk.Frame(P,bg="#1a0f2e")
        body.pack(fill="both",expand=True,padx=2)

        LKW = dict(bg="#1a0f2e",fg="#f8c059",font=("Georgia",10,"bold"),anchor="w")
        EKW = dict(bg="#E8F25E",fg="#224766",relief="flat",bd=0,
                   font=("Georgia",11),insertbackground="#224766",
                   highlightthickness=1,highlightbackground="#c8d860",highlightcolor="#f8c059")
        hints={"confirm_pw":"","dob":"e.g. 1985-03-15","street":"e.g. 123 Main St",
               "city":"e.g. New York","state":"e.g. NY","zip_code":"e.g. 10001"}

        fields={}
        for key,lbl,is_pw in [("confirm_pw","Confirm Password",True),
                               ("dob","Date of Birth (YYYY-MM-DD)",False),
                               ("street","Street Address",False),
                               ("city","City",False),
                               ("state","State (2-letter)",False),
                               ("zip_code","Zip Code (5 digits)",False)]:
            r=tk.Frame(body,bg="#1a0f2e"); r.pack(fill="x",padx=16,pady=(5,0))
            tk.Label(r,text=lbl,**LKW).pack(fill="x")
            e=tk.Entry(r,**EKW,show="*" if is_pw else ""); e.pack(fill="x",ipady=5)
            fields[key]=e
            h=hints.get(key,"")
            if h:
                e.insert(0,h); e.config(fg="#888844")
                e.bind("<FocusIn>",  lambda ev,w=e,ht=h: (w.delete(0,"end"),w.config(fg="#224766")) if w.get()==ht else None)
                e.bind("<FocusOut>", lambda ev,w=e,ht=h: (w.insert(0,ht),w.config(fg="#888844")) if not w.get().strip() else None)

        tk.Label(body,text="Password: uppercase+number+8 chars  |  DOB: YYYY-MM-DD  |  Zip: 5 digits",
                 bg="#1a0f2e",fg="#9988bb",font=("Georgia",8),wraplength=430,justify="center").pack(padx=10,pady=(6,0))

        def _gv(k): v=fields[k].get().strip(); return "" if v==hints.get(k,"") else v

        def _submit():
            err_var.set("")
            cpw=fields["confirm_pw"].get()
            dob=_gv("dob"); street=_gv("street"); city=_gv("city")
            state=_gv("state"); zc=_gv("zip_code")
            ok,msg=validate_confirm_password(pw,cpw)
            if not ok: err_var.set("⚠ "+msg); fields["confirm_pw"].focus_set(); return
            ok,msg=validate_dob(dob)
            if not ok: err_var.set("⚠ Date of Birth: "+msg); fields["dob"].focus_set(); return
            ok,msg=validate_zip(zc)
            if not ok: err_var.set("⚠ Zip: "+msg); fields["zip_code"].focus_set(); return
            for k,l in [("street","Street"),("city","City"),("state","State")]:
                if not _gv(k): err_var.set(f"⚠ {l} cannot be empty."); fields[k].focus_set(); return
            ok,msg=create_staff(first_name=fn,last_name=ln,email=em,password=pw,
                dob=dob,phone=ph,street=street,city=city,state=state,zip_code=zc)
            if ok:
                _close()
                self._show_success(f"Staff account for {fn.title()} created!\nThey can now log in.")
                self.clear_all_fields()
                if self._nav_home: self._nav_home()
            else:
                err_var.set("⚠ "+msg)

        P.bind("<Return>", lambda e:_submit())
        fields["confirm_pw"].focus_set()


if __name__ == "__main__":
    root = base_window("Calico Admin Register")
    screen = AdminRegisterScreen(root)
    screen.canvas.pack(fill="both", expand=True)
    root.mainloop()