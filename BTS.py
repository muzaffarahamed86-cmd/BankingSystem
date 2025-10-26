import csv
import json
from datetime import datetime

# === Class Definitions ===

class Account:
    """Represents a single bank account."""
    def __init__(self, acc_no, name, initial_deposit):
        self.acc_no = acc_no
        self.name = name
        self.balance = initial_deposit
        self.transactions = []
        self.add_transaction("Deposit", initial_deposit)

    def add_transaction(self, txn_type, amount):
        date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.transactions.append({
            "date": date,
            "type": txn_type,
            "amount": amount,
            "balance": self.balance
        })

    def deposit(self, amount):
        if amount <= 0:
            print("❌ Amount must be positive.")
            return
        self.balance += amount
        self.add_transaction("Deposit", amount)
        print(f"✅ ₹{amount} deposited successfully.")

    def withdraw(self, amount):
        if amount <= 0:
            print("❌ Amount must be positive.")
            return
        if amount > self.balance:
            print("❌ Insufficient funds.")
        else:
            self.balance -= amount
            self.add_transaction("Withdraw", amount)
            print(f"✅ ₹{amount} withdrawn successfully.")

    def display_balance(self):
        print(f"💰 Current Balance for {self.name} (AC{self.acc_no}): ₹{self.balance}")

    def view_transactions(self):
        print(f"\nTransaction History for Account: AC{self.acc_no}")
        print("-" * 60)
        print(f"{'Date':<20} | {'Type':<10} | {'Amount':<10} | {'Balance':<10}")
        print("-" * 60)
        for txn in self.transactions:
            print(f"{txn['date']:<20} | {txn['type']:<10} | {txn['amount']:<10} | {txn['balance']:<10}")
        print("-" * 60)
        print(f"Current Balance: ₹{self.balance}\n")

    def download_statement(self, file_type="txt"):
        filename = f"BankStatement_{self.acc_no}.{file_type}"
        if file_type == "txt":
            with open(filename, "w") as file:
                file.write(f"Bank Statement for {self.name} (AC{self.acc_no})\n")
                file.write("-" * 60 + "\n")
                for txn in self.transactions:
                    file.write(f"{txn['date']} | {txn['type']} | ₹{txn['amount']} | Bal: ₹{txn['balance']}\n")
                file.write("-" * 60 + f"\nFinal Balance: ₹{self.balance}\n")
        elif file_type == "csv":
            with open(filename, "w", newline="") as file:
                writer = csv.DictWriter(file, fieldnames=["date", "type", "amount", "balance"])
                writer.writeheader()
                writer.writerows(self.transactions)
        print(f"📄 Statement downloaded successfully as '{filename}'.")


# === Persistence Functions ===

DATA_FILE = "bank_data.json"

def save_data(accounts):
    data = {}
    for acc_no, acc in accounts.items():
        data[acc_no] = {
            "name": acc.name,
            "balance": acc.balance,
            "transactions": acc.transactions
        }
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)

def load_data():
    accounts = {}
    try:
        with open(DATA_FILE, "r") as f:
            data = json.load(f)
            for acc_no_str, acc_data in data.items():
                acc_no = int(acc_no_str)
                acc = Account(acc_no, acc_data["name"], 0)  # temporary 0, we'll restore balance
                acc.balance = acc_data["balance"]
                acc.transactions = acc_data["transactions"]
                accounts[acc_no] = acc
    except FileNotFoundError:
        pass
    return accounts


# === Banking System ===

class BankingSystem:
    """Handles multiple accounts and core operations."""
    MIN_INITIAL_DEPOSIT = 5000  # Minimum required deposit

    def __init__(self):
        self.accounts = load_data()  # load saved accounts
        self.next_acc_no = max(self.accounts.keys(), default=2030)

    def create_account(self):
        name = input("Enter Account Holder Name: ").strip()
        while True:
            try:
                initial = float(input(f"Enter Initial Deposit (Minimum ₹{self.MIN_INITIAL_DEPOSIT}): "))
                if initial < self.MIN_INITIAL_DEPOSIT:
                    print(f"❌ Initial deposit must be at least ₹{self.MIN_INITIAL_DEPOSIT}. Please deposit at least ₹{self.MIN_INITIAL_DEPOSIT}.")
                    continue
                break
            except ValueError:
                print("❌ Please enter a valid numeric amount.")

        self.next_acc_no += 1
        acc_no = self.next_acc_no
        new_acc = Account(acc_no, name, initial)
        self.accounts[acc_no] = new_acc
        save_data(self.accounts)  # save after creating account

        print("\n✅ Account created successfully!")
        print(f"Account Number: AC{acc_no}\n{'-' * 50}")

    def _parse_acc_input(self, raw):
        """Accepts inputs like '2031', 'AC2031', 'ac2031', 'AC-2031', 'AC 2031'"""
        if not raw:
            return None
        s = raw.strip()
        if s.lower().startswith("ac"):
            s = s[2:].lstrip(" -")
        try:
            return int(s)
        except ValueError:
            return None

    def get_account(self):
        raw = input("Enter Account Number (e.g., AC2031 or 2031): ").strip()
        acc_no = self._parse_acc_input(raw)
        if acc_no is None:
            print("❌ Invalid account number format.")
            return None
        if acc_no in self.accounts:
            return self.accounts[acc_no]
        else:
            print("❌ Account not found.")
            return None

    def view_all_accounts(self):
        if not self.accounts:
            print("⚠️ No accounts found.")
            return
        print("\n===== All Bank Accounts =====")
        print(f"{'Acc Number':<12} | {'Holder Name':<20} | {'Balance':<10}")
        print("-" * 50)
        for acc_no, acc in self.accounts.items():
            print(f"AC{acc_no:<10} | {acc.name:<20} | ₹{acc.balance:<10}")
        print("-" * 50)

    def run(self):
        while True:
            print("\n===== Intelligent Banking Transaction Simulator =====")
            print("1. Create New Account")
            print("2. Deposit Money")
            print("3. Withdraw Money")
            print("4. Check Balance")
            print("5. View Transaction History")
            print("6. Download Bank Statement")
            print("7. Exit")
            print("8. View All Accounts")
            print("=====================================================")

            choice = input("Enter your choice: ").strip()

            if choice == "1":
                self.create_account()
            elif choice == "2":
                acc = self.get_account()
                if acc:
                    try:
                        amount = float(input("Enter amount to deposit: "))
                        acc.deposit(amount)
                        save_data(self.accounts)  # save after deposit
                    except ValueError:
                        print("❌ Invalid amount.")
            elif choice == "3":
                acc = self.get_account()
                if acc:
                    try:
                        amount = float(input("Enter amount to withdraw: "))
                        acc.withdraw(amount)
                        save_data(self.accounts)  # save after withdrawal
                    except ValueError:
                        print("❌ Invalid amount.")
            elif choice == "4":
                acc = self.get_account()
                if acc:
                    acc.display_balance()
            elif choice == "5":
                acc = self.get_account()
                if acc:
                    acc.view_transactions()
            elif choice == "6":
                acc = self.get_account()
                if acc:
                    file_type = input("Enter file type (txt/csv): ").strip().lower()
                    if file_type not in ["txt", "csv"]:
                        print("❌ Invalid file type.")
                    else:
                        acc.download_statement(file_type)
            elif choice == "7":
                print("👋 Thank you for using the Banking Simulator!")
                break
            elif choice == "8":
                self.view_all_accounts()
            else:
                print("❌ Invalid choice. Please try again.")


# === Main Program Entry ===
if __name__ == "__main__":
    bank = BankingSystem()
    bank.run()
