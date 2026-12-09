import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns


def run_analytics(csv_file="transactions.csv", report_file="insights.txt"):
    """Loads data into Pandas, cleans it, computes NumPy stats, and saves 3 charts."""
    df = pd.read_csv(csv_file)

    # 1. Data Cleaning (Unit 4: Handle duplicates & missing values)
    initial_rows = len(df)
    df.drop_duplicates(subset=["tx_id"], inplace=True)
    df.dropna(subset=["date", "type", "category", "amount"], inplace=True)
    df["amount"] = pd.to_numeric(df["amount"], errors="coerce")
    df.dropna(subset=["amount"], inplace=True)
    df["date"] = pd.to_datetime(df["date"])
    df["month"] = df["date"].dt.to_period("M").astype(str)
    cleaned_rows = len(df)

    expenses_df = df[df["type"] == "Expense"].copy()
    income_df = df[df["type"] == "Income"].copy()

    # 2. NumPy Statistics
    amounts = expenses_df["amount"].to_numpy()
    mean_exp = np.mean(amounts)
    median_exp = np.median(amounts)
    std_exp = np.std(amounts)
    max_exp = np.max(amounts)

    # 3. Grouping & Filtering
    cat_summary = expenses_df.groupby("category")["amount"].sum().sort_values(ascending=False)
    monthly_comp = df.groupby(["month", "type"])["amount"].sum().unstack(fill_value=0)

    # Set clean visual style
    sns.set_theme(style="whitegrid")

    # Chart 1: Monthly Spend by Category (Bar Chart)
    plt.figure(figsize=(8, 5))
    sns.barplot(x=cat_summary.index, y=cat_summary.values, palette="viridis", hue=cat_summary.index, legend=False)
    plt.title("Total Spend by Category")
    plt.xlabel("Category")
    plt.ylabel("Amount (₹)")
    plt.xticks(rotation=30)
    plt.tight_layout()
    plt.savefig("chart1_category_spend.png")
    plt.close()

    # Chart 2: Spending vs. Income Trend Line
    plt.figure(figsize=(8, 5))
    for col in monthly_comp.columns:
        plt.plot(monthly_comp.index, monthly_comp[col], marker="o", linewidth=2, label=col)
    plt.title("Monthly Spending vs. Income Trend")
    plt.xlabel("Month")
    plt.ylabel("Amount (₹)")
    plt.legend()
    plt.tight_layout()
    plt.savefig("chart2_income_vs_expense.png")
    plt.close()

    # Chart 3: Histogram of Transaction Sizes
    plt.figure(figsize=(8, 5))
    sns.histplot(expenses_df["amount"], bins=15, kde=True, color="coral")
    plt.title("Distribution of Expense Transaction Sizes")
    plt.xlabel("Transaction Amount (₹)")
    plt.ylabel("Frequency")
    plt.tight_layout()
    plt.savefig("chart3_transaction_histogram.png")
    plt.close()

    # 4. Write Insights Summary to Text File
    top_category = cat_summary.index[0] if not cat_summary.empty else "N/A"
    top_cat_val = cat_summary.iloc[0] if not cat_summary.empty else 0.0

    insights = (
        "=== PERSONAL EXPENSE & BUDGET INSIGHTS ===\n"
        f"Records Processed: {cleaned_rows} (Removed {initial_rows - cleaned_rows} invalid/duplicate rows)\n"
        f"Total Income: ₹{income_df['amount'].sum():.2f}\n"
        f"Total Expenses: ₹{expenses_df['amount'].sum():.2f}\n"
        f"Net Savings: ₹{(income_df['amount'].sum() - expenses_df['amount'].sum()):.2f}\n\n"
        "--- Expense Statistics (NumPy) ---\n"
        f"Mean Expense: ₹{mean_exp:.2f}\n"
        f"Median Expense: ₹{median_exp:.2f}\n"
        f"Std Deviation: ₹{std_exp:.2f}\n"
        f"Largest Single Expense: ₹{max_exp:.2f}\n\n"
        f"Highest Spending Category: {top_category} (₹{top_cat_val:.2f})\n"
        "Charts saved: chart1_category_spend.png, chart2_income_vs_expense.png, chart3_transaction_histogram.png\n"
    )

    with open(report_file, "w", encoding="utf-8") as f:
        f.write(insights)

    print("\n" + insights)