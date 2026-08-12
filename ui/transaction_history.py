import tkinter as tk
from tkinter import ttk, messagebox
from utils.exceptions import BankingError

class TransactionHistory:
    def __init__(self,parent,service):
        self.window=tk.Toplevel(parent); self.window.title("Transaction History"); self.window.geometry("1000x540"); self.service=service
        outer=ttk.Frame(self.window,style="App.TFrame",padding=24); outer.pack(fill="both",expand=True); ttk.Label(outer,text="Transaction History",style="PageTitle.TLabel").pack(anchor="w")
        bar=ttk.Frame(outer,style="App.TFrame"); bar.pack(fill="x",pady=16); ttk.Label(bar,text="Transaction type").pack(side="left"); self.kind=ttk.Combobox(bar,values=("","DEPOSIT","WITHDRAWAL","TRANSFER"),width=16,state="readonly"); self.kind.pack(side="left",padx=(8,18)); ttk.Label(bar,text="Date (YYYY-MM-DD)").pack(side="left"); self.date=ttk.Entry(bar,style="Bank.TEntry",width=16); self.date.pack(side="left",padx=8); ttk.Button(bar,text="Search",style="Primary.TButton",command=self.load).pack(side="left")
        cols=("id","type","sender","recipient","amount","description","status","date"); self.tree=ttk.Treeview(outer,columns=cols,show="headings",height=16,style="Bank.Treeview")
        labels=("Transaction ID","Type","From Account","To Account","Amount","Description","Status","Date")
        for c,label,width in zip(cols,labels,(100,115,145,145,120,220,110,160)): self.tree.heading(c,text=label); self.tree.column(c,width=width,anchor="w")
        self.tree.tag_configure("failed",foreground="#b42318"); self.tree.pack(fill="both",expand=True); self.load()
    def load(self):
        try:
            self.tree.delete(*self.tree.get_children())
            for row in self.service.get_history(self.kind.get(),self.date.get()):
                status=row.get("status",""); self.tree.insert("","end",tags=("failed",) if status != "COMPLETED" else (),values=(row.get("id"),row.get("transaction_type"),row.get("sender") or "-",row.get("recipient") or "-",f"Rs. {row.get('amount')}",row.get("description"),status,row.get("created_at")))
        except BankingError as exc: messagebox.showerror("Transaction History",str(exc),parent=self.window)
