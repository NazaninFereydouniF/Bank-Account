class BankAccount:
    Account_Type = 'Standard'
    Prefix = 'STD'
    Daily_Withdraw_Limit = Decimal('1000.00')
    Max_PIN_Attemp = 3
    Account_Counter = itertools.count(1001)
    TX_Counter = itertools.count(1)

    #Create a bank account to collect information about owners and their balance amount
    def __init__(self, owner, balance  = 0, pin = None, Currency = 'USD'):
        owner = str(owner).strip()
        if not owner:
            raise ValueError('Owner name cannot be empty.')
        opening = to_money(balance)
        if opening < 0:
            raise Invalid_Amount('Opening balance cannot be negative.')

        self.owner = owner
        self.currency = currency
        self.account_number = f"{self.Prefix} - {next(BankAccount).Account_Counter}"
        self.status = Account_Status.Active
        self.created_at = datetime.now()

        self._balance = Decimal('0.00')
        self._transactions : list[Transaction] = []
        self._pin_hash = None
        self._failed_pins = 0
        if pin is not None:
            self._pin_hash = self._hash_pin(pin)

        if opening > 0:
            self._credit(opening, Transaction_Type.Deposit, 'Opening Deposit')
    
#Show information of each account belong to every owner
    def __str__(self):
        return f"Account Owner: {self.owner} \nAccount Balance: {self.balance}"

#Check every amount of deposition
    def deposit(self, dp_amt):
        self.balance += dp_amt
        print(f'Deposit Accepted. \nAmount of current deposit: {dp_amt} \nCurrent Account Balance: {self.balance}')

#check every withdrawal
#considering the account balance to allow withdraw
    def withdraw(self, wd_amt):
        if self.balance >= wd_amt:
            self.balance -= wd_amt
            print(f'Withdrawal Accepted. \nAmount of current withdraw: {wd_amt} \nCurrent Account Balance: {self.balance}')
        else:
            print('Funding is Unavailable!')

#Base class for every possible error by the banking system
class Bank_Error(Exception):
    pass

# Input negative number as error
class Invalid_Amount(Bank_Error):
    pass

#Not enough money for requested operation
class Insufficient_Fund(Bank_Error):
    pass

#Frozen or Closed bank account does not allow doing specific operations
class Status_Error(Bank_Error):
    pass

#Exceeding the daily withdrawal limit
class Daily_Limit(Bank_Error):
    pass

#Exceeding the monthly withdrawal limit (for saving acount)
class Monthly_Limit(Bank_Error):
    pass

#Wrong PIN
class PIN_Error(Bank_Error):
    pass

#Not exist bank acount number
class Not_Found(Bank_Error):
    pass

from decimal import Decimal, ROUND_HALF_UP, InvalidOperation
decimal = Decimal('0.1')

#Converting number or string to a Decimal rounded number
def to_money(value) -> Decimal:
    try:
        return Decimal(str(value)).quantize(decimal, rounding= ROUND_HALF_UP)
    except (InvalidOperation, ValueError):
        raise Invalid_Amount(f"{value} is not a valid amount.")

 from enum import Enum

class Transaction_Type(Enum):
    Deposit = 'Deposit'
    Withdrawal = 'Withdrawal'
    Transfer_In = 'Transfer In'
    Transfer_Out = 'Transfer Out'
    Interest = 'Interest'
    Fee = 'Fee'

class Account_Status(Enum):
    Active = 'Active'
    Frozen = 'Frozen'
    Closed = 'Closed'

Credit_Types = {Transaction_Type.Deposit, Transaction_Type.Transfer_In, Transaction_Type.Interest}
Limited_Debit_Types = {Transaction_Type.Withdrawal, Transaction_Type.Transfer_Out}

from datetime import date, datetime
from dataclasses import dataclass

#Immutable record in the history
@dataclass(frozen= True)
class Transaction:
    tx_id: int
    tx_type: Transaction_Type
    amount: Decimal
    balance_after: Decimal
    time_stamp: datetime
    description: str = ''

    @property
    def signed_amount(self) -> Decimal:
        return self.amount if self.tx_type in Credit_Types else self.amount

    def to_dictionary(self) -> dict:
        return {'tx_id': self.tx_id,
                'type': self.tx_type.value,
                'amount': str(self.amount),
                'balance_after': str(self.balance_after),
                'time_stamp': self.time_stamp.isoformat(timespec= 'seconds'),
                'description': self.description}

    def __str__(self) -> str:
        return (f"{self.tx_id: 05d} | {self.time_stamp: %Y-%m-%d %H:%M:%S} | ",
                f"{self.tx_type.value: <12} | {self.signed_amount: >+11, 0.2f} | "
                f"{self.balance_after: >11, 0.2f} | {self.description}")

 
