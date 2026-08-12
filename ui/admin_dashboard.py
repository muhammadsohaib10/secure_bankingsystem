import logging
from tkinter import ttk, messagebox
from utils.exceptions import BankingError

class AdminDashboard(ttk.Frame):
    """Separate administration workspace with service-layer authorization."""
    def __init__(self,parent,service,on_logout):
        super().__init__(parent,style="App.TFrame"); self.service,self.on_logout=service,on_logout
        header=ttk.Frame(self,style="Header.TFrame",padding=(24,14)); header.pack(fill="x"); ttk.Label(header,text="SB",style="BrandMark.TLabel").pack(side="left"); ttk.Label(header,text="SECURE BANKING | ADMINISTRATION",style="Brand.TLabel").pack(side="left",padx=10); ttk.Button(header,text="Logout",style="Header.TButton",command=on_logout).pack(side="right")
        outer=ttk.Frame(self,style="App.TFrame",padding=28); outer.pack(fill="both",expand=True); ttk.Label(outer,text="Administration",style="PageTitle.TLabel").pack(anchor="w"); ttk.Label(outer,text="Review customers, account controls, and security activity.",style="Muted.TLabel").pack(anchor="w",pady=(4,18))
        self.cards=ttk.Frame(outer,style="App.TFrame"); self.cards.pack(fill="x"); self.bar=ttk.Frame(outer,style="App.TFrame"); self.bar.pack(fill="x",pady=18); self.search=ttk.Entry(self.bar,style="Bank.TEntry",width=24); self.search.pack(side="right")
        for text,cmd in (("Customers",self.customers),("Accounts",lambda:self.load("accounts")),("Transactions",lambda:self.load("transactions")),("Audit Logs",lambda:self.load("audit")),("Login Attempts",lambda:self.load("failed"))): ttk.Button(self.bar,text=text,command=cmd).pack(side="left",padx=(0,6))
        self.tree=ttk.Treeview(outer,show="headings",style="Bank.Treeview"); self.tree.pack(fill="both",expand=True); actions=ttk.Frame(outer,style="App.TFrame"); actions.pack(fill="x",pady=12); ttk.Button(actions,text="Block Selected Account",command=lambda:self.status("BLOCKED")).pack(side="left"); ttk.Button(actions,text="Unblock Selected Account",command=lambda:self.status("ACTIVE")).pack(side="left",padx=7); ttk.Button(actions,text="View Selected Customer",command=self.view_customer).pack(side="right")
        self.mode="accounts"; self.load("accounts")
    def _set_rows(self, rows):
        self.tree.delete(*self.tree.get_children()); cols=list(rows[0].keys()) if rows else ("records",); self.tree["columns"]=cols
        for c in cols: self.tree.heading(c,text=c.replace("_"," ").title()); self.tree.column(c,width=135,anchor="w")
        for row in rows: self.tree.insert("","end",values=[row.get(c,"") for c in cols])
    def _overview(self):
        try:
            accounts=self.service.admin_data("accounts"); customers=self.service.search_customers(""); transactions=self.service.admin_data("transactions")
            for child in self.cards.winfo_children(): child.destroy()
            values=(("Total Customers",len(customers)),("Total Accounts",len(accounts)),("Active Accounts",sum(a.get("status")=="ACTIVE" for a in accounts)),("Blocked Accounts",sum(a.get("status")=="BLOCKED" for a in accounts)),("Transactions",len(transactions)))
            for index,(label,value) in enumerate(values):
                self.cards.columnconfigure(index,weight=1); card=ttk.Frame(self.cards,style="Card.TFrame",padding=14); card.grid(row=0,column=index,sticky="nsew",padx=(0 if index==0 else 8,0)); ttk.Label(card,text=label.upper(),style="CardLabel.TLabel").pack(anchor="w"); ttk.Label(card,text=str(value),style="CardValue.TLabel").pack(anchor="w",pady=(8,0))
        except BankingError:
            logging.exception("Unable to load administrator overview")
    def load(self,mode):
        try: self.mode=mode; self._overview(); self._set_rows(self.service.admin_data(mode))
        except BankingError as exc: messagebox.showerror("Administration",str(exc),parent=self)
    def customers(self):
        try: self.mode="customers"; self._overview(); self._set_rows(self.service.search_customers(self.search.get()))
        except BankingError as exc: messagebox.showerror("Administration",str(exc),parent=self)
    def status(self,status):
        selection=self.tree.selection()
        if not selection or self.mode!="accounts": return messagebox.showwarning("Accounts","Select an account in the Accounts view.",parent=self)
        try: self.service.admin_set_account_status(int(self.tree.item(selection[0],"values")[0]),status); self.load("accounts")
        except (BankingError,ValueError) as exc: messagebox.showerror("Accounts",str(exc),parent=self)
    def view_customer(self):
        selection=self.tree.selection()
        if not selection or self.mode!="customers": return messagebox.showwarning("Customers","Select a customer in the Customers view.",parent=self)
        values=self.tree.item(selection[0],"values"); messagebox.showinfo("Customer", "\n".join(str(v) for v in values),parent=self)
