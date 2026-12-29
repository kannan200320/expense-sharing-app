import sqlite3
import numpy as np
from prettytable import PrettyTable

# Database setup to store transactions
conn = sqlite3.connect("expenses.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS transactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    payer TEXT,
    description TEXT,
    amount REAL,
    split_type TEXT,
    beneficiaries TEXT
)
""")
conn.commit()

friends = ["Alice", "Bob", "Carol", "David"]
expense_matrix = np.zeros((len(friends), len(friends)))  
def add_expense(payer, beneficiaries, amount, description="General Expense", split_type="equal", custom_splits=None):
    payer_idx = friends.index(payer)

    if split_type == "equal":
        share_per_person = amount / len(beneficiaries)
        for beneficiary in beneficiaries:
            beneficiary_idx = friends.index(beneficiary)
            expense_matrix[payer_idx][beneficiary_idx] += share_per_person
        beneficiary_info = ", ".join(beneficiaries)

    elif split_type == "custom":
        if custom_splits is None or sum(custom_splits.values()) != amount:
            print(f"Error: Custom splits for '{description}' do not add up to ₹{amount}!")
            return
        for beneficiary, share in custom_splits.items():
            beneficiary_idx = friends.index(beneficiary)
            expense_matrix[payer_idx][beneficiary_idx] += share
        beneficiary_info = str(custom_splits)

   
    cursor.execute("""
        INSERT INTO transactions (payer, description, amount, split_type, beneficiaries)
        VALUES (?, ?, ?, ?, ?)
    """, (payer, description, amount, split_type, beneficiary_info))
    conn.commit()


def calculate_settlements():
    total_paid = np.sum(expense_matrix, axis=1)  
    total_owed = np.sum(expense_matrix, axis=0)  
    net_balance = total_paid - total_owed 
    return net_balance

def display_settlements():
    settlements = calculate_settlements()

    table = PrettyTable()
    table.field_names = ["Friend", "Settlement"]

    for i, friend in enumerate(friends):
        if settlements[i] > 0:
            table.add_row([friend, f"Should Receive ₹{settlements[i]:.2f}"])
        elif settlements[i] < 0:
            table.add_row([friend, f"Owes ₹{-settlements[i]:.2f}"])
        else:
            table.add_row([friend, "Is Settled"])

    print("\nFinal Settlements:")
    print(table)

def suggest_payments():
    settlements = calculate_settlements()

    creditors = [(friends[i], amt) for i, amt in enumerate(settlements) if amt > 0]
    debtors = [(friends[i], -amt) for i, amt in enumerate(settlements) if amt < 0]
    transactions = []

    while debtors and creditors:
        debtor, debt_amount = debtors.pop(0)
        creditor, credit_amount = creditors.pop(0)

        payment = min(debt_amount, credit_amount)
        transactions.append((debtor, creditor, payment))

        debt_amount -= payment
        credit_amount -= payment

        if debt_amount > 0:
            debtors.insert(0, (debtor, debt_amount))
        if credit_amount > 0:
            creditors.insert(0, (creditor, credit_amount))

    print("\nSuggested Transactions:")
    if transactions:
        for debtor, creditor, amount in transactions:
            print(f"{debtor} should pay ₹{amount:.2f} to {creditor}")
    else:
        print("No transactions needed. Everyone is settled.")

def show_transaction_history():
    cursor.execute("SELECT id, payer, description, amount, split_type, beneficiaries FROM transactions")
    rows = cursor.fetchall()
    table = PrettyTable()
    table.field_names = ["ID", "Payer", "Description", "Amount", "Split Type", "Beneficiaries"]
    for row in rows:
        table.add_row([row[0], row[1], row[2], f"₹{row[3]:.2f}", row[4], row[5]])

    print("\nTransaction History:")
    print(table)

add_expense("Alice", ["Alice", "Bob", "Carol"], 1250, description="Dinner", split_type="equal")
add_expense("Bob", ["Bob", "Carol"], 800, description="Cab Ride", split_type="equal")
add_expense("Carol", ["Alice", "Bob", "Carol", "David"], 1785, description="Movie & Snacks", split_type="equal")
add_expense("David", ["Alice", "David"], 500, description="Coffee", split_type="custom", custom_splits={"Alice": 300, "David": 200})

show_transaction_history()
display_settlements()
suggest_payments()

conn.close()