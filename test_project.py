import pytest
import csv
import json
from pathlib import Path
from project import (
    add_transaction,
    get_category_total,
    calculate_budget_status,
    generate_monthly_report
)


@pytest.fixture
def setup_test_files():
    """Create test CSV and JSON files before each test"""
    # Create test transactions file
    with open("transactions.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["date", "type", "category", "amount", "description"])
    
    # Create test budgets file
    with open("budgets.json", "w") as f:
        json.dump({}, f)
    
    yield
    
    # Cleanup after tests
    Path("transactions.csv").unlink(missing_ok=True)
    Path("budgets.json").unlink(missing_ok=True)


def test_add_transaction_valid(setup_test_files):
    """Test adding a valid transaction"""
    result = add_transaction("2024-01-15", "expense", "food", 25.50, "Lunch")
    assert result == True
    
    # Verify it was written to file
    with open("transactions.csv", "r") as f:
        reader = csv.DictReader(f)
        transactions = list(reader)
        assert len(transactions) == 1
        assert transactions[0]["category"] == "food"
        assert float(transactions[0]["amount"]) == 25.50


def test_add_transaction_invalid_date(setup_test_files):
    """Test adding transaction with invalid date"""
    result = add_transaction("invalid-date", "expense", "food", 25.50)
    assert result == False


def test_add_transaction_negative_amount(setup_test_files):
    """Test adding transaction with negative amount"""
    result = add_transaction("2024-01-15", "expense", "food", -25.50)
    assert result == False


def test_add_transaction_zero_amount(setup_test_files):
    """Test adding transaction with zero amount"""
    result = add_transaction("2024-01-15", "expense", "food", 0)
    assert result == False


def test_add_transaction_invalid_type(setup_test_files):
    """Test adding transaction with invalid type"""
    result = add_transaction("2024-01-15", "invalid", "food", 25.50)
    assert result == False


def test_get_category_total_single_transaction(setup_test_files):
    """Test getting total for category with one transaction"""
    add_transaction("2024-01-15", "expense", "food", 25.50)
    total = get_category_total("food")
    assert total == 25.50


def test_get_category_total_multiple_transactions(setup_test_files):
    """Test getting total for category with multiple transactions"""
    add_transaction("2024-01-15", "expense", "food", 25.50)
    add_transaction("2024-01-16", "expense", "food", 30.00)
    add_transaction("2024-01-17", "expense", "food", 15.75)
    
    total = get_category_total("food")
    assert total == 71.25


def test_get_category_total_case_insensitive(setup_test_files):
    """Test that category matching is case-insensitive"""
    add_transaction("2024-01-15", "expense", "Food", 25.50)
    add_transaction("2024-01-16", "expense", "FOOD", 30.00)
    
    total = get_category_total("food")
    assert total == 55.50


def test_get_category_total_nonexistent_category(setup_test_files):
    """Test getting total for category that doesn't exist"""
    add_transaction("2024-01-15", "expense", "food", 25.50)
    total = get_category_total("rent")
    assert total == 0.0


def test_get_category_total_with_month_filter(setup_test_files):
    """Test getting total for specific month"""
    add_transaction("2024-01-15", "expense", "food", 25.50)
    add_transaction("2024-02-15", "expense", "food", 30.00)
    add_transaction("2024-01-20", "expense", "food", 15.75)
    
    total = get_category_total("food", "2024-01")
    assert total == 41.25


def test_get_category_total_empty_file(setup_test_files):
    """Test getting total from empty transactions file"""
    total = get_category_total("food")
    assert total == 0.0


def test_calculate_budget_status_under_budget(setup_test_files):
    """Test budget status when under budget"""
    add_transaction("2024-10-15", "expense", "food", 50.00)
    
    status = calculate_budget_status("food", 100.00)
    
    assert status["spent"] == 50.00
    assert status["remaining"] == 50.00
    assert status["percentage"] == 50.0
    assert status["status"] == "good"


def test_calculate_budget_status_warning_zone(setup_test_files):
    """Test budget status when in warning zone (80-99%)"""
    add_transaction("2024-10-15", "expense", "food", 85.00)
    
    status = calculate_budget_status("food", 100.00)
    
    assert status["spent"] == 85.00
    assert status["remaining"] == 15.00
    assert status["percentage"] == 85.0
    assert status["status"] == "warning"


def test_calculate_budget_status_over_budget(setup_test_files):
    """Test budget status when over budget"""
    add_transaction("2024-10-15", "expense", "food", 120.00)
    
    status = calculate_budget_status("food", 100.00)
    
    assert status["spent"] == 120.00
    assert status["remaining"] == -20.00
    assert status["percentage"] == 120.0
    assert status["status"] == "over"


def test_calculate_budget_status_zero_budget(setup_test_files):
    """Test budget status with zero budget"""
    add_transaction("2024-10-15", "expense", "food", 50.00)
    
    status = calculate_budget_status("food", 0)
    
    assert status["spent"] == 50.00
    assert status["percentage"] == 0


def test_generate_monthly_report_with_data(setup_test_files):
    """Test generating monthly report with transactions"""
    add_transaction("2024-01-15", "income", "salary", 3000.00)
    add_transaction("2024-01-16", "expense", "rent", 1000.00)
    add_transaction("2024-01-17", "expense", "food", 200.00)
    add_transaction("2024-01-18", "expense", "food", 150.00)
    
    report = generate_monthly_report("2024-01")
    
    assert report["month"] == "2024-01"
    assert report["income"] == 3000.00
    assert report["expenses"] == 1350.00
    assert report["balance"] == 1650.00
    assert report["categories"]["rent"] == 1000.00
    assert report["categories"]["food"] == 350.00


def test_generate_monthly_report_empty_month(setup_test_files):
    """Test generating report for month with no transactions"""
    add_transaction("2024-01-15", "income", "salary", 3000.00)
    
    report = generate_monthly_report("2024-02")
    
    assert report["month"] == "2024-02"
    assert report["income"] == 0.0
    assert report["expenses"] == 0.0
    assert report["balance"] == 0.0
    assert report["categories"] == {}


def test_generate_monthly_report_only_income(setup_test_files):
    """Test report with only income transactions"""
    add_transaction("2024-01-15", "income", "salary", 3000.00)
    add_transaction("2024-01-20", "income", "bonus", 500.00)
    
    report = generate_monthly_report("2024-01")
    
    assert report["income"] == 3500.00
    assert report["expenses"] == 0.0
    assert report["balance"] == 3500.00


def test_generate_monthly_report_only_expenses(setup_test_files):
    """Test report with only expense transactions"""
    add_transaction("2024-01-15", "expense", "rent", 1000.00)
    add_transaction("2024-01-16", "expense", "food", 200.00)
    
    report = generate_monthly_report("2024-01")
    
    assert report["income"] == 0.0
    assert report["expenses"] == 1200.00
    assert report["balance"] == -1200.00


def test_generate_monthly_report_filters_by_month(setup_test_files):
    """Test that report only includes transactions from specified month"""
    add_transaction("2024-01-15", "income", "salary", 3000.00)
    add_transaction("2024-02-15", "income", "salary", 3000.00)
    add_transaction("2024-01-20", "expense", "food", 200.00)
    
    report = generate_monthly_report("2024-01")
    
    assert report["income"] == 3000.00
    assert report["expenses"] == 200.00