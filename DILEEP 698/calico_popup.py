# =============================================================
#  Calico Games — Themed Popup
#  Single shared function for ALL popups across every screen.
#  Replaces all messagebox.showinfo / showerror calls.
# =============================================================

import tkinter as tk


def calico_popup(root, title: str, message: str,
                 kind: str = "info",   # "info" | "error" | "success" | "confirm"
                 on_ok=None,           # callback when OK clicked
                 on_cancel=None):      # callback when Cancel clicked (confirm only)
    """
    Opens a modal themed popup matching the Calico Games dark style.

    kind:
        "info"    — blue title, cyan message, gold OK button
        "success" — green title, gold message, gold OK button
        "error"   — red title, yellow message, gold OK button
        "confirm" — gold title, cyan message, OK + Cancel buttons

    Returns the Toplevel widget.
    """

    # ── Theme colours ─────────────────────────────────────────
    BG     = "#0b1123"
    PANEL  = "#0f1e38"
    BORDER = "#2a4070"

    title_colors = {
        "info":    "#9be9ff",
        "success": "#55dd55",
        "error":   "#ff5555",
        "confirm": "#f8c059",
    }
    title_clr = title_colors.get(kind, "#9be9ff")

    # ── Toplevel setup ────────────────────────────────────────
    top = tk.Toplevel(root)
    top.withdraw()
    top.overrideredirect(True)
    top.configure(bg=BORDER)
    top.resizable(False, False)
    top.transient(root.winfo_toplevel())
    top.grab_set()

    popup_w = 420
    popup_h = 230 if kind != "confirm" else 250

    root.update_idletasks()
    par = root.winfo_toplevel()
    x = par.winfo_rootx() + max(0, (par.winfo_width()  - popup_w) // 2)
    y = par.winfo_rooty() + max(0, (par.winfo_height() - popup_h) // 2)
    sw = par.winfo_screenwidth(); sh = par.winfo_screenheight()
    x = max(0, min(x, sw - popup_w))
    y = max(0, min(y, sh - popup_h - 40))
    top.geometry(f"{popup_w}x{popup_h}+{x}+{y}")

    def _close(cb=None):
        try: top.grab_release()
        except Exception: pass
        top.destroy()
        try: root.winfo_toplevel().focus_force()
        except Exception: pass
        if cb: cb()

    # ── Outer border frame ─────────────────────────────────────
    outer = tk.Frame(top, bg=BORDER, padx=2, pady=2)
    outer.pack(fill="both", expand=True)

    # ── Header ────────────────────────────────────────────────
    hdr = tk.Frame(outer, bg="#1a2c5b", height=42)
    hdr.pack(fill="x"); hdr.pack_propagate(False)

    tk.Label(hdr, text=title,
             bg="#1a2c5b", fg=title_clr,
             font=("Georgia", 13, "bold")
             ).pack(side="left", padx=16, pady=10)

    tk.Button(hdr, text="✕",
              command=lambda: _close(on_cancel if kind=="confirm" else on_ok),
              bg="#1a2c5b", fg="#f8c059",
              relief="flat", bd=0, cursor="hand2",
              font=("Georgia", 13, "bold"),
              activebackground="#1a2c5b",
              activeforeground="#ffffff"
              ).pack(side="right", padx=10)

    # ── Body ──────────────────────────────────────────────────
    body = tk.Frame(outer, bg=PANEL)
    body.pack(fill="both", expand=True, padx=0, pady=0)

    tk.Label(body, text=message,
             bg=PANEL, fg="#f8c059",
             font=("Georgia", 12, "bold"),
             wraplength=370, justify="center"
             ).pack(expand=True, padx=20, pady=(20, 14))

    # ── Buttons ───────────────────────────────────────────────
    btn_row = tk.Frame(body, bg=PANEL)
    btn_row.pack(pady=(0, 18))

    tk.Button(btn_row, text="OK",
              command=lambda: _close(on_ok),
              bg="#f8c059", fg="#0b1123",
              relief="flat", bd=0, cursor="hand2",
              font=("Georgia", 12, "bold"), width=12,
              activebackground="#e0a835",
              activeforeground="#0b1123"
              ).pack(side="left", ipady=6, padx=(0, 8 if kind=="confirm" else 0))

    if kind == "confirm":
        tk.Button(btn_row, text="Cancel",
                  command=lambda: _close(on_cancel),
                  bg="#3a5080", fg="#ffffff",
                  relief="flat", bd=0, cursor="hand2",
                  font=("Georgia", 12, "bold"), width=12,
                  activebackground="#4a6090",
                  activeforeground="#ffffff"
                  ).pack(side="left", ipady=6)

    top.deiconify()
    top.lift()
    top.focus_force()
    top.bind("<Return>", lambda e: _close(on_ok))
    top.bind("<Escape>", lambda e: _close(on_cancel if kind=="confirm" else on_ok))
    return top
