# Automated Retail & Sales Cleaning Pipeline

## 1. Project Overview

This project develops an automated data-cleaning pipeline for retail sales data using Python and Pandas.

Retail businesses often receive sales records from different sources, with problems such as missing values, duplicate transactions, inconsistent country names, invalid prices, and incorrect data types.

The purpose of this project is to transform messy retail data into a clean, structured, and analysis-ready dataset while maintaining an audit trail of all cleaning decisions.

## 2. Project Objectives

- Load and process multiple Excel sales files.
- Identify and handle missing values.
- Detect and remove exact duplicate records.
- Identify invalid negative unit prices.
- Normalize numeric and date columns.
- Standardize inconsistent country names.
- Record anomalies and cleaning actions.
- Generate clean output files and an automated cleaning report.
- Validate the pipeline using automated tests.

## 3. Dataset Information

**Dataset:** Online Retail Dataset

**Source:** UCI Machine Learning Repository

**Dataset URL:** https://archive.ics.uci.edu/dataset/352/online-retail

**License:** Creative Commons Attribution 4.0 International (CC BY 4.0).

The original dataset contains 541,909 transaction records from a UK-based online retail business.

### Dataset Columns

- InvoiceNo
- StockCode
- Description
- Quantity
- InvoiceDate
- UnitPrice
- CustomerID
- Country

## 4. Test Data

Two smaller corrupted test datasets were created from samples of the original dataset.

The test files contain deliberately introduced data-quality issues, including:

- Missing product identifiers.
- Missing customer IDs.
- Missing product descriptions.
- Inconsistent country names.
- Negative quantities.
- Negative unit prices.
- Duplicate records.

These modifications were introduced for testing purposes and are not changes to the original UCI dataset.

## 5. Project Structure

```text
Retail_Sales_Cleaning_Pipeline/
│
├── Data/
│   ├── Raw/
│   └── corrupted/
│
├── outputs/
│   ├── clean_sales.csv
│   └── anomaly_log.csv
│
├── reports/
│   └── cleaning_report.txt
│
├── src/
│   ├── cleaning_pipeline.py
│   └── create_corrupted_data.py
│
├── tests/
│   └── test_cleaning_pipeline.py
│
├── .gitignore
├── requirements.txt
└── README.md
```

## 6. Technologies Used

- Python 3
- Pandas
- OpenPyXL
- Pathlib
- Regular Expressions
- Logging
- Pytest

## 7. Data Cleaning Policies

| Data Issue | Cleaning Decision |
|---|---|
| Exact duplicate records | Removed |
| Missing StockCode | Rejected |
| Missing Description | Flagged and retained |
| Missing CustomerID | Flagged and retained |
| Negative UnitPrice | Rejected |
| Negative Quantity | Flagged and retained |
| Inconsistent country names | Standardized |
| Numeric values | Converted to numeric types |
| InvoiceDate | Converted to datetime |

Negative quantities were retained because they may represent legitimate product returns or cancellations.

Missing customer IDs and descriptions were retained to avoid unnecessary loss of potentially useful transaction records.

No currency conversion was performed.

## 8. Pipeline Workflow

The pipeline follows these steps:

1. Discover input Excel files.
2. Load and inspect the data.
3. Validate required columns.
4. Normalize numeric columns.
5. Normalize date values.
6. Standardize country names.
7. Identify invalid negative prices.
8. Remove exact duplicate records.
9. Handle missing values according to defined policies.
10. Flag negative quantities.
11. Validate the cleaned dataset.
12. Export clean data, anomaly logs, and a cleaning report.

## 9. How to Run the Project

### Step 1: Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### Step 2: Navigate into the project folder

```bash
cd Retail_Sales_Cleaning_Pipeline
```

### Step 3: Install dependencies

```bash
py -m pip install -r requirements.txt
```

### Step 4: Download the original dataset

Download the Online Retail dataset from the UCI Machine Learning Repository and place the Excel file inside:

```text
Data/Raw/
```

### Step 5: Run the cleaning pipeline

```bash
py src/cleaning_pipeline.py
```

### Step 6: Run automated tests

```bash
py -m pytest
```

## 10. Project Results

The pipeline successfully processed two corrupted Excel files.

| Metric | Result |
|---|---:|
| Total input files | 2 |
| Original records | 502 |
| Retained records | 487 |
| Rejected records | 15 |
| Total anomaly records | 157 |
| Automated tests passed | 9 |

### Anomaly Summary

| Anomaly | Count |
|---|---:|
| Missing CustomerID | 112 |
| Negative Quantity | 21 |
| Missing Description | 9 |
| Missing StockCode | 8 |
| Negative UnitPrice | 5 |
| Exact duplicate records | 2 |
| **Total** | **157** |

The pipeline passed its row-reconciliation and data-type validation checks.

**Row reconciliation:**

502 original records = 487 retained records + 15 rejected records.

## 11. Generated Outputs

The pipeline generates three main outputs:

**clean_sales.csv:** Contains the cleaned, analysis-ready sales records.

**anomaly_log.csv:** Records detected anomalies, their reasons, and the actions taken.

**cleaning_report.txt:** Provides a summary of input files, processing counts, and cleaning decisions.

## 12. Testing and Validation

Nine automated tests were implemented using Pytest.

The tests cover:

1. Missing input files.
2. Missing required columns.
3. Negative unit prices.
4. Duplicate records.
5. Valid date conversion.
6. Invalid date detection.
7. Numeric column conversion.
8. Data type validation.
9. Invalid numeric values.

**Test result: 9 passed.**

## 13. Limitations

- The test datasets are relatively small samples of the original dataset.
- The pipeline currently processes Excel input files.
- Currency conversion is not implemented.
- Ambiguous dates and invalid numeric values are flagged rather than guessed.
- Negative quantities are retained because they may represent returns or cancellations.

## 14. Ethical Considerations

The project prioritizes data integrity and transparency.

Records are not automatically modified where the correct value cannot be established confidently. Instead, questionable records are documented in the anomaly log.

The original dataset is