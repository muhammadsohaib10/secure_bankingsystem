import tkinter as tk
from tkinter import ttk, messagebox
from utils.exceptions import BankingError

class LoginWindow(ttk.Frame):
    def __init__(self, parent, auth, on_login, on_register):
        super().__init__(parent,style="App.TFrame"); self._auth,self._on_login=auth,on_login
        self.columnconfigure(0,weight=1); self.rowconfigure(0,weight=1); card=ttk.Frame(self,style="LoginCard.TFrame",padding=38); card.grid(row=0,column=0)
        ttk.Label(card,text="SB",style="LoginMark.TLabel").pack(); ttk.Label(card,text="SECURE BANKING",style="LoginTitle.TLabel").pack(pady=(14,3)); ttk.Label(card,text="Your trusted digital banking",style="Muted.TLabel").pack(pady=(0,28))
        ttk.Label(card,text="Email").pack(anchor="w"); self.email=ttk.Entry(card,width=38,style="Bank.TEntry"); self.email.pack(fill="x",pady=(5,15)); ttk.Label(card,text="Password").pack(anchor="w")
        row=ttk.Frame(card,style="LoginCard.TFrame"); row.pack(fill="x",pady=(5,18)); self.password=ttk.Entry(row,show="*",style="Bank.TEntry"); self.password.pack(side="left",fill="x",expand=True); self.reveal=False; ttk.Button(row,text="Show",command=self.toggle).pack(side="left",padx=(6,0))
        self.login_button=ttk.Button(card,text="Login",style="Primary.TButton",command=self.login); self.login_button.pack(fill="x"); ttk.Label(card,text="Don't have an account?",style="Muted.TLabel").pack(pady=(20,2)); ttk.Button(card,text="Register",style="Link.TButton",command=on_register).pack()
        self.email.focus_set()
    def toggle(self): self.reveal=not self.reveal; self.password.config(show="" if self.reveal else "*")
    def login(self):
        self.login_button.state(["disabled"]); self.login_button.config(text="Signing in..."); self.update_idletasks()
        try: self._auth.login(self.email.get(),self.password.get()); self._on_login()
        except BankingError as exc: messagebox.showerror("Sign in",str(exc),parent=self)
        finally:
            if self.winfo_exists(): self.login_button.state(["!disabled"]); self.login_button.config(text="Login")
