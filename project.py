import csv
import json
from datetime import datetime
from pathlib import Path


def main():
    """Main function to run the Personal Finance Tracker"""
    print("\n💰 Personal Finance Tracker 💰")
    print("=" * 50)
    
    # Initialize data file
    initialize_data_file()
    
    while True:
        print("\n📋 Menu:")
        print("1. Add Transaction")
        print("2. View All Transactions")
        print("3. View Summary by Category")
        print("4. Set Budget")
        print("5. Check Budget Status")
        print("6. Monthly Report")
        print("7. Exit")
        
        choice = input("\nEnter your choice (1-7): ").strip()
        
        if choice == "1":
            add_transaction_menu()
        elif choice == "2":
            view_all_transactions()
        elif choice == "3":
            view_category_summary()
        elif choice == "4":
            set_budget_menu()
        elif choice == "5":
            check_budget_menu()
        elif choice == "6":
            monthly_report_menu()
        elif choice == "7":
            print("\n👋 Thank you for using Personal Finance Tracker!")
            break
        else:
            print("❌ Invalid choice. Please try again.")


def initialize_data_file():
    """Initialize the transactions CSV file if it doesn't exist"""
    if not Path("transactions.csv").exists():
        with open("transactions.csv", "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["date", "type", "category", "amount", "description"])
    
    if not Path("budgets.json").exists():
        with open("budgets.json", "w") as f:
            json.dump({}, f)


def add_transaction(date, trans_type, category, amount, description=""):
    """
    Add a transaction to the CSV file
    
    Args:
        date (str): Date in YYYY-MM-DD format
        trans_type (str): 'income' or 'expense'
        category (str): Category name
        amount (float): Transaction amount
        description (str): Optional description
    
    Returns:
        bool: True if successful, False otherwise
    """
    try:
        # Validate inputs
        datetime.strptime(date, "%Y-%m-%d")
        amount = float(amount)
        if amount <= 0:
            return False
        if trans_type.lower() not in ["income", "expense"]:
            return False
        
        # Write to CSV
        with open("transactions.csv", "a", newline="") as f:
            writer = csv.writer(f)
            writer.writerow([date, trans_type.lower(), category.lower(), amount, description])
        
        return True
    except (ValueError, IOError):
        return False


def get_category_total(category, month=None):
    """
    Calculate total amount for a specific category
    
    Args:
        category (str): Category name
        month (str): Optional month in YYYY-MM format
    
    Returns:
        float: Total amount for the category
    """
    total = 0.0
    
    try:
        with open("transactions.csv", "r") as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row["category"].lower() == category.lower():
                    # If month specified, filter by month
                    if month:
                        trans_date = row["date"][:7]  # Get YYYY-MM
                        if trans_date == month:
                            total += float(row["amount"])
                    else:
                        total += float(row["amount"])
    except (IOError, ValueError, KeyError):
        return 0.0
    
    return total


def calculate_budget_status(category, budget_amount):
    """
    Calculate budget status for a category in current month
    
    Args:
        category (str): Category name
        budget_amount (float): Budget limit
    
    Returns:
        dict: Dictionary with 'spent', 'remaining', 'percentage', 'status'
    """
    current_month = datetime.now().strftime("%Y-%m")
    spent = get_category_total(category, current_month)
    remaining = budget_amount - spent
    percentage = (spent / budget_amount * 100) if budget_amount > 0 else 0
    
    if percentage >= 100:
        status = "over"
    elif percentage >= 80:
        status = "warning"
    else:
        status = "good"
    
    return {
        "spent": spent,
        "remaining": remaining,
        "percentage": percentage,
        "status": status
    }


def generate_monthly_report(month):
    """
    Generate a summary report for a specific month
    
    Args:
        month (str): Month in YYYY-MM format
    
    Returns:
        dict: Dictionary with income, expenses, and balance
    """
    income = 0.0
    expenses = 0.0
    categories = {}
    
    try:
        with open("transactions.csv", "r") as f:
            reader = csv.DictReader(f)
            for row in reader:
                trans_date = row["date"][:7]  # Get YYYY-MM
                if trans_date == month:
                    amount = float(row["amount"])
                    trans_type = row["type"]
                    category = row["category"]
                    
                    if trans_type == "income":
                        income += amount
                    elif trans_type == "expense":
                        expenses += amount
                        categories[category] = categories.get(category, 0) + amount
    except (IOError, ValueError, KeyError):
        pass
    
    return {
        "month": month,
        "income": income,
        "expenses": expenses,
        "balance": income - expenses,
        "categories": categories
    }

# Menu Helper Functions

def add_transaction_menu():
    """Interactive menu for adding a transaction"""
    print("\n➕ Add New Transaction")
    print("-" * 50)
    
    trans_type = input("Type (income/expense): ").strip().lower()
    if trans_type not in ["income", "expense"]:
        print("❌ Invalid type. Must be 'income' or 'expense'")
        return
    
    category = input("Category (e.g., food, salary, rent): ").strip()
    
    try:
        amount = float(input("Amount: ").strip())
        if amount <= 0:
            print("❌ Amount must be positive")
            return
    except ValueError:
        print("❌ Invalid amount")
        return
    
    description = input("Description (optional): ").strip()
    date = input("Date (YYYY-MM-DD, or press Enter for today): ").strip()
    
    if not date:
        date = datetime.now().strftime("%Y-%m-%d")
    
    if add_transaction(date, trans_type, category, amount, description):
        print(f"✅ Transaction added successfully!")
    else:
        print("❌ Failed to add transaction. Check your inputs.")


def view_all_transactions():
    """Display all transactions"""
    print("\n📊 All Transactions")
    print("-" * 80)
    
    try:
        with open("transactions.csv", "r") as f:
            reader = csv.DictReader(f)
            transactions = list(reader)
            
            if not transactions:
                print("No transactions found.")
                return
            
            print(f"{'Date':<12} {'Type':<10} {'Category':<15} {'Amount':<10} {'Description'}")
            print("-" * 80)
            
            for trans in transactions:
                print(f"{trans['date']:<12} {trans['type']:<10} {trans['category']:<15} "
                      f"${float(trans['amount']):>8.2f} {trans['description']}")
    except IOError:
        print("❌ Error reading transactions")


def view_category_summary():
    """Display spending summary by category"""
    print("\n📈 Category Summary")
    print("-" * 50)
    
    categories = {}
    
    try:
        with open("transactions.csv", "r") as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row["type"] == "expense":
                    cat = row["category"]
                    categories[cat] = categories.get(cat, 0) + float(row["amount"])
        
        if not categories:
            print("No expenses found.")
            return
        
        print(f"{'Category':<20} {'Total':<10}")
        print("-" * 50)
        
        for cat, total in sorted(categories.items(), key=lambda x: x[1], reverse=True):
            print(f"{cat:<20} ${total:>8.2f}")
        
        print("-" * 50)
        print(f"{'TOTAL':<20} ${sum(categories.values()):>8.2f}")
    except (IOError, ValueError, KeyError):
        print("❌ Error generating summary")


def set_budget_menu():
    """Interactive menu for setting a budget"""
    print("\n💵 Set Budget")
    print("-" * 50)
    
    category = input("Category: ").strip().lower()
    
    try:
        amount = float(input("Budget amount: ").strip())
        if amount <= 0:
            print("❌ Budget must be positive")
            return
    except ValueError:
        print("❌ Invalid amount")
        return
    
    # Load existing budgets
    try:
        with open("budgets.json", "r") as f:
            budgets = json.load(f)
    except (IOError, json.JSONDecodeError):
        budgets = {}
    
    budgets[category] = amount
    
    # Save budgets
    try:
        with open("budgets.json", "w") as f:
            json.dump(budgets, f, indent=2)
        print(f"✅ Budget set for '{category}': ${amount:.2f}")
    except IOError:
        print("❌ Error saving budget")


def check_budget_menu():
    """Interactive menu for checking budget status"""
    print("\n🔍 Check Budget Status")
    print("-" * 50)
    
    try:
        with open("budgets.json", "r") as f:
            budgets = json.load(f)
        
        if not budgets:
            print("No budgets set. Use option 4 to set budgets.")
            return
        
        current_month = datetime.now().strftime("%Y-%m")
        print(f"Budget Status for {current_month}\n")
        
        for category, budget in budgets.items():
            status = calculate_budget_status(category, budget)
            
            status_icon = "✅" if status["status"] == "good" else "⚠️" if status["status"] == "warning" else "❌"
            
            print(f"{status_icon} {category.upper()}")
            print(f"   Budget: ${budget:.2f}")
            print(f"   Spent: ${status['spent']:.2f} ({status['percentage']:.1f}%)")
            print(f"   Remaining: ${status['remaining']:.2f}")
            print()
    
    except (IOError, json.JSONDecodeError):
        print("❌ Error loading budgets")


def monthly_report_menu():
    """Interactive menu for generating monthly report"""
    print("\n📅 Monthly Report")
    print("-" * 50)
    
    month = input("Enter month (YYYY-MM, or press Enter for current month): ").strip()
    
    if not month:
        month = datetime.now().strftime("%Y-%m")
    
    report = generate_monthly_report(month)
    
    print(f"\n📊 Report for {report['month']}")
    print("=" * 50)
    print(f"💰 Total Income:   ${report['income']:>10.2f}")
    print(f"💸 Total Expenses: ${report['expenses']:>10.2f}")
    print("-" * 50)
    print(f"💵 Balance:        ${report['balance']:>10.2f}")
    
    if report['categories']:
        print(f"\n📈 Expenses by Category:")
        print("-" * 50)
        for cat, amount in sorted(report['categories'].items(), key=lambda x: x[1], reverse=True):
            print(f"  {cat:<20} ${amount:>8.2f}")


if __name__ == "__main__":
    main()