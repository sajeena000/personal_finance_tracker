# Personal Finance Tracker

#### Video Demo: <URL HERE>

#### Description:

The Personal Finance Tracker is a command-line application designed to help users manage their personal finances effectively. This project allows users to track income and expenses, categorize transactions, set budgets, and generate comprehensive financial reports. Built entirely in Python, it demonstrates fundamental programming concepts including file I/O, data structures, error handling, and modular function design.

## Project Overview

Managing personal finances can be challenging, especially for students and young professionals. This application provides a simple yet powerful solution to track spending habits, monitor budgets, and gain insights into financial patterns. Unlike complex financial software, this tracker focuses on core functionality with an intuitive command-line interface that anyone can use.

## Features

### 1. Transaction Management
The application allows users to add both income and expense transactions. Each transaction includes:
- **Date**: When the transaction occurred (defaults to today if not specified)
- **Type**: Either "income" or "expense"
- **Category**: User-defined categories like food, rent, salary, entertainment
- **Amount**: The monetary value
- **Description**: Optional notes about the transaction

All transactions are stored in a CSV file (`transactions.csv`) for persistence across sessions. This design choice allows for easy data portability and manual inspection if needed.

### 2. Category-Based Analysis
Users can view their spending patterns by category. The application aggregates all expenses by category and displays them in descending order, making it easy to identify where money is being spent most. This feature helps users make informed decisions about their spending habits.

### 3. Budget Setting and Monitoring
One of the most powerful features is the budget system. Users can:
- Set monthly budgets for specific categories
- Check their budget status in real-time
- Receive visual indicators (✅, ⚠️, ❌) showing whether they're on track

The budget status is calculated as a percentage of spending versus the budget limit, with three states:
- **Good** (0-79%): Spending is under control
- **Warning** (80-99%): Approaching the budget limit
- **Over** (100%+): Budget has been exceeded

Budgets are stored in a JSON file (`budgets.json`) for easy management and persistence.

### 4. Monthly Reports
The monthly report feature generates comprehensive summaries including:
- Total income for the month
- Total expenses for the month
- Net balance (income minus expenses)
- Breakdown of expenses by category

This helps users understand their monthly financial situation at a glance and track trends over time.

## File Structure

### project.py
This is the main application file containing all the core functionality. It includes:

**Main Function (`main()`)**: 
The entry point of the program that displays the menu and handles user navigation. It runs in a loop until the user chooses to exit, providing a persistent session for managing finances.

**Core Functions** (required by CS50P):

1. **`add_transaction(date, trans_type, category, amount, description="")`**:
   - Validates all inputs (date format, transaction type, positive amount)
   - Writes the transaction to the CSV file
   - Returns True on success, False on failure
   - Handles errors gracefully with try-except blocks

2. **`get_category_total(category, month=None)`**:
   - Calculates the total spending for a specific category
   - Optionally filters by month for monthly analysis
   - Implements case-insensitive category matching
   - Returns 0.0 if the category doesn't exist or on error

3. **`calculate_budget_status(category, budget_amount)`**:
   - Computes current spending against the budget
   - Returns a dictionary with spent amount, remaining balance, percentage, and status
   - Automatically uses the current month for calculations
   - Handles edge cases like zero budgets

4. **`generate_monthly_report(month)`**:
   - Aggregates all transactions for a specified month
   - Separates income and expenses
   - Breaks down expenses by category
   - Returns a comprehensive dictionary with all financial metrics

**Helper Functions**:
The application also includes menu helper functions that handle user interaction for each feature. These functions demonstrate input validation, error messaging, and user-friendly output formatting.

### test_project.py
This file contains comprehensive pytest test cases for all three required functions plus the additional helper function. The tests include:

**For `add_transaction()`**:
- Valid transaction addition
- Invalid date format handling
- Negative and zero amount rejection
- Invalid transaction type handling

**For `get_category_total()`**:
- Single and multiple transaction aggregation
- Case-insensitive category matching
- Month filtering functionality
- Non-existent category handling
- Empty file handling

**For `calculate_budget_status()`**:
- Under-budget scenarios
- Warning zone (80-99%) detection
- Over-budget scenarios
- Zero budget edge cases

**For `generate_monthly_report()`**:
- Reports with various transaction combinations
- Empty month handling
- Income-only and expense-only scenarios
- Month filtering accuracy

Each test uses a pytest fixture (`setup_test_files`) to create fresh test files before each test and clean them up afterward, ensuring tests don't interfere with each other.

### transactions.csv
A CSV file that stores all transaction data with the following columns:
- date
- type
- category
- amount
- description

This file is created automatically on first run.

### budgets.json
A JSON file storing budget information in a simple key-value format where keys are category names and values are budget amounts. This format was chosen for its simplicity and human-readability.

### requirements.txt
Lists the project dependencies. Currently only includes `pytest` for testing.

## Design Decisions

### Why CSV for Transactions?
I chose CSV format for storing transactions because:
1. **Simplicity**: Easy to read and write with Python's built-in csv module
2. **Portability**: Users can open the file in Excel or Google Sheets
3. **No external dependencies**: Doesn't require a database library
4. **Sufficient for scope**: For a personal finance tracker, CSV provides adequate performance

### Why JSON for Budgets?
JSON was selected for budgets because:
1. **Key-value structure**: Budgets naturally fit a dictionary structure
2. **Easy updates**: Simple to modify individual budgets without rewriting everything
3. **Readable**: Users can manually edit budgets if needed
4. **Python native support**: Built-in json module makes it trivial to work with

### Function Design Philosophy
Each core function was designed to:
1. **Do one thing well**: Single responsibility principle
2. **Be testable**: Pure functions with predictable inputs/outputs where possible
3. **Handle errors gracefully**: Return False or default values rather than crashing
4. **Accept flexible inputs**: Case-insensitive matching, optional parameters

### Menu-Driven Interface
The application uses a numbered menu system rather than command-line arguments because:
1. **User-friendly**: Easier for non-technical users
2. **Discoverable**: All features are visible in the menu
3. **Persistent session**: Users can perform multiple operations without restarting
4. **Error-tolerant**: Invalid choices don't exit the program

## Future Enhancements

While the current version meets all CS50P requirements, potential improvements include:
- **Data visualization**: Adding charts using matplotlib
- **Export functionality**: Generate PDF reports
- **Multiple accounts**: Support for tracking different accounts separately
- **Recurring transactions**: Automatically add regular expenses
- **Data backup**: Automatic backup to cloud storage
- **Budget alerts**: Email notifications when approaching budget limits

## How to Use

1. **Installation**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Running the application**:
   ```bash
   python project.py
   ```

3. **Running tests**:
   ```bash
   pytest test_project.py
   ```

4. **Basic workflow**:
   - Start by adding some transactions (option 1)
   - Set budgets for categories (option 4)
   - Check your budget status (option 5)
   - Generate monthly reports to review your finances (option 6)

## Lessons Learned

Developing this project reinforced several important programming concepts:
- **Input validation**: Never trust user input; always validate
- **Error handling**: Graceful degradation is better than crashes
- **Testing**: Writing tests first helps design better functions
- **User experience**: Clear messages and feedback improve usability
- **Data persistence**: Simple file formats can be very effective

## Conclusion

The Personal Finance Tracker demonstrates practical application of Python programming skills to solve a real-world problem. By combining file I/O, data validation, modular function design, and comprehensive testing, this project showcases the fundamental concepts taught in CS50P while delivering a genuinely useful tool for personal financial management.

The project successfully balances simplicity with functionality, making it accessible to users while maintaining clean, testable code. Through careful design decisions and attention to user experience, it provides a solid foundation that can be extended with additional features as needs grow.

---

**Author**: Sajeena Malla
**Course**: CS50's Introduction to Programming with Python  
**Date**: Oct 11, 2025


