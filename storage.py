import csv
import json
import os
from models import Expense, Income, Transaction, BudgetExceededError

# Tuple of immutable default categories (Unit 2: Tuple)
DEFAULT_CATEGORIES = ("Food", "Transport", "Rent", "Utilities", "Entertainment", "Salary", "Freelance")


def load_budgets(budget_file="budgets.json") -> dict:
    """Loads category budget limits from JSON (Unit 2: Dictionary)."""
    if not os.path.exists(budget_file):
        default_limits = {
            "Food": 5000.0,
            "Transport": 2500.0,
            "Rent": 12000.0,
            "Utilities": 3000.0,
            "Entertainment": 2000.0,
        }
        save_budgets(default_limits, budget_file)
        return default_limits
    with open(budget_file, "r", encoding="utf-8") as f:
        return json.load(f)


def save_budgets(budgets: dict, budget_file="budgets.json"):
    with open(budget_file, "w", encoding="utf-8") as f:
        json.dump(budgets, f, indent=4)


def load_transactions(csv_file="transactions.csv") -> list[Transaction]:
    """Reads CSV records and instantiates Expense/Income objects."""
    transactions = []
    if not os.path.exists(csv_file):
        return transactions

    seen_ids = set()  # Unit 2: Set for duplicate detection
    with open(csv_file, "r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            tx_id = row.get("tx_id", "").strip()
            if not tx_id or tx_id in seen_ids:
                continue  # Skip duplicate IDs
            seen_ids.add(tx_id)

            try:
                amount = float(row["amount"])
                tx_type = row["type"].strip()
                if tx_type == "Expense":
                    tx = Expense(tx_id, row["date"], row["category"], amount, row.get("note", ""))
                else:
                    tx = Income(tx_id, row["date"], row["category"], amount, row.get("note", ""))
                transactions.append(tx)
            except (ValueError, KeyError):
                continue
    return transactions


def save_transaction(tx: Transaction, csv_file="transactions.csv"):
    """Appends a single transaction to CSV."""
    file_exists = os.path.exists(csv_file)
    with open(csv_file, "a", newline="", encoding="utf-8") as f:
        fieldnames = ["tx_id", "date", "type", "category", "amount", "note"]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        if not file_exists:
            writer.writeheader()
        writer.writerow(tx.to_dict())


def recursive_expense_sum(transactions: list[Transaction], index: int = 0) -> float:
    """Unit 2: Recursive function to calculate total expenses."""
    if index >= len(transactions):
        return 0.0
    current = transactions[index].amount if isinstance(transactions[index], Expense) else 0.0
    return current + recursive_expense_sum(transactions, index + 1)


def check_budget_alert(transactions: list[Transaction], budgets: dict, category: str):
    """Checks if category spending crosses the budget limit and raises custom exception."""
    if category not in budgets:
        return
    # Unit 2: List comprehension
    cat_total = sum(
        tx.amount for tx in transactions if isinstance(tx, Expense) and tx.category == category
    )
    if cat_total > budgets[category]:
        raise BudgetExceededError(category, budgets[category], cat_total)