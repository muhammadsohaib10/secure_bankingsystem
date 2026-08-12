import logging
import tkinter as tk
from tkinter import ttk, messagebox
from config.database import DatabaseConnection
from repositories.user_repository import UserRepository
from repositories.account_repository import AccountRepository
from repositories.transaction_repository import TransactionRepository
from security.session_manager import SessionManager
from services.auth_service import AuthService
from services.account_service import AccountService
from services.transaction_service import TransactionService
from ui.login_window import LoginWindow
from ui.register_window import RegisterWindow
from ui.dashboard import Dashboard
from ui.admin_dashboard import AdminDashboard

class BankingApplication(tk.Tk):
    def __init__(self):
        super().__init__(); self.title("Secure Banking - Educational Simulator"); self.geometry("1180x720"); self.minsize(940,620); self.configure(bg="#f4f6f8")
        self._configure_styles()
        db=DatabaseConnection(); session=SessionManager(); tx=TransactionRepository(db); accounts=AccountRepository(db); users=UserRepository(db)
        self.auth=AuthService(db,users,accounts,tx,session); self.account_service=AccountService(db,accounts,tx,session); self.transaction_service=TransactionService(db,accounts,tx,session,users); self._frame=None; self.show_login()
    def show(self,frame):
        if self._frame: self._frame.destroy()
        self._frame=frame; self._frame.pack(fill="both",expand=True)
    def show_login(self): self.show(LoginWindow(self,self.auth,self.after_login,self.show_register))
    def show_register(self): self.show(RegisterWindow(self,self.auth,self.show_login,self.show_login))
    def after_login(self):
        user=self.auth._session.current_user()
        self.show(AdminDashboard(self,self.transaction_service,self.logout) if user.role=="ADMIN" else Dashboard(self,self.account_service,self.auth,self.transaction_service,self.logout))
    def logout(self):
        try: self.auth.logout()
        except Exception:
            logging.exception("Logout audit operation failed")
            messagebox.showwarning("Logout","You were signed out, but the logout audit record could not be saved.",parent=self)
        self.show_login()
    def _configure_styles(self):
        style=ttk.Style(self); style.theme_use("clam")
        style.configure("App.TFrame",background="#f4f6f8"); style.configure("Header.TFrame",background="#102a43"); style.configure("Sidebar.TFrame",background="#173b5f",width=190)
        style.configure("LoginCard.TFrame",background="#ffffff"); style.configure("Card.TFrame",background="#ffffff"); style.configure("TLabel",font=("Segoe UI",10),background="#f4f6f8",foreground="#243b53")
        style.configure("Header.TLabel",background="#102a43",foreground="#e8f1f8"); style.configure("Brand.TLabel",background="#102a43",foreground="#ffffff",font=("Segoe UI",14,"bold")); style.configure("BrandMark.TLabel",background="#d9e2ec",foreground="#102a43",font=("Segoe UI",11,"bold"),padding=6)
        style.configure("PageTitle.TLabel",font=("Segoe UI",22,"bold"),foreground="#102a43"); style.configure("Section.TLabel",font=("Segoe UI",13,"bold"),background="#ffffff",foreground="#102a43"); style.configure("Muted.TLabel",foreground="#627d98"); style.configure("CardLabel.TLabel",background="#ffffff",foreground="#627d98",font=("Segoe UI",9,"bold")); style.configure("CardValue.TLabel",background="#ffffff",foreground="#102a43",font=("Segoe UI",15,"bold"))
        style.configure("LoginMark.TLabel",background="#102a43",foreground="#ffffff",font=("Segoe UI",18,"bold"),padding=12); style.configure("LoginTitle.TLabel",background="#ffffff",foreground="#102a43",font=("Segoe UI",20,"bold"))
        style.configure("Primary.TButton",font=("Segoe UI",10,"bold"),background="#147d92",foreground="#ffffff",padding=(14,9)); style.map("Primary.TButton",background=[("active","#0f6374")])
        style.configure("Action.TButton",padding=(13,9)); style.configure("Nav.TButton",background="#173b5f",foreground="#e8f1f8",anchor="w",padding=(12,10)); style.map("Nav.TButton",background=[("active","#24567c")]); style.configure("Header.TButton",background="#102a43",foreground="#ffffff"); style.configure("Link.TButton",background="#ffffff",foreground="#147d92",padding=3)
        style.configure("Bank.TEntry",padding=8,fieldbackground="#ffffff"); style.configure("Bank.TCombobox",padding=7); style.configure("Bank.Treeview",rowheight=32,background="#ffffff",fieldbackground="#ffffff",foreground="#243b53"); style.configure("Bank.Treeview.Heading",font=("Segoe UI",9,"bold"),background="#d9e2ec",foreground="#243b53")

if __name__ == "__main__":
    logging.basicConfig(filename="secure_banking.log", level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    try: BankingApplication().mainloop()
    except Exception:
        logging.exception("Application startup failed")
        messagebox.showerror("Secure Banking","The application could not start. Check database configuration and secure_banking.log.")
