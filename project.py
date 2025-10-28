import csv
import json
from datetime import datetime
from pathlib import Path


def main():
    """Main function to run the Personal Finance Tracker"""
    print("\n💰 Personal Finance Tracker 💰")
    print("=" * 50)
    
    # Initialize data files with default names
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


def initialize_data_file(trans_file="transactions.csv", budget_file="budgets.json"):
    """Initialize the data files if they don't exist"""
    if not Path(trans_file).exists():
        with open(trans_file, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["date", "type", "category", "amount", "description"])
    
    if not Path(budget_file).exists():
        with open(budget_file, "w") as f:
            json.dump({}, f)


def add_transaction(date, trans_type, category, amount, description="", file_path="transactions.csv"):
    """
    Add a transaction to the specified CSV file. Made testable by adding file_path.
    """
    try:
        datetime.strptime(date, "%Y-%m-%d")
        amount = float(amount)
        if amount <= 0:
            return False
        if trans_type.lower() not in ["income", "expense"]:
            return False
        
        with open(file_path, "a", newline="") as f:
            writer = csv.writer(f)
            writer.writerow([date, trans_type.lower(), category.lower(), amount, description])
        
        return True
    except (ValueError, IOError):
        return False


def get_category_total(category, month=None, file_path="transactions.csv"):
    """
    Calculate total amount for a category from a given file. Made testable by adding file_path.
    """
    total = 0.0
    try:
        with open(file_path, "r") as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row["category"].lower() == category.lower():
                    if month:
                        if row["date"][:7] == month:
                            total += float(row["amount"])
                    else:
                        total += float(row["amount"])
    except (IOError, ValueError, KeyError):
        return 0.0
    
    return total


def calculate_budget_status(category, budget_amount, file_path="transactions.csv"):
    """
    Calculate budget status using a specific transactions file. Made testable by adding file_path.
    """
    # Use current month for budget check
    current_month = datetime.now().strftime("%Y-%m")
    
    # Pass the file_path to the helper function
    spent = get_category_total(category, current_month, file_path=file_path)
    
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


def generate_monthly_report(month, file_path="transactions.csv"):
    """
    Generate a summary report for a month from a given file. Made testable by adding file_path.
    """
    income = 0.0
    expenses = 0.0
    categories = {}
    
    try:
        with open(file_path, "r") as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row["date"][:7] == month:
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

# --- Menu Helper Functions (No changes needed here) ---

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


def view_all_transactions(file_path="transactions.csv"):
    """Display all transactions"""
    print("\n📊 All Transactions")
    print("-" * 80)
    
    try:
        with open(file_path, "r") as f:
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


def view_category_summary(file_path="transactions.csv"):
    """Display spending summary by category"""
    print("\n📈 Category Summary")
    print("-" * 50)
    
    categories = {}
    
    try:
        with open(file_path, "r") as f:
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


def set_budget_menu(budget_file="budgets.json"):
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
    
    try:
        with open(budget_file, "r") as f:
            budgets = json.load(f)
    except (IOError, json.JSONDecodeError):
        budgets = {}
    
    budgets[category] = amount
    
    try:
        with open(budget_file, "w") as f:
            json.dump(budgets, f, indent=2)
        print(f"✅ Budget set for '{category}': ${amount:.2f}")
    except IOError:
        print("❌ Error saving budget")


def check_budget_menu(budget_file="budgets.json"):
    """Interactive menu for checking budget status"""
    print("\n🔍 Check Budget Status")
    print("-" * 50)
    
    try:
        with open(budget_file, "r") as f:
            budgets = json.load(f)
        
        if not budgets:
            print("No budgets set. Use option 4 to set budgets.")
            return
        
        current_month = datetime.now().strftime("%b %Y")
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
    
    month_input = input("Enter month (YYYY-MM, or press Enter for current month): ").strip()
    
    if not month_input:
        month = datetime.now().strftime("%Y-%m")
    else:
        try:
            # Validate format
            datetime.strptime(month_input, "%Y-%m")
            month = month_input
        except ValueError:
            print("❌ Invalid format. Please use YYYY-MM.")
            return

    report = generate_monthly_report(month)
    
    month_name = datetime.strptime(month, "%Y-%m").strftime("%B %Y")
    print(f"\n📊 Report for {month_name}")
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