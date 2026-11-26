import sys
from pathlib import Path

import pandas as pd
import pytest


# Add the src folder to Python's import path
BASE_DIR = Path(__file__).resolve().parent.parent
SRC_DIR = BASE_DIR / "src"

sys.path.insert(0, str(SRC_DIR))


from cleaning_pipeline import (
    load_data,
    clean_unit_price,
    remove_duplicates,
    normalize_dates,
    normalize_numeric_columns,
    validate_data_types,
)


# ============================================================
# TEST 1: MISSING FILE
# ============================================================

def test_missing_file():

    missing_file = BASE_DIR / "data" / "corrupted" / "does_not_exist.xlsx"

    with pytest.raises(FileNotFoundError):
        load_data(missing_file)


# ============================================================
# TEST 2: MALFORMED COLUMN
# ============================================================

def test_missing_required_column(tmp_path):

    test_file = tmp_path / "bad_file.xlsx"

    df = pd.DataFrame(
        {
            "InvoiceNo": [1001],
            "StockCode": ["ABC"],
            "Quantity": [2],
            "InvoiceDate": ["01/01/2011"],
            "UnitPrice": [10.0],
            "CustomerID": [12345],
            "Country": ["United Kingdom"],
        }
    )

    df.to_excel(
        test_file,
        index=False
    )

    with pytest.raises(ValueError):
        load_data(test_file)


# ============================================================
# TEST 3: NEGATIVE SALE PRICE
# ============================================================

def test_negative_unit_price_is_removed():

    df = pd.DataFrame(
        {
            "InvoiceNo": ["1001", "1002"],
            "UnitPrice": [10.0, -5.0],
        }
    )

    anomalies = []

    cleaned = clean_unit_price(
        df,
        anomalies,
        "test_file.xlsx"
    )

    assert len(cleaned) == 1

    assert cleaned["UnitPrice"].iloc[0] == 10.0

    assert len(anomalies) == 1

    assert anomalies[0]["Reason"] == "Negative UnitPrice"

    assert anomalies[0]["Action"] == "Rejected"


# ============================================================
# TEST 4: DUPLICATE INVOICE RECORD
# ============================================================

def test_duplicate_record_is_removed():

    df = pd.DataFrame(
        {
            "InvoiceNo": ["1001", "1001"],
            "StockCode": ["ABC", "ABC"],
            "Quantity": [2, 2],
            "UnitPrice": [10.0, 10.0],
        }
    )

    anomalies = []

    cleaned = remove_duplicates(
        df,
        anomalies,
        "test_file.xlsx"
    )

    assert len(cleaned) == 1

    assert len(anomalies) == 1

    assert anomalies[0]["Reason"] == "Exact duplicate record"

    assert anomalies[0]["Action"] == "Rejected"


# ============================================================
# TEST 5: DATE CONVERSION
# ============================================================

def test_date_conversion():

    df = pd.DataFrame(
        {
            "InvoiceNo": ["1001", "1002"],
            "InvoiceDate": [
                "12/01/2011 08:26",
                "12/01/2011 09:00",
            ],
        }
    )

    anomalies = []

    cleaned = normalize_dates(
        df,
        anomalies,
        "test_file.xlsx"
    )

    assert pd.api.types.is_datetime64_any_dtype(
        cleaned["InvoiceDate"]
    )

    assert len(anomalies) == 0


# ============================================================
# TEST 6: INVALID DATE
# ============================================================

def test_invalid_date_is_flagged():

    df = pd.DataFrame(
        {
            "InvoiceNo": ["1001"],
            "InvoiceDate": ["not-a-real-date"],
        }
    )

    anomalies = []

    cleaned = normalize_dates(
        df,
        anomalies,
        "test_file.xlsx"
    )

    assert pd.isna(
        cleaned["InvoiceDate"].iloc[0]
    )

    assert len(anomalies) == 1

    assert anomalies[0]["Reason"] == "Invalid InvoiceDate"

    assert anomalies[0]["Action"] == "Flagged"


# ============================================================
# TEST 7: NUMERIC CONVERSION
# ============================================================

def test_numeric_columns_are_converted():

    df = pd.DataFrame(
        {
            "InvoiceNo": ["1001", "1002"],
            "Quantity": ["5", "10"],
            "UnitPrice": ["20.50", "30.00"],
            "CustomerID": ["12345", "67890"],
        }
    )

    anomalies = []

    cleaned = normalize_numeric_columns(
        df,
        anomalies,
        "test_file.xlsx"
    )

    assert pd.api.types.is_numeric_dtype(
        cleaned["Quantity"]
    )

    assert pd.api.types.is_numeric_dtype(
        cleaned["UnitPrice"]
    )

    assert pd.api.types.is_numeric_dtype(
        cleaned["CustomerID"]
    )

    assert len(anomalies) == 0


# ============================================================
# TEST 8: DATA TYPE VALIDATION
# ============================================================

def test_data_types_are_valid():

    df = pd.DataFrame(
        {
            "Quantity": [1, 2],
            "UnitPrice": [10.0, 20.0],
            "InvoiceDate": pd.to_datetime(
                [
                    "2011-01-01",
                    "2011-01-02",
                ]
            ),
        }
    )

    validate_data_types(df)


# ============================================================
# TEST 9: INVALID NUMERIC VALUE
# ============================================================

def test_invalid_numeric_value_is_flagged():

    df = pd.DataFrame(
        {
            "InvoiceNo": ["1001"],
            "Quantity": ["invalid"],
            "UnitPrice": ["10.50"],
            "CustomerID": ["12345"],
        }
    )

    anomalies = []

    cleaned = normalize_numeric_columns(
        df,
        anomalies,
        "test_file.xlsx"
    )

    assert pd.isna(
        cleaned["Quantity"].iloc[0]
    )

    assert len(anomalies) == 1

    assert anomalies[0]["Reason"] == "Invalid Quantity"

    assert anomalies[0]["Action"] == "Flagged"