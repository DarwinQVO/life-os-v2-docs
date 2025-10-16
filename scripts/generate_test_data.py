#!/usr/bin/env python3
"""
Generate test data for Life OS v2.0
Creates sample CSV files with realistic bank transactions
"""

import csv
import random
from datetime import datetime, timedelta
from decimal import Decimal
from pathlib import Path

# Sample merchants
MERCHANTS = [
    "Safeway", "Whole Foods", "Trader Joe's", "Target", "Costco",
    "Shell Gas", "Chevron", "76 Gas Station",
    "Starbucks", "Peet's Coffee", "Blue Bottle",
    "Amazon", "Apple", "Netflix", "Spotify",
    "PG&E", "Comcast", "AT&T",
    "Uber", "Lyft", "BART",
    "CVS Pharmacy", "Walgreens",
]

# Categories
CATEGORIES = {
    "Safeway": "Groceries",
    "Whole Foods": "Groceries",
    "Trader Joe's": "Groceries",
    "Target": "Shopping",
    "Costco": "Shopping",
    "Shell Gas": "Transportation",
    "Chevron": "Transportation",
    "76 Gas Station": "Transportation",
    "Starbucks": "Dining",
    "Peet's Coffee": "Dining",
    "Blue Bottle": "Dining",
    "Amazon": "Shopping",
    "Apple": "Technology",
    "Netflix": "Entertainment",
    "Spotify": "Entertainment",
    "PG&E": "Utilities",
    "Comcast": "Utilities",
    "AT&T": "Utilities",
    "Uber": "Transportation",
    "Lyft": "Transportation",
    "BART": "Transportation",
    "CVS Pharmacy": "Healthcare",
    "Walgreens": "Healthcare",
}


def generate_transactions(
    num_transactions: int = 100,
    start_date: datetime = None,
    end_date: datetime = None,
    duplicate_rate: float = 0.15  # 15% of transactions will have duplicates
) -> list:
    """
    Generate random transactions

    Args:
        num_transactions: Number of transactions to generate
        start_date: Start date for transactions
        end_date: End date for transactions
        duplicate_rate: Fraction of transactions that will appear in both sources

    Returns:
        List of transaction dictionaries
    """
    if start_date is None:
        start_date = datetime.now() - timedelta(days=90)

    if end_date is None:
        end_date = datetime.now()

    transactions = []
    running_balance = Decimal("5000.00")

    for i in range(num_transactions):
        # Random date within range
        days_diff = (end_date - start_date).days
        random_days = random.randint(0, days_diff)
        tx_date = start_date + timedelta(days=random_days)

        # Random merchant
        merchant = random.choice(MERCHANTS)

        # Amount varies by merchant type
        if merchant in ["Safeway", "Whole Foods", "Trader Joe's", "Costco"]:
            amount = -Decimal(f"{random.uniform(30, 200):.2f}")
        elif merchant in ["Shell Gas", "Chevron", "76 Gas Station"]:
            amount = -Decimal(f"{random.uniform(40, 80):.2f}")
        elif merchant in ["Starbucks", "Peet's Coffee", "Blue Bottle"]:
            amount = -Decimal(f"{random.uniform(4, 12):.2f}")
        elif merchant in ["Netflix", "Spotify"]:
            amount = -Decimal(f"{random.uniform(10, 20):.2f}")
        elif merchant in ["PG&E", "Comcast", "AT&T"]:
            amount = -Decimal(f"{random.uniform(80, 150):.2f}")
        elif merchant in ["Uber", "Lyft"]:
            amount = -Decimal(f"{random.uniform(12, 35):.2f}")
        else:
            amount = -Decimal(f"{random.uniform(10, 100):.2f}")

        # Update balance
        running_balance += amount

        # Create transaction
        tx = {
            "date": tx_date.strftime("%Y-%m-%d"),
            "description": merchant,
            "amount": float(amount),
            "balance": float(running_balance),
            "category": CATEGORIES.get(merchant, "Other"),
            "account": "****1234",
        }

        transactions.append(tx)

    # Sort by date
    transactions.sort(key=lambda x: x["date"])

    return transactions


def add_duplicates_with_variations(
    transactions: list,
    duplicate_rate: float = 0.15
) -> tuple:
    """
    Create a second source with some duplicates (with slight variations)

    Returns:
        Tuple of (source1_transactions, source2_transactions)
    """
    num_duplicates = int(len(transactions) * duplicate_rate)

    # Source 1: Original transactions
    source1 = transactions.copy()

    # Source 2: Some new, some duplicates with variations
    source2 = []

    # Pick random transactions to duplicate
    duplicate_indices = random.sample(range(len(transactions)), num_duplicates)

    for idx in duplicate_indices:
        tx = transactions[idx].copy()

        # Add variations:
        # 1. Different amount (sometimes off by pennies)
        if random.random() < 0.3:  # 30% have slightly different amount
            tx["amount"] = float(Decimal(str(tx["amount"])) + Decimal("0.01"))

        # 2. Different date (±1-2 days)
        if random.random() < 0.4:  # 40% have slightly different date
            original_date = datetime.strptime(tx["date"], "%Y-%m-%d")
            days_offset = random.choice([-2, -1, 1, 2])
            tx["date"] = (original_date + timedelta(days=days_offset)).strftime("%Y-%m-%d")

        # 3. Different description format
        if random.random() < 0.5:  # 50% have different format
            tx["description"] = tx["description"].upper()

        source2.append(tx)

    # Add some unique transactions to source 2
    num_unique = int(len(transactions) * 0.2)  # 20% unique to source 2
    for i in range(num_unique):
        tx_date = datetime.now() - timedelta(days=random.randint(0, 90))
        merchant = random.choice(MERCHANTS)
        amount = -Decimal(f"{random.uniform(10, 100):.2f}")

        tx = {
            "date": tx_date.strftime("%Y-%m-%d"),
            "description": merchant,
            "amount": float(amount),
            "balance": 0.0,  # Not tracked in this source
            "category": CATEGORIES.get(merchant, "Other"),
            "account": "****1234",
        }

        source2.append(tx)

    # Sort both sources
    source1.sort(key=lambda x: x["date"])
    source2.sort(key=lambda x: x["date"])

    return source1, source2


def write_csv_bank_of_america(transactions: list, output_path: Path):
    """Write transactions in Bank of America CSV format"""
    with open(output_path, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=["Date", "Description", "Amount", "Balance"])
        writer.writeheader()

        for tx in transactions:
            writer.writerow({
                "Date": tx["date"],
                "Description": tx["description"],
                "Amount": tx["amount"],
                "Balance": tx["balance"],
            })


def write_csv_chase(transactions: list, output_path: Path):
    """Write transactions in Chase CSV format"""
    with open(output_path, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=["Posting Date", "Description", "Amount", "Type", "Balance"])
        writer.writeheader()

        for tx in transactions:
            tx_type = "debit" if tx["amount"] < 0 else "credit"
            writer.writerow({
                "Posting Date": tx["date"],
                "Description": tx["description"],
                "Amount": tx["amount"],
                "Type": tx_type,
                "Balance": tx["balance"],
            })


def main():
    """Generate test data"""
    print("🎲 Generating test data for Life OS v2.0...")

    # Create output directory
    output_dir = Path("data/test-data")
    output_dir.mkdir(parents=True, exist_ok=True)

    # Generate transactions
    print("  📊 Generating transactions...")
    transactions = generate_transactions(num_transactions=150)

    # Create two sources with duplicates
    print("  🔄 Creating duplicate sources...")
    source1, source2 = add_duplicates_with_variations(transactions, duplicate_rate=0.20)

    # Write CSV files
    print("  💾 Writing CSV files...")

    bofa_file = output_dir / "bank_of_america_statement.csv"
    write_csv_bank_of_america(source1, bofa_file)
    print(f"    ✅ Created: {bofa_file} ({len(source1)} transactions)")

    chase_file = output_dir / "chase_statement.csv"
    write_csv_chase(source2, chase_file)
    print(f"    ✅ Created: {chase_file} ({len(source2)} transactions)")

    print()
    print("✅ Test data generation complete!")
    print()
    print("📝 Next steps:")
    print("  1. Start the backend: cd backend && uvicorn app.main:app --reload")
    print(f"  2. Upload files via API:")
    print(f"     curl -X POST http://localhost:8000/api/v1/documents/upload \\")
    print(f"       -F 'file=@{bofa_file}' \\")
    print(f"       -F 'source_type=bank_of_america'")
    print()


if __name__ == "__main__":
    main()
