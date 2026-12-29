Expense sharing application that helps friends split bills equally or with custom amounts, stores transaction history in an SQLite database, and suggests minimal settlement transactions.

Features

  - Equal & custom splits: Divide bills equally among friends, or enter a different amount for each person.
  - Expense descriptions: Add a short note for each bill (like Dinner, Cab Ride, Movie & Snacks, or Coffee) so everyone knows what it was for.
  - Transaction History: Save every bill inside a local database expenses.db and view the full list in a neat table.
  -  Final settlements and suggestions: Automatically calculate how much each friend gets back or owes, and show who should pay whom.

Dependencies
 (Python 3.x)
- numpy — for matrix-based expense and balance calculations
- prettytable — for displaying transaction history and settlements in clean tables
- sqlite3 — built into Python for local database storage

 Setup
- Install libraries: pip install numpy prettytable
- Run the code: python expense_splitter.py