
import pandas as pd
from pathlib import Path


# --------------------------------------------------
# File locations
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

RAW_FILE = (
    BASE_DIR / "data" / "raw" / "Online Retail.xlsx"
)

OUTPUT_DIR = (
    BASE_DIR / "data" / "corrupted"
)

OUTPUT_FILE_1 = (
    OUTPUT_DIR / "messy_retail_test.xlsx"
)

OUTPUT_FILE_2 = (
    OUTPUT_DIR / "messy_retail_test_2.xlsx"
)


# --------------------------------------------------
# Load original data
# --------------------------------------------------

df = pd.read_excel(RAW_FILE)


# --------------------------------------------------
# Create first corrupted dataset
# --------------------------------------------------

messy = df.sample(
    n=300,
    random_state=42
).copy()

# Add one exact duplicate
duplicate_rows = messy.iloc[[50]].copy()

messy = pd.concat(
    [messy, duplicate_rows],
    ignore_index=True
)

# Missing values
messy.loc[0:4, "StockCode"] = None
messy.loc[5:9, "CustomerID"] = None
messy.loc[10:14, "Description"] = None

# Inconsistent country names
messy.loc[15:19, "Country"] = " United Kingdom "
messy.loc[20:24, "Country"] = "UNITED KINGDOM"

# Invalid negative quantities
messy.loc[25:27, "Quantity"] = -5

# Invalid negative prices
messy.loc[28:30, "UnitPrice"] = -10


# --------------------------------------------------
# Create second corrupted dataset
# --------------------------------------------------

messy_2 = df.sample(
    n=200,
    random_state=100
).copy()

# Add one exact duplicate
duplicate_rows_2 = messy_2.iloc[[30]].copy()

messy_2 = pd.concat(
    [messy_2, duplicate_rows_2],
    ignore_index=True
)

# Missing values
messy_2.loc[0:2, "StockCode"] = None
messy_2.loc[3:5, "Description"] = None
messy_2.loc[6:10, "CustomerID"] = None

# Inconsistent country names
messy_2.loc[11:14, "Country"] = " united kingdom "
messy_2.loc[15:18, "Country"] = "UNITED KINGDOM"

# Negative quantities
messy_2.loc[20:22, "Quantity"] = -2

# Negative prices
messy_2.loc[23:24, "UnitPrice"] = -5


# --------------------------------------------------
# Create output folder
# --------------------------------------------------

OUTPUT_DIR.mkdir(
    parents=True,
    exist_ok=True
)


# --------------------------------------------------
# Save files
# --------------------------------------------------

messy.to_excel(
    OUTPUT_FILE_1,
    index=False
)

messy_2.to_excel(
    OUTPUT_FILE_2,
    index=False
)


# --------------------------------------------------
# Display results
# --------------------------------------------------

print("Corrupted datasets created successfully.")

print()
print(f"First file rows: {len(messy)}")
print(f"First file: {OUTPUT_FILE_1}")

print()
print(f"Second file rows: {len(messy_2)}")
print(f"Second file: {OUTPUT_FILE_2}")
