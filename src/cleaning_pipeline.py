import pandas as pd
from pathlib import Path


# ============================================================
# PROJECT PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_DIR = BASE_DIR / "data" / "corrupted"
OUTPUT_DIR = BASE_DIR / "outputs"
REPORT_DIR = BASE_DIR / "reports"

CLEAN_FILE = OUTPUT_DIR / "clean_sales.csv"
ANOMALY_FILE = OUTPUT_DIR / "anomaly_log.csv"
REPORT_FILE = REPORT_DIR / "cleaning_report.txt"


# ============================================================
# REQUIRED COLUMNS
# ============================================================

REQUIRED_COLUMNS = [
    "InvoiceNo",
    "StockCode",
    "Description",
    "Quantity",
    "InvoiceDate",
    "UnitPrice",
    "CustomerID",
    "Country",
]


# ============================================================
# LOAD DATA
# ============================================================

def load_data(file_path):
    """Load an Excel file and validate required columns."""

    if not file_path.exists():
        raise FileNotFoundError(
            f"Input file not found: {file_path}"
        )

    try:
        df = pd.read_excel(file_path)

    except Exception as error:
        raise ValueError(
            f"Could not read Excel file: {file_path}\n"
            f"Error: {error}"
        )

    missing_columns = [
        column
        for column in REQUIRED_COLUMNS
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    return df


# ============================================================
# ANOMALY LOGGING
# ============================================================

def add_anomaly(
    anomalies,
    record_id,
    reason,
    action,
    input_file
):
    """Add one anomaly to the anomaly log."""

    anomalies.append(
        {
            "InputFile": input_file,
            "RecordID": record_id,
            "Reason": reason,
            "Action": action,
        }
    )


# ============================================================
# COUNTRY CLEANING
# ============================================================

def clean_country(df):
    """Standardize country names."""

    df["Country"] = (
        df["Country"]
        .astype("string")
        .str.strip()
    )

    df["Country"] = df["Country"].replace(
        {
            "UNITED KINGDOM": "United Kingdom",
            "united kingdom": "United Kingdom",
            " United Kingdom ": "United Kingdom",
        }
    )

    return df


# ============================================================
# NUMERIC NORMALIZATION
# ============================================================

def normalize_numeric_columns(
    df,
    anomalies,
    input_file
):
    """
    Convert Quantity, UnitPrice and CustomerID
    to numeric values.
    """

    numeric_columns = [
        "Quantity",
        "UnitPrice",
        "CustomerID",
    ]

    for column in numeric_columns:

        original_values = df[column].copy()

        converted = pd.to_numeric(
            original_values,
            errors="coerce"
        )

        invalid_mask = (
            original_values.notna()
            & converted.isna()
        )

        for index in df[invalid_mask].index:
            add_anomaly(
                anomalies,
                df.loc[index, "InvoiceNo"],
                f"Invalid {column}",
                "Flagged",
                input_file
            )

        df[column] = converted

    print("\nNumeric normalization:")

    for column in numeric_columns:
        print(
            f"{column}: "
            f"{df[column].dtype}"
        )

    return df


# ============================================================
# DATE NORMALIZATION
# ============================================================

def normalize_dates(
    df,
    anomalies,
    input_file
):
    """
    Convert InvoiceDate to datetime.
    Invalid dates are flagged.
    """

    original_values = df["InvoiceDate"].copy()

    converted = pd.to_datetime(
        original_values,
        errors="coerce"
    )

    invalid_mask = (
        original_values.notna()
        & converted.isna()
    )

    invalid_count = invalid_mask.sum()

    for index in df[invalid_mask].index:
        add_anomaly(
            anomalies,
            df.loc[index, "InvoiceNo"],
            "Invalid InvoiceDate",
            "Flagged",
            input_file
        )

    df["InvoiceDate"] = converted

    print("\nDate normalization:")
    print(
        f"Invalid InvoiceDate values found: "
        f"{invalid_count}"
    )
    print(
        f"InvoiceDate data type: "
        f"{df['InvoiceDate'].dtype}"
    )

    return df


# ============================================================
# NEGATIVE UNIT PRICE
# ============================================================

def clean_unit_price(
    df,
    anomalies,
    input_file
):
    """Reject records with negative unit prices."""

    invalid_prices = df["UnitPrice"] < 0

    invalid_count = invalid_prices.sum()

    for index in df[invalid_prices].index:
        add_anomaly(
            anomalies,
            df.loc[index, "InvoiceNo"],
            "Negative UnitPrice",
            "Rejected",
            input_file
        )

    print(
        f"\nInvalid negative prices found: "
        f"{invalid_count}"
    )

    df = df[~invalid_prices].copy()

    print(
        f"Rows after price cleaning: "
        f"{len(df)}"
    )

    return df


# ============================================================
# DUPLICATE REMOVAL
# ============================================================

def remove_duplicates(
    df,
    anomalies,
    input_file
):
    """Remove exact duplicate records."""

    duplicate_mask = df.duplicated()

    duplicate_count = duplicate_mask.sum()

    print(
        f"\nDuplicate rows found: "
        f"{duplicate_count}"
    )

    for index in df[duplicate_mask].index:

        add_anomaly(
            anomalies,
            df.loc[index, "InvoiceNo"],
            "Exact duplicate record",
            "Rejected",
            input_file
        )

    df = df.drop_duplicates().copy()

    print(
        f"Rows after duplicate cleaning: "
        f"{len(df)}"
    )

    return df


# ============================================================
# MISSING VALUE HANDLING
# ============================================================

def handle_missing_values(
    df,
    anomalies,
    input_file
):
    """Handle missing values according to the cleaning policy."""

    # --------------------------------------------------------
    # Missing StockCode
    # --------------------------------------------------------

    missing_stockcode = df["StockCode"].isna()

    for index in df[missing_stockcode].index:

        add_anomaly(
            anomalies,
            df.loc[index, "InvoiceNo"],
            "Missing StockCode",
            "Rejected",
            input_file
        )

    df = df[~missing_stockcode].copy()

    # --------------------------------------------------------
    # Missing Description
    # --------------------------------------------------------

    missing_description = df["Description"].isna()

    for index in df[missing_description].index:

        add_anomaly(
            anomalies,
            df.loc[index, "InvoiceNo"],
            "Missing Description",
            "Flagged",
            input_file
        )

    # --------------------------------------------------------
    # Missing CustomerID
    # --------------------------------------------------------

    missing_customer = df["CustomerID"].isna()

    for index in df[missing_customer].index:

        add_anomaly(
            anomalies,
            df.loc[index, "InvoiceNo"],
            "Missing CustomerID",
            "Flagged",
            input_file
        )

    print(
        f"\nMissing StockCode found: "
        f"{missing_stockcode.sum()}"
    )

    print(
        f"Missing Description found: "
        f"{missing_description.sum()}"
    )

    print(
        f"Missing CustomerID found: "
        f"{missing_customer.sum()}"
    )

    print(
        f"Rows after missing-value handling: "
        f"{len(df)}"
    )

    return df


# ============================================================
# NEGATIVE QUANTITY
# ============================================================

def flag_negative_quantities(
    df,
    anomalies,
    input_file
):
    """
    Flag negative quantities as returns or cancellations.

    They are retained because negative quantities can represent
    legitimate retail returns.
    """

    negative_quantity = df["Quantity"] < 0

    negative_count = negative_quantity.sum()

    for index in df[negative_quantity].index:

        add_anomaly(
            anomalies,
            df.loc[index, "InvoiceNo"],
            "Negative Quantity (Return/Cancellation)",
            "Flagged",
            input_file
        )

    print(
        f"\nNegative quantities found: "
        f"{negative_count}"
    )

    return df


# ============================================================
# FINAL DATA TYPE VALIDATION
# ============================================================

def validate_data_types(df):
    """Validate important output data types."""

    if not pd.api.types.is_numeric_dtype(
        df["Quantity"]
    ):
        raise ValueError(
            "Validation failed: Quantity is not numeric."
        )

    if not pd.api.types.is_numeric_dtype(
        df["UnitPrice"]
    ):
        raise ValueError(
            "Validation failed: UnitPrice is not numeric."
        )

    if not pd.api.types.is_datetime64_any_dtype(
        df["InvoiceDate"]
    ):
        raise ValueError(
            "Validation failed: InvoiceDate is not datetime."
        )

    print("Numeric data type check: PASSED")
    print("Date data type check: PASSED")


# ============================================================
# FINAL VALIDATION
# ============================================================

def validate_results(
    original_rows,
    final_rows,
    anomaly_df,
    cleaned_df
):
    """Validate that the cleaning results are consistent."""

    rejected_count = (
        anomaly_df["Action"]
        .eq("Rejected")
        .sum()
        if not anomaly_df.empty
        else 0
    )

    expected_final_rows = (
        original_rows - rejected_count
    )

    # --------------------------------------------------------
    # Row reconciliation
    # --------------------------------------------------------

    if final_rows == expected_final_rows:

        print("\nRow reconciliation: PASSED")

        print(
            f"{original_rows} = "
            f"{final_rows} retained + "
            f"{rejected_count} rejected"
        )

    else:

        raise ValueError(
            "Row reconciliation failed: "
            f"Original={original_rows}, "
            f"Final={final_rows}, "
            f"Rejected={rejected_count}"
        )

    # --------------------------------------------------------
    # Required columns
    # --------------------------------------------------------

    missing_columns = [
        column
        for column in REQUIRED_COLUMNS
        if column not in cleaned_df.columns
    ]

    if missing_columns:

        raise ValueError(
            "Cleaned data is missing required columns: "
            f"{missing_columns}"
        )

    print(
        "Required columns check: PASSED"
    )

    # --------------------------------------------------------
    # Negative prices
    # --------------------------------------------------------

    negative_prices_remaining = (
        cleaned_df["UnitPrice"] < 0
    ).sum()

    if negative_prices_remaining > 0:

        raise ValueError(
            "Validation failed: negative "
            "UnitPrice values remain."
        )

    print(
        "Negative UnitPrice check: PASSED"
    )

    # --------------------------------------------------------
    # Data types
    # --------------------------------------------------------

    validate_data_types(
        cleaned_df
    )

    # --------------------------------------------------------
    # Negative quantities
    # --------------------------------------------------------

    negative_quantities = (
        cleaned_df["Quantity"] < 0
    ).sum()

    print(
        f"Negative quantities retained: "
        f"{negative_quantities}"
    )

    print(
        "Pipeline validation: PASSED"
    )


# ============================================================
# PROCESS ONE FILE
# ============================================================

def process_file(
    file_path,
    anomalies
):
    """Clean one Excel input file."""

    input_file = file_path.name

    print("\n" + "=" * 60)

    print(
        f"Processing file: "
        f"{input_file}"
    )

    print("=" * 60)

    # --------------------------------------------------------
    # Load
    # --------------------------------------------------------

    df = load_data(
        file_path
    )

    original_rows = len(df)

    print(
        f"Original rows: "
        f"{original_rows}"
    )

    print(
        f"Original columns: "
        f"{len(df.columns)}"
    )

    # --------------------------------------------------------
    # Cleaning sequence
    # --------------------------------------------------------

    df = normalize_numeric_columns(
        df,
        anomalies,
        input_file
    )

    df = normalize_dates(
        df,
        anomalies,
        input_file
    )

    df = clean_country(
        df
    )

    df = clean_unit_price(
        df,
        anomalies,
        input_file
    )

    df = remove_duplicates(
        df,
        anomalies,
        input_file
    )

    df = handle_missing_values(
        df,
        anomalies,
        input_file
    )

    df = flag_negative_quantities(
        df,
        anomalies,
        input_file
    )

    return df, original_rows


# ============================================================
# MAIN PIPELINE
# ============================================================

def main():

    # --------------------------------------------------------
    # Create output directories
    # --------------------------------------------------------

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    REPORT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    # --------------------------------------------------------
    # Find input files
    # --------------------------------------------------------

    input_files = sorted(
        INPUT_DIR.glob("*.xlsx")
    )

    if not input_files:

        raise FileNotFoundError(
            "No Excel input files were found in: "
            f"{INPUT_DIR}"
        )

    print(
        f"Input files found: "
        f"{len(input_files)}"
    )

    # --------------------------------------------------------
    # Storage
    # --------------------------------------------------------

    cleaned_datasets = []

    anomalies = []

    total_original_rows = 0

    # --------------------------------------------------------
    # Process every input file
    # --------------------------------------------------------

    for file_path in input_files:

        cleaned_df, original_rows = process_file(
            file_path,
            anomalies
        )

        cleaned_datasets.append(
            cleaned_df
        )

        total_original_rows += (
            original_rows
        )

    # --------------------------------------------------------
    # Combine cleaned datasets
    # --------------------------------------------------------

    final_df = pd.concat(
        cleaned_datasets,
        ignore_index=True
    )

    # --------------------------------------------------------
    # Create anomaly dataframe
    # --------------------------------------------------------

    anomaly_df = pd.DataFrame(
        anomalies
    )

    # --------------------------------------------------------
    # Validate
    # --------------------------------------------------------

    validate_results(
        total_original_rows,
        len(final_df),
        anomaly_df,
        final_df
    )

    # --------------------------------------------------------
    # Save cleaned data
    # --------------------------------------------------------

    final_df.to_csv(
        CLEAN_FILE,
        index=False
    )

    # --------------------------------------------------------
    # Save anomaly log
    # --------------------------------------------------------

    if not anomaly_df.empty:

        anomaly_df.to_csv(
            ANOMALY_FILE,
            index=False
        )

    else:

        pd.DataFrame(
            columns=[
                "InputFile",
                "RecordID",
                "Reason",
                "Action"
            ]
        ).to_csv(
            ANOMALY_FILE,
            index=False
        )

    # --------------------------------------------------------
    # Anomaly summary
    # --------------------------------------------------------

    if not anomaly_df.empty:

        anomaly_summary = (
            anomaly_df["Reason"]
            .value_counts()
            .to_string()
        )

    else:

        anomaly_summary = (
            "No anomalies detected."
        )

    # --------------------------------------------------------
    # Additional statistics
    # --------------------------------------------------------

    negative_quantity_count = (
        final_df["Quantity"] < 0
    ).sum()

    missing_description_remaining = (
        final_df["Description"].isna()
    ).sum()

    missing_customer_remaining = (
        final_df["CustomerID"].isna()
    ).sum()

    invalid_date_remaining = (
        final_df["InvoiceDate"].isna()
    ).sum()

    # --------------------------------------------------------
    # Create report
    # --------------------------------------------------------

    report = f"""
RETAIL SALES CLEANING PIPELINE REPORT
=====================================

Number of input files:
{len(input_files)}

Input files:
{chr(10).join(file.name for file in input_files)}

Total original rows:
{total_original_rows}

Final retained rows:
{len(final_df)}

Rejected rows:
{total_original_rows - len(final_df)}

Total anomaly records:
{len(anomaly_df)}


ANOMALY SUMMARY
---------------

{anomaly_summary}


DATA TYPE VALIDATION
--------------------

Quantity:
{final_df["Quantity"].dtype}

UnitPrice:
{final_df["UnitPrice"].dtype}

InvoiceDate:
{final_df["InvoiceDate"].dtype}


REMAINING FLAGGED VALUES
------------------------

Missing Description:
{missing_description_remaining}

Missing CustomerID:
{missing_customer_remaining}

Invalid InvoiceDate:
{invalid_date_remaining}

Negative quantities retained:
{negative_quantity_count}


VALIDATION
----------

Row reconciliation:
PASSED

Required columns:
PASSED

Numeric data types:
PASSED

Date data type:
PASSED

Negative UnitPrice check:
PASSED

Negative quantities retained:
{negative_quantity_count}

Pipeline validation:
PASSED


OUTPUT FILES
------------

Cleaned data:
{CLEAN_FILE}

Anomaly log:
{ANOMALY_FILE}

Cleaning report:
{REPORT_FILE}


CLEANING POLICY
---------------

Negative UnitPrice:
Rejected because negative sales prices are considered invalid
for this cleaning pipeline.

Exact duplicate records:
Rejected.

Missing StockCode:
Rejected because StockCode is required for reliable
product-level analysis.

Missing Description:
Flagged but retained.

Missing CustomerID:
Flagged but retained because the transaction can still
be useful for sales analysis.

Negative Quantity:
Flagged but retained because negative quantities can represent
legitimate returns or cancellations.

Invalid dates:
Flagged.

Country values:
Whitespace and known capitalization variations were standardized.

The raw input files were not modified.


REPRODUCIBILITY
---------------

The pipeline processes all Excel files located in:

{INPUT_DIR}

The same pipeline can be rerun on the same input files
without modifying the raw source data.

The pipeline completed successfully.
"""

    # --------------------------------------------------------
    # Save report
    # --------------------------------------------------------

    REPORT_FILE.write_text(
        report.strip(),
        encoding="utf-8"
    )

    # --------------------------------------------------------
    # Final console output
    # --------------------------------------------------------

    print("\n" + "=" * 60)

    print(
        "ALL INPUT FILES PROCESSED SUCCESSFULLY"
    )

    print("=" * 60)

    print(
        f"Total input files: "
        f"{len(input_files)}"
    )

    print(
        f"Total original rows: "
        f"{total_original_rows}"
    )

    print(
        f"Final retained rows: "
        f"{len(final_df)}"
    )

    print(
        f"Total anomalies recorded: "
        f"{len(anomaly_df)}"
    )

    print("\nAnomaly summary:")

    print(
        anomaly_summary
    )

    print("\nOutput files created:")

    print(
        f"Clean data: "
        f"{CLEAN_FILE}"
    )

    print(
        f"Anomaly log: "
        f"{ANOMALY_FILE}"
    )

    print(
        f"Report: "
        f"{REPORT_FILE}"
    )


# ============================================================
# RUN PROGRAM
# ============================================================

if __name__ == "__main__":
    main()