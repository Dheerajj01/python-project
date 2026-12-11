import csv

import os

from datetime import datetime

 

DATA_FILE = "expenses.csv"

BUDGET_FILE = "budget.txt"

CATEGORIES = ("Food", "Travel", "Books", "Entertainment", "Rent", "Other")

FIELDS = ["date", "category", "amount", "note"]

 

 

# ---------------------------------------------------------------- file I/O

def load_expenses():

   """Read all expenses from the CSV file and return a list of dicts."""

   expenses = []

   if not os.path.exists(DATA_FILE):

       return expenses

   try:

       with open(DATA_FILE, newline="") as f:

           for row in csv.DictReader(f):

               row["amount"] = float(row["amount"])

               expenses.append(row)

   except (OSError, ValueError, KeyError):

       print("Warning: data file was unreadable. Starting with an empty list.")

       return []

   return expenses

 

 

def save_expenses(expenses):

   """Write the list of expense dicts back to the CSV file."""

   with open(DATA_FILE, "w", newline="") as f:

       writer = csv.DictWriter(f, fieldnames=FIELDS)

       writer.writeheader()

       writer.writerows(expenses)

 

 

def load_budget():

   """Return the saved monthly budget (0 if none has been set)."""

   try:

       with open(BUDGET_FILE) as f:

           return float(f.read().strip())

   except (OSError, ValueError):

       return 0.0

 

 

def save_budget(amount):

   with open(BUDGET_FILE, "w") as f:

       f.write(str(amount))

 

 

# --------------------------------------------------------- input helpers

def read_amount(prompt):

   """Keep asking until the user enters a positive number."""

   while True:

       try:

           value = float(input(prompt))

           if value <= 0:

               print("  Amount must be greater than zero.")

               continue

           return value

       except ValueError:

           print("  Invalid number. Please try again.")

 

 

def read_date(prompt):

   """Ask for a date (YYYY-MM-DD). Blank input means today."""

   while True:

       text = input(prompt).strip()

       if text == "":

           return datetime.now().strftime("%Y-%m-%d")

       try:

           datetime.strptime(text, "%Y-%m-%d")

           return text

       except ValueError:

           print("  Use the format YYYY-MM-DD (e.g. 2026-12-05).")

 

 

def choose_category():

   print("  Categories:")

   for i, name in enumerate(CATEGORIES, start=1):

       print(f"   {i}. {name}")

   while True:

       choice = input("  Choose category number: ").strip()

       if choice.isdigit() and 1 <= int(choice) <= len(CATEGORIES):

           return CATEGORIES[int(choice) - 1]

       print("  Please pick a number from the list.")

 

 

# ------------------------------------------------------------- core logic

def monthly_total(expenses, month):

   """Total spent in a month given as 'YYYY-MM'."""

   return sum(e["amount"] for e in expenses if e["date"].startswith(month))

 

 

def category_totals(expenses, month=None):

   """Return a dictionary {category: total amount}."""

   totals = {}

   for e in expenses:

       if month and not e["date"].startswith(month):

           continue

       totals[e["category"]] = totals.get(e["category"], 0) + e["amount"]

   return totals

 

 

def budget_status(spent, budget):

   """Return (percent_used, message) as a tuple."""

   if budget <= 0:

       return 0.0, "No budget set."

   percent = spent / budget * 100

   if percent >= 100:

       msg = "ALERT: You have exceeded your budget!"

   elif percent >= 80:

       msg = "WARNING: You have used over 80% of your budget."

   else:

       msg = "You are within your budget."

   return percent, msg

 

 

# ---------------------------------------------------------------- actions

def add_expense(expenses):

   print("\n--- Add Expense ---")

   date = read_date("Date (YYYY-MM-DD, Enter for today): ")

   category = choose_category()

   amount = read_amount("Amount (Rs): ")

   note = input("Note (optional): ").strip().title()

   expenses.append({"date": date, "category": category,

                    "amount": amount, "note": note})

   save_expenses(expenses)

   print("Expense added and saved.")

 

   month = date[:7]

   percent, msg = budget_status(monthly_total(expenses, month), load_budget())

   if percent >= 80:

       print(f"  {msg} ({percent:.1f}% used for {month})")

 

 

def view_expenses(expenses):

   print("\n--- All Expenses ---")

   if not expenses:

       print("No expenses recorded yet.")

       return

   print(f"{'No':<4}{'Date':<12}{'Category':<15}{'Amount':>10}  Note")

   print("-" * 55)

   for i, e in enumerate(sorted(expenses, key=lambda x: x["date"]), start=1):

       print(f"{i:<4}{e['date']:<12}{e['category']:<15}"

             f"{e['amount']:>10.2f}  {e['note']}")

   print("-" * 55)

   print(f"{'Total':<31}{sum(e['amount'] for e in expenses):>10.2f}")

 

 

def monthly_report(expenses):

   print("\n--- Monthly Report ---")

   month = input("Month (YYYY-MM, Enter for current): ").strip()

   if month == "":

       month = datetime.now().strftime("%Y-%m")

   totals = category_totals(expenses, month)

   if not totals:

       print(f"No expenses found for {month}.")

       return

   spent = sum(totals.values())

   print(f"\nReport for {month}")

   for cat, amt in sorted(totals.items(), key=lambda x: x[1], reverse=True):

       bar = "#" * int(amt / spent * 30)

       print(f"  {cat:<15}{amt:>9.2f}  {bar}")

   print(f"  {'TOTAL':<15}{spent:>9.2f}")

   budget = load_budget()

   percent, msg = budget_status(spent, budget)

   if budget > 0:

       print(f"\n  Budget: Rs {budget:.2f} | Used: {percent:.1f}%")

   print(f"  {msg}")

 

 

def search_expenses(expenses):

   print("\n--- Search ---")

   word = input("Search note/category for: ").strip().lower()

   found = [e for e in expenses

            if word in e["note"].lower() or word in e["category"].lower()]

   if not found:

       print("No matching expenses.")

       return

   for e in found:

       print(f"  {e['date']}  {e['category']:<14}Rs {e['amount']:.2f}  {e['note']}")

   print(f"  {len(found)} match(es), total Rs {sum(e['amount'] for e in found):.2f}")

 

 

def delete_expense(expenses):

   print("\n--- Delete Expense ---")

   view_expenses(expenses)

   if not expenses:

       return

   ordered = sorted(expenses, key=lambda x: x["date"])

   try:

       n = int(input("Enter the No. to delete: "))

       if n < 1:

           raise IndexError

       removed = ordered[n - 1]

   except (ValueError, IndexError):

       print("Invalid number. Nothing deleted.")

       return

   expenses.remove(removed)

   save_expenses(expenses)

   print(f"Deleted: {removed['date']} {removed['category']} Rs {removed['amount']:.2f}")

 

 

def set_budget():

   print("\n--- Set Monthly Budget ---")

   amount = read_amount("Monthly budget (Rs): ")

   save_budget(amount)

   print(f"Budget set to Rs {amount:.2f}.")

 

 

# ------------------------------------------------------------------- main

def main():

   expenses = load_expenses()

   menu = ("1. Add expense", "2. View all expenses", "3. Monthly report",

           "4. Search", "5. Delete expense", "6. Set monthly budget",

           "7. Exit")

   print("=" * 40)

   print("     STUDENT EXPENSE TRACKER")

   print("=" * 40)

   while True:

       print("\n" + "\n".join(menu))

       choice = input("Enter choice (1-7): ").strip()

       if choice == "1":

           add_expense(expenses)

       elif choice == "2":

           view_expenses(expenses)

       elif choice == "3":

           monthly_report(expenses)

       elif choice == "4":

           search_expenses(expenses)

       elif choice == "5":

           delete_expense(expenses)

       elif choice == "6":

           set_budget()

       elif choice == "7":

           print("Data saved. Goodbye!")

           break

       else:

           print("Invalid choice. Enter a number from 1 to 7.")

 

 

if __name__ == "__main__":

   main()