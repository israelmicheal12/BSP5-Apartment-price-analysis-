# ============================================================
# BSP 5 - Analysis of Apartment Prices in Luxembourg
# Data Analysis: Part 1
#
# Research questions:
# 1. Which communes have the highest apartment prices?
# 2. Which communes have the lowest apartment prices?
# 3. Which communes have the most apartment sales?
#
# Period: 2020-2025
# Initial analysis year: 2025



# Import Pandas for working with tabular data.
import pandas as pd

# Import Path for working with file paths.
from pathlib import Path


# step  1 locate the cleaned dataset  
# __file__ refers to the location of this Python file.
#
# .resolve() gives its absolute path.
#
# .parent gives the src folder.
#
# .parent.parent gives the BSP 5 project folder.
project_folder = Path(__file__).resolve().parent.parent

# Construct the path to our cleaned CSV file.
csv_file = (
    project_folder
    / "Datasets"
    / "processed"
    / "apartments_2020_2025.csv"
)

# Check that the file exists.
if not csv_file.exists():
    raise FileNotFoundError(
        f"Cleaned dataset not found: {csv_file}"
    )


# STEP 2 Load the cleaned dataset 

# pd.read_csv() reads a CSV file into a DataFrame.
#
# A DataFrame is a table containing rows and columns.
df = pd.read_csv(csv_file)

# Print the number of rows and columns.
print("\n========== DATASET LOADED ==========")
print("Shape:", df.shape)

# Display the available column names.
print("\nColumns:")
print(list(df.columns))



# STEP 3 select the year 2025 


# df["year"] selects the year column.
#
# == 2025 checks which rows belong to 2025.
#
# df[...] keeps only rows where the condition is True.
#
# .copy() creates an independent DataFrame.
df_2025 = df[df["year"] == 2025].copy()

print("\n========== YEAR 2025 ==========")
print("Number of communes:", len(df_2025))



# STEP 4 Remove rows without published prices 

# Some communes have NaN instead of an average price.
#
# NaN means the price is missing or unpublished.
#
# We cannot rank communes by prices that are unavailable.
#
# dropna() removes rows with missing values in the
# specified column.
df_prices = df_2025.dropna(
    subset=["existing_price_m2"]
).copy()

print(
    "\nCommunes with published existing apartment prices:",
    len(df_prices)
)


# STEP 5 FIND THE 10 MOST EXPENSIVE COMMUNES


# sort_values() sorts the rows by a selected column.
#
# by="existing_price_m2":
# Sort by average price per square meter.
#
# ascending=False:
# Sort from highest price to lowest price.
#
# head(10):
# Keep only the first 10 rows.
top_10 = df_prices.sort_values(
    by="existing_price_m2",
    ascending=False
).head(10)

print("\n========== TOP 10 MOST EXPENSIVE COMMUNES ==========")

# Display the commune, average price, and sales count.
print(
    top_10[
        [
            "commune",
            "existing_price_m2",
            "existing_sales"
        ]
    ].to_string(index=False)
)

# STEP 6 FIND THE 10 LEAST EXPENSIVE COMMUNES


# ascending=True sorts prices from lowest to highest.
bottom_10 = df_prices.sort_values(
    by="existing_price_m2",
    ascending=True
).head(10)

print("\n========== TOP 10 LEAST EXPENSIVE COMMUNES ==========")

print(
    bottom_10[
        [
            "commune",
            "existing_price_m2",
            "existing_sales"
        ]
    ].to_string(index=False)
)


# STEP 7: FIND THE COMMUNES WITH THE MOST SALES


# Here we sort by transaction count rather than price.
#
# We use df_2025 instead of df_prices because transaction
# counts are available even when prices are unpublished.
most_sales = df_2025.sort_values(
    by="existing_sales",
    ascending=False
).head(10)

print("\n========== TOP 10 COMMUNES BY EXISTING APARTMENT SALES ==========")

print(
    most_sales[
        [
            "commune",
            "existing_sales",
            "existing_price_m2"
        ]
    ].to_string(index=False)
)


# STEP 8 CALCULATE TOTAL TRANSACTIONS


# sum() adds together all values in a column.

# This calculates the number of recorded existing
# apartment sales across all communes in 2025.
total_existing_sales = df_2025["existing_sales"].sum()

# Calculate the number of VEFA transactions.
total_vefa_sales = df_2025["vefa_sales"].sum()

# Calculate the combined transaction count.
total_sales = total_existing_sales + total_vefa_sales

print("\n========== TRANSACTION SUMMARY: 2025 ==========")

print("Existing apartment sales:", int(total_existing_sales))
print("VEFA apartment sales:", int(total_vefa_sales))
print("Total apartment sales:", int(total_sales))



# STEP 9 VERIFY THE ANALYSIS

# Check that we have exactly 100 commune records for 2025.
assert len(df_2025) == 100, (
    "Expected 100 commune records for 2025"
)

# Check that no missing prices entered our ranking.
assert top_10["existing_price_m2"].notna().all()
assert bottom_10["existing_price_m2"].notna().all()

print("\nAnalysis completed successfully!")
