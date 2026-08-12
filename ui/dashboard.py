"""Customer banking shell and authenticated customer views."""
from __future__ import annotations
import tkinter as tk
from decimal import Decimal
from tkinter import ttk, messagebox

from ui.transaction_history import TransactionHistory
from ui.transfer_window import TransferWindow
from utils.exceptions import BankingError


class Dashboard(ttk.Frame):
    """Professional customer dashboard; every navigation item opens a working view."""
    def __init__(self, parent, accounts, auth, transactions, on_logout):
        super().__init__(parent, style="App.TFrame")
        self.accounts, self.auth, self.transactions, self.on_logout = accounts, auth, transactions, on_logout
        self._build_shell()
        self.show_dashboard()

    def _build_shell(self):
        header = ttk.Frame(self, style="Header.TFrame", padding=(24, 14)); header.pack(fill="x")
        ttk.Label(header, text="SB", style="BrandMark.TLabel").pack(side="left")
        ttk.Label(header, text="SECURE BANKING", style="Brand.TLabel").pack(side="left", padx=10)
        self.user_label = ttk.Label(header, style="Header.TLabel"); self.user_label.pack(side="right", padx=(12, 0))
        ttk.Button(header, text="Logout", style="Header.TButton", command=self.on_logout).pack(side="right")
        body = ttk.Frame(self, style="App.TFrame"); body.pack(fill="both", expand=True)
        sidebar = ttk.Frame(body, style="Sidebar.TFrame", padding=(14, 20)); sidebar.pack(side="left", fill="y")
        self.content = ttk.Frame(body, style="App.TFrame", padding=30); self.content.pack(side="left", fill="both", expand=True)
        for label, callback in (
            ("Dashboard", self.show_dashboard), ("My Account", self.show_account),
            ("Create Account", self.show_create_account), ("Deposit", lambda: self.show_money_form("Deposit")),
            ("Withdraw", lambda: self.show_money_form("Withdraw")), ("Transfer", self.show_transfer),
            ("Transactions", self.show_history), ("Change Password", self.show_change_password),
        ):
            ttk.Button(sidebar, text=label, style="Nav.TButton", command=callback).pack(fill="x", pady=3)
        ttk.Separator(sidebar).pack(fill="x", pady=12)
        ttk.Button(sidebar, text="Logout", style="Nav.TButton", command=self.on_logout).pack(fill="x")

    def _clear(self):
        for child in self.content.winfo_children(): child.destroy()

    def _current(self):
        user = self.auth._session.current_user()
        account = self.accounts.account_for_current_user()
        self.user_label.config(text=user.full_name)
        return user, account

    @staticmethod
    def _money(value): return f"Rs. {Decimal(str(value)):,.2f}"

    def _heading(self, title, subtitle=""):
        ttk.Label(self.content, text=title, style="PageTitle.TLabel").pack(anchor="w")
        if subtitle: ttk.Label(self.content, text=subtitle, style="Muted.TLabel").pack(anchor="w", pady=(4, 22))

    def _card(self, parent, label, value, column):
        card = ttk.Frame(parent, style="Card.TFrame", padding=18); card.grid(row=0, column=column, sticky="nsew", padx=(0 if column == 0 else 12, 0))
        ttk.Label(card, text=label.upper(), style="CardLabel.TLabel").pack(anchor="w")
        ttk.Label(card, text=value, style="CardValue.TLabel").pack(anchor="w", pady=(10, 0))

    def show_dashboard(self):
        self._clear()
        try:
            user, account = self._current()
            self._heading(f"Welcome back, {user.full_name.split()[0]}", "Manage your accounts and recent activity.")
            cards = ttk.Frame(self.content, style="App.TFrame"); cards.pack(fill="x")
            for i in range(4): cards.columnconfigure(i, weight=1)
            self._card(cards, "Available balance", self._money(account["balance"]), 0)
            self._card(cards, "Account number", account["account_number"], 1)
            self._card(cards, "Account type", account["account_type"].title(), 2)
            self._card(cards, "Status", account["status"].title(), 3)
            actions = ttk.Frame(self.content, style="App.TFrame"); actions.pack(fill="x", pady=24)
            for text, command in (("+ Deposit", lambda: self.show_money_form("Deposit")), ("- Withdraw", lambda: self.show_money_form("Withdraw")), ("Transfer", self.show_transfer), ("Transactions", self.show_history)):
                ttk.Button(actions, text=text, style="Action.TButton", command=command).pack(side="left", padx=(0, 9))
            ttk.Label(self.content, text="Recent transactions", style="Section.TLabel").pack(anchor="w", pady=(5, 8))
            tree = ttk.Treeview(self.content, columns=("type", "amount", "description", "date"), show="headings", height=7, style="Bank.Treeview")
            for key, label, width in (("type", "Type", 130), ("amount", "Amount", 130), ("description", "Description", 330), ("date", "Date", 180)):
                tree.heading(key, text=label); tree.column(key, width=width, anchor="w")
            for row in self.transactions.get_history()[:7]:
                amount = self._money(row["amount"])
                if row["transaction_type"] in ("WITHDRAWAL", "TRANSFER") and row.get("sender_account_id") == account["id"]: amount = "-" + amount
                else: amount = "+" + amount
                tree.insert("", "end", values=(row["transaction_type"].title(), amount, row.get("description", ""), row.get("created_at", "")))
            tree.pack(fill="both", expand=True)
        except BankingError as exc: self._friendly_error("Dashboard", exc)

    def show_account(self):
        self._clear()
        try:
            user, account = self._current(); self._heading("My Account", "Your customer and primary account information.")
            for title, rows in (("Customer Information", (("Full name", user.full_name), ("Email", self.auth._users.find_by_id(user.user_id)["email"]), ("Customer ID", str(user.user_id)))), ("Account Information", (("Account number", account["account_number"]), ("Account type", account["account_type"].title()), ("Balance", self._money(account["balance"])), ("Status", account["status"].title()), ("Created date", account.get("created_at", "Not available"))))):
                box=ttk.Frame(self.content, style="Card.TFrame", padding=20); box.pack(fill="x", pady=(0, 14)); ttk.Label(box,text=title,style="Section.TLabel").pack(anchor="w",pady=(0,10))
                for label,value in rows:
                    line=ttk.Frame(box,style="Card.TFrame"); line.pack(fill="x",pady=3); ttk.Label(line,text=label,style="Muted.TLabel").pack(side="left"); ttk.Label(line,text=str(value)).pack(side="right")
        except BankingError as exc: self._friendly_error("My Account", exc)

    def show_create_account(self):
        self._clear(); self._heading("Create New Account", "Your account number will be generated automatically.")
        form = ttk.Frame(self.content, style="Card.TFrame", padding=26); form.pack(fill="x", anchor="nw")
        ttk.Label(form, text="Account type").pack(anchor="w"); kind = ttk.Combobox(form, values=("SAVINGS", "CURRENT"), state="readonly", style="Bank.TCombobox"); kind.set("SAVINGS"); kind.pack(fill="x", pady=(5, 15))
        ttk.Label(form, text="Initial deposit").pack(anchor="w"); amount = ttk.Entry(form, style="Bank.TEntry"); amount.insert(0,"0"); amount.pack(fill="x", pady=(5, 5)); ttk.Label(form,text="Enter 0 to open without an initial deposit.",style="Muted.TLabel").pack(anchor="w")
        buttons=ttk.Frame(form,style="Card.TFrame"); buttons.pack(fill="x",pady=(22,0))
        def create():
            try:
                result=self.accounts.create_account(kind.get(),amount.get())
                messagebox.showinfo("Account Created Successfully", f"Account Number: {result['account_number']}\nAccount Type: {result['account_type'].title()}\nInitial Balance: {self._money(result['balance'])}", parent=self)
                self.show_dashboard()
            except BankingError as exc: self._friendly_error("Create Account", exc)
        ttk.Button(buttons,text="Create Account",style="Primary.TButton",command=create).pack(side="left"); ttk.Button(buttons,text="Cancel",command=self.show_dashboard).pack(side="left",padx=8)

    def show_money_form(self, operation):
        self._clear()
        try: _, account=self._current()
        except BankingError as exc: return self._friendly_error(operation,exc)
        self._heading(f"{operation} Money", f"Available balance: {self._money(account['balance'])}")
        form=ttk.Frame(self.content,style="Card.TFrame",padding=26); form.pack(fill="x",anchor="nw")
        ttk.Label(form,text="Amount").pack(anchor="w"); amount=ttk.Entry(form,style="Bank.TEntry"); amount.pack(fill="x",pady=(5,15)); ttk.Label(form,text="Description").pack(anchor="w"); desc=ttk.Entry(form,style="Bank.TEntry"); desc.pack(fill="x",pady=(5,20))
        def submit():
            try:
                (self.accounts.deposit if operation=="Deposit" else self.accounts.withdraw)(amount.get(),desc.get())
                messagebox.showinfo(operation, f"{operation} completed successfully.",parent=self); self.show_dashboard()
            except BankingError as exc: self._friendly_error(operation,exc)
        ttk.Button(form,text=f"{operation} Money",style="Primary.TButton",command=submit).pack(anchor="w")

    def show_transfer(self): TransferWindow(self, self.transactions, self.show_dashboard, self.accounts.account_for_current_user())
    def show_history(self): TransactionHistory(self, self.transactions)

    def show_change_password(self):
        self._clear(); self._heading("Change Password", "Use a password with 8+ characters, uppercase, lowercase, and a number.")
        form=ttk.Frame(self.content,style="Card.TFrame",padding=26); form.pack(fill="x",anchor="nw"); entries=[]
        for label in ("Current password", "New password", "Confirm new password"):
            ttk.Label(form,text=label).pack(anchor="w"); entry=ttk.Entry(form,show="*",style="Bank.TEntry"); entry.pack(fill="x",pady=(5,13)); entries.append(entry)
        def submit():
            try: self.auth.change_password(*(e.get() for e in entries)); messagebox.showinfo("Password", "Password changed successfully.",parent=self); self.show_dashboard()
            except BankingError as exc: self._friendly_error("Change Password",exc)
        ttk.Button(form,text="Update Password",style="Primary.TButton",command=submit).pack(anchor="w")

    def _friendly_error(self, title, exc): messagebox.showerror(title, str(exc), parent=self)
