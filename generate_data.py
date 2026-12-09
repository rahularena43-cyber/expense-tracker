import csv
import random
from datetime import datetime, timedelta


def create_sample_csv(filename="transactions.csv", num_records=80):
    expense_cats = ["Food", "Transport", "Rent", "Utilities", "Entertainment"]
    income_cats = ["Salary", "Freelance"]
    start_date = datetime(2026, 8, 1)

    rows = []
    for i in range(1, num_records + 1):
        tx_id = f"TX{100 + i}"
        date_str = (start_date + timedelta(days=random.randint(0, 120))).strftime("%Y-%m-%d")

        # 80% Expenses, 20% Income
        if random.random() < 0.8:
            tx_type = "Expense"
            category = random.choice(expense_cats)
            amount = round(random.uniform(120, 4500), 2) if category != "Rent" else 12000.0
            note = f"{category} payment"
        else:
            tx_type = "Income"
            category = random.choice(income_cats)
            amount = 35000.0 if category == "Salary" else round(random.uniform(3000, 10000), 2)
            note = f"{category} credit"

        rows.append([tx_id, date_str, tx_type, category, amount, note])

    # Add 2 intentional duplicates and 2 missing-value rows for Unit 4 cleaning demonstration
    rows.append(rows[0])
    rows.append(rows[5])
    rows.append(["TX998", "2026-10-15", "Expense", "Food", "", "Corrupted missing amount"])
    rows.append(["TX999", "", "Expense", "Transport", 250.0, "Missing date"])

    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["tx_id", "date", "type", "category", "amount", "note"])
        writer.writerows(rows)

    print(f"Generated {len(rows)} sample records in {filename}.")


if __name__ == "__main__":
    create_sample_csv()