
# BSP 5 - Apartment Price Changes 2020 - 2025
import pandas as pd
from pathlib import Path

# Locate the project directory.
project_folder = Path(__file__).resolve().parent.parent

# Locate the cleaned CSV dataset.
csv_file = (
    project_folder
    / "Datasets"
    / "processed"
    / "apartments_2020_2025.csv"
)

# Load the dataset.
df = pd.read_csv(csv_file)


# STEP 1: SELECT 2020 AND 2025


# Keep only the columns needed for this comparison.
columns = [
    "commune",
    "existing_price_m2",
    "existing_sales"
]

# Select records from 2020.
df_2020 = df[df["year"] == 2020][columns].copy()

# Select records from 2025.
df_2025 = df[df["year"] == 2025][columns].copy()

# Rename the columns so we can distinguish the years.
df_2020 = df_2020.rename(columns={
    "existing_price_m2": "price_2020",
    "existing_sales": "sales_2020"
})

df_2025 = df_2025.rename(columns={
    "existing_price_m2": "price_2025",
    "existing_sales": "sales_2025"
})


# STEP 2: MATCH COMMUNES BETWEEN THE TWO YEARS


# merge() joins the DataFrames using commune names.
#
# how="inner" keeps only commune names present
# in both datasets.
comparison = pd.merge(
    df_2020,
    df_2025,
    on="commune",
    how="inner",
    validate="one_to_one"
)

print("Communes matched by name:", len(comparison))


# STEP 3: KEEP COMMUNES WITH PUBLISHED PRICES


# A valid price change requires prices in both years.
comparison = comparison.dropna(
    subset=["price_2020", "price_2025"]
).copy()

# Check that the starting price is positive.
comparison = comparison[
    comparison["price_2020"] > 0
].copy()

print(
    "Communes with prices in both years:",
    len(comparison)
)


# STEP 4: CALCULATE PERCENTAGE CHANGES


# Calculate the difference in euros per square meter.
comparison["change_eur_m2"] = (
    comparison["price_2025"]
    - comparison["price_2020"]
)

# Calculate the percentage change.
comparison["change_percent"] = (
    comparison["change_eur_m2"]
    / comparison["price_2020"]
) * 100


# STEP 5: DISPLAY THE LARGEST INCREASES


# Only include communes where the price went up.
increases = comparison[comparison["change_percent"] > 0]
largest_increases = increases.sort_values(
    by="change_percent",
    ascending=False
).head(10)

print("\n========== LARGEST PRICE INCREASES ==========")

print(
    largest_increases[
        [
            "commune",
            "price_2020",
            "price_2025",
            "change_percent"
        ]
    ].round(2).to_string(index=False)
)


# STEP 6: DISPLAY THE LARGEST DECREASES


# Only include communes where the price went down.
# If four prices fell, the list should have four rows.
decreases = comparison[comparison["change_percent"] < 0]
largest_decreases = decreases.sort_values(
    by="change_percent",
    ascending=True
).head(10)

print("\n========== LARGEST PRICE DECREASES ==========")

print(
    largest_decreases[
        [
            "commune",
            "price_2020",
            "price_2025",
            "change_percent"
        ]
    ].round(2).to_string(index=False)
)


# STEP 7: SAVE THE COMPARISON


output_file = (
    project_folder
    / "Datasets"
    / "processed"
    / "price_changes_2020_2025.csv"
)

comparison.to_csv(
    output_file,
    index=False,
    encoding="utf-8-sig"
)

print("\nPrice comparison saved:", output_file)
print("Analysis completed successfully!")
