import pytest
import csv
import json
from pathlib import Path
from datetime import datetime

# Import the functions you need to test from your project file
from project import (
    add_transaction,
    get_category_total,
    calculate_budget_status,
    generate_monthly_report
)

@pytest.fixture
def temp_csv_file(tmp_path):
    """
    Pytest fixture to create a temporary, isolated CSV file for a single test.
    'tmp_path' is a built-in pytest fixture that provides a temporary directory.
    """
    # Create a file path inside the temporary directory
    csv_path = tmp_path / "test_transactions.csv"
    
    # Initialize the file with the correct header
    with open(csv_path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["date", "type", "category", "amount", "description"])
        
    # 'yield' provides the path to the test function. Pytest handles cleanup.
    yield csv_path


# Note: We don't need a fixture for budgets.json as the functions
# that use it are not part of this test suite's primary focus,
# and they can handle a non-existent file. If you were testing
# set_budget, you would create a similar fixture for the JSON file.


def test_add_transaction_valid(temp_csv_file):
    """Test adding a valid transaction to the temp file."""
    result = add_transaction("2024-01-15", "expense", "food", 25.50, "Lunch", file_path=temp_csv_file)
    assert result is True
    
    with open(temp_csv_file, "r") as f:
        reader = csv.DictReader(f)
        transactions = list(reader)
        assert len(transactions) == 1
        assert transactions[0]["category"] == "food"
        assert float(transactions[0]["amount"]) == 25.50


def test_add_transaction_invalid_date(temp_csv_file):
    """Test that an invalid date returns False."""
    result = add_transaction("invalid-date", "expense", "food", 25.50, file_path=temp_csv_file)
    assert result is False


def test_add_transaction_negative_amount(temp_csv_file):
    """Test that a negative amount returns False."""
    result = add_transaction("2024-01-15", "expense", "food", -25.50, file_path=temp_csv_file)
    assert result is False


def test_add_transaction_zero_amount(temp_csv_file):
    """Test that a zero amount returns False."""
    result = add_transaction("2024-01-15", "expense", "food", 0, file_path=temp_csv_file)
    assert result is False


def test_add_transaction_invalid_type(temp_csv_file):
    """Test that an invalid transaction type returns False."""
    result = add_transaction("2024-01-15", "invalid", "food", 25.50, file_path=temp_csv_file)
    assert result is False


def test_get_category_total_single_transaction(temp_csv_file):
    """Test getting total for a category with one transaction."""
    add_transaction("2024-01-15", "expense", "food", 25.50, file_path=temp_csv_file)
    total = get_category_total("food", file_path=temp_csv_file)
    assert total == 25.50


def test_get_category_total_multiple_transactions(temp_csv_file):
    """Test summing multiple transactions in the same category."""
    add_transaction("2024-01-15", "expense", "food", 25.50, file_path=temp_csv_file)
    add_transaction("2024-01-16", "expense", "food", 30.00, file_path=temp_csv_file)
    add_transaction("2024-01-17", "expense", "food", 15.75, file_path=temp_csv_file)
    
    total = get_category_total("food", file_path=temp_csv_file)
    assert total == 71.25


def test_get_category_total_case_insensitive(temp_csv_file):
    """Test that category matching is case-insensitive."""
    add_transaction("2024-01-15", "expense", "Food", 25.50, file_path=temp_csv_file)
    add_transaction("2024-01-16", "expense", "FOOD", 30.00, file_path=temp_csv_file)
    
    total = get_category_total("food", file_path=temp_csv_file)
    assert total == 55.50


def test_get_category_total_nonexistent_category(temp_csv_file):
    """Test getting total for a category with no transactions."""
    add_transaction("2024-01-15", "expense", "food", 25.50, file_path=temp_csv_file)
    total = get_category_total("rent", file_path=temp_csv_file)
    assert total == 0.0


def test_get_category_total_with_month_filter(temp_csv_file):
    """Test filtering transactions by month."""
    add_transaction("2024-01-15", "expense", "food", 25.50, file_path=temp_csv_file)
    add_transaction("2024-02-15", "expense", "food", 30.00, file_path=temp_csv_file)
    add_transaction("2024-01-20", "expense", "food", 15.75, file_path=temp_csv_file)
    
    total = get_category_total("food", "2024-01", file_path=temp_csv_file)
    assert total == 41.25


def test_get_category_total_empty_file(temp_csv_file):
    """Test getting a total from an empty file (with only a header)."""
    total = get_category_total("food", file_path=temp_csv_file)
    assert total == 0.0


def test_calculate_budget_status_under_budget(temp_csv_file):
    """Test budget status when under budget."""
    # We need to use a fixed date that matches the current month for this test
    date_in_current_month = datetime.now().strftime("%Y-%m-15")
    add_transaction(date_in_current_month, "expense", "food", 50.00, file_path=temp_csv_file)
    
    status = calculate_budget_status("food", 100.00, file_path=temp_csv_file)
    
    assert status["spent"] == 50.00
    assert status["remaining"] == 50.00
    assert status["percentage"] == 50.0
    assert status["status"] == "good"


def test_calculate_budget_status_warning_zone(temp_csv_file):
    """Test budget status when in the warning zone (80-99%)."""
    date_in_current_month = datetime.now().strftime("%Y-%m-15")
    add_transaction(date_in_current_month, "expense", "food", 85.00, file_path=temp_csv_file)
    
    status = calculate_budget_status("food", 100.00, file_path=temp_csv_file)
    
    assert status["spent"] == 85.00
    assert status["remaining"] == 15.00
    assert status["percentage"] == 85.0
    assert status["status"] == "warning"


def test_calculate_budget_status_over_budget(temp_csv_file):
    """Test budget status when over budget."""
    date_in_current_month = datetime.now().strftime("%Y-%m-15")
    add_transaction(date_in_current_month, "expense", "food", 120.00, file_path=temp_csv_file)
    
    status = calculate_budget_status("food", 100.00, file_path=temp_csv_file)
    
    assert status["spent"] == 120.00
    assert status["remaining"] == -20.00
    assert status["percentage"] == 120.0
    assert status["status"] == "over"


def test_calculate_budget_status_zero_budget(temp_csv_file):
    """Test budget status with a zero budget to prevent division errors."""
    date_in_current_month = datetime.now().strftime("%Y-%m-15")
    add_transaction(date_in_current_month, "expense", "food", 50.00, file_path=temp_csv_file)
    
    status = calculate_budget_status("food", 0, file_path=temp_csv_file)
    
    assert status["spent"] == 50.00
    assert status["percentage"] == 0


def test_generate_monthly_report_with_data(temp_csv_file):
    """Test generating a monthly report with mixed transactions."""
    add_transaction("2024-01-15", "income", "salary", 3000.00, file_path=temp_csv_file)
    add_transaction("2024-01-16", "expense", "rent", 1000.00, file_path=temp_csv_file)
    add_transaction("2024-01-17", "expense", "food", 200.00, file_path=temp_csv_file)
    add_transaction("2024-01-18", "expense", "food", 150.00, file_path=temp_csv_file)
    
    report = generate_monthly_report("2024-01", file_path=temp_csv_file)
    
    assert report["month"] == "2024-01"
    assert report["income"] == 3000.00
    assert report["expenses"] == 1350.00
    assert report["balance"] == 1650.00
    assert report["categories"]["rent"] == 1000.00
    assert report["categories"]["food"] == 350.00


def test_generate_monthly_report_empty_month(temp_csv_file):
    """Test generating a report for a month with no transactions."""
    add_transaction("2024-01-15", "income", "salary", 3000.00, file_path=temp_csv_file)
    
    report = generate_monthly_report("2024-02", file_path=temp_csv_file)
    
    assert report["month"] == "2024-02"
    assert report["income"] == 0.0
    assert report["expenses"] == 0.0
    assert report["balance"] == 0.0
    assert not report["categories"]


def test_generate_monthly_report_only_income(temp_csv_file):
    """Test a report with only income transactions."""
    add_transaction("2024-01-15", "income", "salary", 3000.00, file_path=temp_csv_file)
    add_transaction("2024-01-20", "income", "bonus", 500.00, file_path=temp_csv_file)
    
    report = generate_monthly_report("2024-01", file_path=temp_csv_file)
    
    assert report["income"] == 3500.00
    assert report["expenses"] == 0.0
    assert report["balance"] == 3500.00


def test_generate_monthly_report_only_expenses(temp_csv_file):
    """Test a report with only expense transactions."""
    add_transaction("2024-01-15", "expense", "rent", 1000.00, file_path=temp_csv_file)
    add_transaction("2024-01-16", "expense", "food", 200.00, file_path=temp_csv_file)
    
    report = generate_monthly_report("2024-01", file_path=temp_csv_file)
    
    assert report["income"] == 0.0
    assert report["expenses"] == 1200.00
    assert report["balance"] == -1200.00


def test_generate_monthly_report_filters_by_month(temp_csv_file):
    """Test that the report only includes data from the specified month."""
    add_transaction("2024-01-15", "income", "salary", 3000.00, file_path=temp_csv_file)
    add_transaction("2024-02-15", "income", "salary", 3000.00, file_path=temp_csv_file)
    add_transaction("2024-01-20", "expense", "food", 200.00, file_path=temp_csv_file)
    
    report = generate_monthly_report("2024-01", file_path=temp_csv_file)
    
    assert report["income"] == 3000.00
    assert report["expenses"] == 200.00