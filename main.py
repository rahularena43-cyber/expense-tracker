from datetime import datetime
from models import Expense, Income, BudgetExceededError
from storage import (
    DEFAULT_CATEGORIES,
    load_budgets,
    save_budgets,
    load_transactions,
    save_transaction,
    recursive_expense_sum,
    check_budget_alert,
)
from analysis import run_analytics


def get_valid_float(prompt: str) -> float:
    """Unit 1: Input validation with type casting."""
    while True:
        try:
            val = float(input(prompt))
            if val <= 0:
                print("Amount must be greater than 0.")
                continue
            return val
        except ValueError:
            print("Invalid input. Please enter a numeric value.")


def main():
    csv_file = "transactions.csv"
    transactions = load_transactions(csv_file)
    budgets = load_budgets()

    while True:  # Unit 1: Menu-driven main loop
        print("\n=== PERSONAL EXPENSE TRACKER & BUDGET ADVISOR ===")
        print("1. Add Expense")
        print("2. Add Income")
        print("3. View Transactions (Sorted by Amount)")
        print("4. View Category Budgets & Alerts")
        print("5. Update Category Budget")
        print("6. Run Data Analysis & Generate Charts")
        print("7. Exit")

        choice = input("Select an option (1-7): ").strip()

        if choice in ("1", "2"):
            tx_id = f"TX{len(transactions) + 101}"
            date_str = input("Enter date (YYYY-MM-DD) [Leave blank for today]: ").strip()
            if not date_str:
                date_str = datetime.today().strftime("%Y-%m-%d")

            print(f"Suggested Categories: {', '.join(DEFAULT_CATEGORIES)}")
            category = input("Enter category: ").strip().title()
            amount = get_valid_float("Enter amount (₹): ")
            note = input("Enter short note: ").strip()

            if choice == "1":
                tx = Expense(tx_id, date_str, category, amount, note)
            else:
                tx = Income(tx_id, date_str, category, amount, note)

            transactions.append(tx)
            save_transaction(tx, csv_file)
            print(f"Saved {tx.__class__.__name__}: {tx_id} | {category} | ₹{amount:.2f}")

            if choice == "1":
                try:
                    check_budget_alert(transactions, budgets, category)
                except BudgetExceededError as e:
                    print(f"\n⚠️  {e}")

        elif choice == "3":
            if not transactions:
                print("No transactions found.")
                continue

            # Unit 3: Lambda used as a sort key
            sorted_tx = sorted(transactions, key=lambda t: t.amount, reverse=True)
            print(f"\n{'ID':<8} {'Date':<12} {'Type':<10} {'Category':<15} {'Signed Amt':>12}")
            print("-" * 62)
            for t in sorted_tx[:15]:  # Show top 15
                print(
                    f"{t.tx_id:<8} {t.date:<12} {t.__class__.__name__:<10} "
                    f"{t.category:<15} {t.get_signed_amount():>12.2f}"
                )

            # Unit 2: Recursive total calculation
            rec_total = recursive_expense_sum(transactions)
            print(f"\nTotal Expenses (via recursion): ₹{rec_total:.2f}")

        elif choice == "4":
            print("\n--- Category Budget Status ---")
            # Unit 2: Frequency/Category aggregation via dictionary
            spend_map = {}
            for t in transactions:
                if isinstance(t, Expense):
                    spend_map[t.category] = spend_map.get(t.category, 0.0) + t.amount

            for cat, limit in budgets.items():
                spent = spend_map.get(cat, 0.0)
                status = "EXCEEDED" if spent > limit else "OK"
                print(f"{cat:<15} | Spent: ₹{spent:>8.2f} / Limit: ₹{limit:>8.2f} [{status}]")

        elif choice == "5":
            cat = input("Enter category name to set budget: ").strip().title()
            new_limit = get_valid_float(f"Enter monthly budget limit for {cat} (₹): ")
            budgets[cat] = new_limit
            save_budgets(budgets)
            print(f"Updated {cat} budget to ₹{new_limit:.2f}")

        elif choice == "6":
            if len(transactions) < 5:
                print("Please add more records (or run generate_data.py) before running analytics.")
                continue
            run_analytics(csv_file)

        elif choice == "7":
            print("Exiting Expense Tracker. Stay on budget!")
            break

        else:
            print("Invalid choice. Please enter a number between 1 and 7.")
            continue


if __name__ == "__main__":
    main()