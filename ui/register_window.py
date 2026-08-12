from tkinter import ttk, messagebox
from utils.exceptions import BankingError

class RegisterWindow(ttk.Frame):
    def __init__(self,parent,auth,on_done,on_back):
        super().__init__(parent,style="App.TFrame"); self._auth,self._done=auth,on_done; self.columnconfigure(0,weight=1); self.rowconfigure(0,weight=1)
        card=ttk.Frame(self,style="LoginCard.TFrame",padding=32); card.grid(row=0,column=0); ttk.Label(card,text="Create your profile",style="LoginTitle.TLabel").pack(anchor="w"); ttk.Label(card,text="Account details are protected with bcrypt password hashing.",style="Muted.TLabel").pack(anchor="w",pady=(4,20)); self.fields={}
        for key,label,secret in (("name","Full Name",False),("email","Email",False),("phone","Phone",False),("password","Password",True),("confirm","Confirm Password",True)):
            ttk.Label(card,text=label).pack(anchor="w"); entry=ttk.Entry(card,show="*" if secret else "",width=40,style="Bank.TEntry"); entry.pack(fill="x",pady=(4,11)); self.fields[key]=entry
        self.show_password=False; ttk.Button(card,text="Show passwords",style="Link.TButton",command=self.toggle).pack(anchor="w"); ttk.Label(card,text="Use 8+ characters with uppercase, lowercase, and a number.",style="Muted.TLabel").pack(anchor="w",pady=(9,16))
        ttk.Button(card,text="Register",style="Primary.TButton",command=self.register).pack(fill="x"); ttk.Button(card,text="Back to Login",style="Link.TButton",command=on_back).pack(pady=(10,0))
    def toggle(self):
        self.show_password=not self.show_password
        for key in ("password","confirm"): self.fields[key].config(show="" if self.show_password else "*")
    def register(self):
        try:
            f=self.fields; self._auth.register(f["name"].get(),f["email"].get(),f["phone"].get(),f["password"].get(),f["confirm"].get(),"SAVINGS"); messagebox.showinfo("Registration","Your Savings account was created. Please sign in.",parent=self); self._done()
        except BankingError as exc: messagebox.showerror("Registration",str(exc),parent=self)
