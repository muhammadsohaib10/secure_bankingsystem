from decimal import Decimal
class Account:
    def __init__(self, account_number: str, balance: Decimal, account_type: str, status: str) -> None:
        self.__account_number, self.__balance = account_number, balance
        self.account_type, self.status = account_type, status
    @property
    def account_number(self) -> str: return self.__account_number
    @property
    def balance(self) -> Decimal: return self.__balance
