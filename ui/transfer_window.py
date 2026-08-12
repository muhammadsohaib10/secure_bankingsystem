import tkinter as tk
from tkinter import ttk, messagebox
from utils.exceptions import BankingError

class TransferWindow:
    def __init__(self, parent, service, on_done, sender_account):
        self.window=tk.Toplevel(parent); self.window.title("Transfer Money"); self.window.geometry("470x410"); self.window.transient(parent); self.window.grab_set(); self.service,self.done=service,on_done
        frame=ttk.Frame(self.window,style="App.TFrame",padding=28); frame.pack(fill="both",expand=True)
        ttk.Label(frame,text="Transfer Money",style="PageTitle.TLabel").pack(anchor="w"); ttk.Label(frame,text=f"From account: {sender_account['account_number']}",style="Muted.TLabel").pack(anchor="w",pady=(3,22))
        self.entries=[]
        for label in ("Recipient account", "Amount", "Description"):
            ttk.Label(frame,text=label).pack(anchor="w"); entry=ttk.Entry(frame,style="Bank.TEntry"); entry.pack(fill="x",pady=(5,14)); self.entries.append(entry)
        ttk.Button(frame,text="Transfer Money",style="Primary.TButton",command=self.submit).pack(fill="x",pady=(5,0))
    def submit(self):
        recipient, amount, description=(entry.get() for entry in self.entries)
        if not messagebox.askokcancel("Confirm Transfer",f"Transfer Rs. {amount} to account {recipient}?",parent=self.window): return
        try:
            self.service.transfer(recipient,amount,description); messagebox.showinfo("Transfer Successful","Your transfer was completed.",parent=self.window); self.window.destroy(); self.done()
        except BankingError as exc: messagebox.showerror("Transfer",str(exc),parent=self.window)
