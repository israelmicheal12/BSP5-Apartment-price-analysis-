
# Data Cleaning and Combining Datasets 2020-2025


# Import Pandas to read, clean, and combine Excel data.
import pandas as pd

# Import Path to work with folders and file paths.
from pathlib import Path

# Import re for extracting numbers from price ranges.
import re


# STEP 1: DEFINE THE PROJECT FOLDERS

# __file__ is the location of this Python script.
#
# .resolve() gets its full path.
# .parent gets the folder containing this script (src).
# .parent.parent gets the project folder (BSP 5).
#
# This makes the script work even if the terminal
# is opened from a different folder.
project_folder = Path(__file__).resolve().parent.parent

# Folder containing the original Excel files.
raw_folder = project_folder / "Datasets" / "raw"

# Folder where we will save the cleaned dataset.
processed_folder = project_folder / "Datasets" / "processed"

# Create the processed folder if it does not exist.
#
# parents=True creates missing parent folders.
# exist_ok=True prevents an error if the folder exists.
processed_folder.mkdir(parents=True, exist_ok=True)


# STEP 2: DEFINE A FUNCTION TO CLEAN PRICE RANGES

def extract_price_range(value):
    """
    Convert a price range into two numerical values.

    Example:
        "3978 € - 6831 €"

    Returns:
        (3978.0, 6831.0)

    Missing or invalid values return:
        (NaN, NaN)
    """

    # pd.isna() checks whether the value is missing.
    if pd.isna(value):
        return (float("nan"), float("nan"))

    # Convert the value into a string.
    text = str(value).strip()

    # An asterisk represents a suppressed price.
    # We must not interpret it as zero.
    if text == "*" or text == "":
        return (float("nan"), float("nan"))

    # Remove currency symbols and non-breaking spaces.
    text = text.replace("€", "")
    text = text.replace("\u00a0", " ")
    text = text.replace("\u202f", " ")

    # Extract the two numbers separated by a hyphen.
    #
    # \d+ means one or more digits.
    # [\d\s]* allows additional digits and spaces.
    # \s* allows optional whitespace.
    #
    # re.fullmatch() requires the entire string to match.
    match = re.fullmatch(
        r"\s*([\d\s]+)\s*-\s*([\d\s]+)\s*",
        text
    )

    # If the text does not match the expected format,
    # treat the price range as missing.
    if match is None:
        return (float("nan"), float("nan"))

    # Remove spaces inside the extracted numbers.
    minimum_text = match.group(1).replace(" ", "")
    maximum_text = match.group(2).replace(" ", "")

    # Convert the extracted text into decimal numbers.
    minimum_price = float(minimum_text)
    maximum_price = float(maximum_text)

    # Check that the minimum is not greater than the maximum.
    if minimum_price > maximum_price:
        raise ValueError(
            f"Invalid price range: {value}"
        )

    return (minimum_price, maximum_price)



# STEP 3: CREATE A LIST TO STORE ALL YEARS


# We will store one cleaned DataFrame for each year.
all_years = []


# STEP 4: READ AND CLEAN EACH EXCEL FILE

# range(2020, 2026) generates:
# 2020, 2021, 2022, 2023, 2024, 2025.
for year in range(2020, 2026):

    # Construct the path to the current Excel file.
    file_path = raw_folder / f"{year}.xls"

    # Check that the file exists before reading it.
    if not file_path.exists():
        raise FileNotFoundError(
            f"Excel file not found: {file_path}"
        )

    # Identify the correct header row.
    #
    # The 2020 file uses row position 13.
    # The other files use row position 10.
    if year == 2020:
        header_row = 13
    else:
        header_row = 10

    # Read the Excel file into a DataFrame.
    df = pd.read_excel(
        file_path,
        header=header_row
    )

    
    # STEP 5: KEEP ONLY COMMUNE RECORDS

    # Based on our inspection:
    #
    # 2020-2022 contain 102 commune rows.
    # 2023-2025 contain 100 commune rows.
    if year <= 2022:
        expected_communes = 102
    else:
        expected_communes = 100

    # Select the commune rows using iloc.
    #
    # .copy() creates an independent DataFrame.
    df = df.iloc[:expected_communes].copy()

    # Confirm that the expected number of rows was found.
    if len(df) != expected_communes:
        raise ValueError(
            f"Unexpected number of commune rows in {year}"
        )

   
    # STEP 6: REMOVE THE EMPTY COLUMN

    # Remove the first unnamed column.
    df = df.drop(columns=["Unnamed: 0"])

    
    # STEP 7: RENAME THE COLUMNS

    # A dictionary maps old column names to new names.
    df = df.rename(columns={
        "Commune": "commune",
        "Nombre de ventes": "existing_sales",
        "Prix moyen au m²": "existing_price_m2",
        "Fourchette de prix au m²": "existing_price_range",
        "Nombre de VEFA": "vefa_sales",
        "Prix moyen au m².1": "vefa_price_m2",
        "Fourchette de prix au m².1": "vefa_price_range"
    })

    # Add the year column.
    df["year"] = year

    # STEP 8: CLEAN COMMUNE NAMES


    # Convert commune names into strings.
    #
    # .str.strip() removes unnecessary spaces
    # from the beginning and end of names.
    df["commune"] = df["commune"].astype("string").str.strip()

    # Check for missing commune names.
    if df["commune"].isna().any():
        raise ValueError(
            f"Missing commune names found in {year}"
        )

    # Check for duplicate commune names within one year.
    if df["commune"].duplicated().any():
        raise ValueError(
            f"Duplicate commune names found in {year}"
        )

    # STEP 9: CLEAN TRANSACTION COUNTS

    # These columns represent numbers of transactions.
    sales_columns = [
        "existing_sales",
        "vefa_sales"
    ]

    for column in sales_columns:

        # Convert the values into numbers.
        #
        # errors="raise" stops the program if a value
        # cannot be converted, allowing us to detect errors.
        df[column] = pd.to_numeric(
            df[column],
            errors="raise"
        )

        # Transaction counts must not be negative.
        if (df[column].dropna() < 0).any():
            raise ValueError(
                f"Negative transaction count in {year}: {column}"
            )

    # STEP 10: CLEAN AVERAGE PRICES
    

    # Identify the average price columns.
    price_columns = [
        "existing_price_m2",
        "vefa_price_m2"
    ]

    for column in price_columns:

        # Convert numeric values to numbers.
        #
        # "*" and other non-numeric entries become NaN.
        #
        # NaN represents missing information, not zero.
        df[column] = pd.to_numeric(
            df[column],
            errors="coerce"
        )

        # Published apartment prices must be positive.
        if (df[column].dropna() <= 0).any():
            raise ValueError(
                f"Invalid average price in {year}: {column}"
            )

    
    # STEP 11: CLEAN EXISTING APARTMENT PRICE RANGES
    

    # .apply() runs our function on every row
    # of the existing_price_range column.
    #
    # Each result contains a minimum and maximum price.
    existing_ranges = df["existing_price_range"].apply(
        extract_price_range
    )

    # Create separate minimum and maximum price columns.
    #
    # The first element [0] is the minimum.
    # The second element [1] is the maximum.
    df["existing_min_price_m2"] = existing_ranges.apply(
        lambda pair: pair[0]
    )

    df["existing_max_price_m2"] = existing_ranges.apply(
        lambda pair: pair[1]
    )

    # STEP 12: CLEAN VEFA PRICE RANGES


    # VEFA means Vente en l'État Futur d'Achèvement.
    #
    # These are apartments sold before their construction
    # is completed.
    vefa_ranges = df["vefa_price_range"].apply(
        extract_price_range
    )

    df["vefa_min_price_m2"] = vefa_ranges.apply(
        lambda pair: pair[0]
    )

    df["vefa_max_price_m2"] = vefa_ranges.apply(
        lambda pair: pair[1]
    )


    # STEP 13: REMOVE THE ORIGINAL TEXT PRICE RANGES
   

    # We have already extracted their numerical values.
    #
    # Keeping separate numerical columns makes
    # filtering, calculations, and charts easier.
    df = df.drop(columns=[
        "existing_price_range",
        "vefa_price_range"
    ])


    # STEP 14: ORGANIZE THE COLUMNS


    # Define the exact order of the final columns.
    column_order = [
        "year",
        "commune",
        "existing_sales",
        "existing_price_m2",
        "existing_min_price_m2",
        "existing_max_price_m2",
        "vefa_sales",
        "vefa_price_m2",
        "vefa_min_price_m2",
        "vefa_max_price_m2"
    ]

    # Reorder the DataFrame columns.
    df = df[column_order]

    # --------------------------------------------------------
    # STEP 15: STORE THE CLEANED YEAR
    # --------------------------------------------------------

    # Append the cleaned DataFrame to our list.
    all_years.append(df)

    # Print a confirmation message.
    print(f"Year {year}: {len(df)} commune records cleaned")


# STEP 16: COMBINE ALL SIX DATAFRAMES


# pd.concat() stacks the six DataFrames vertically.
#
# ignore_index=True resets the row numbering
# so that the combined dataset uses 0, 1, 2, ...
combined_df = pd.concat(
    all_years,
    ignore_index=True
)



# STEP 17: VALIDATE THE COMBINED DATASET


# Calculate the expected total number of rows.
expected_rows = (102 * 3) + (100 * 3)

# Check that the combined DataFrame has 606 rows.
if len(combined_df) != expected_rows:
    raise ValueError(
        f"Expected {expected_rows} rows, "
        f"but found {len(combined_df)}"
    )

# Check for duplicate commune-year combinations.
#
# A commune should appear only once in a given year.
duplicates = combined_df.duplicated(
    subset=["year", "commune"]
)

if duplicates.any():
    raise ValueError(
        "Duplicate commune-year records detected"
    )

# Check that no year or commune names are missing.
if combined_df[["year", "commune"]].isna().any().any():
    raise ValueError(
        "Missing year or commune values detected"
    )



# STEP 18: DISPLAY THE FINAL RESULTS


print("\n========== CLEANED DATASET ==========")

# Print the number of rows and columns.
print("Shape:", combined_df.shape)

# Display the first five rows.
print("\nFirst five rows:")
print(combined_df.head(5).to_string())

# Count records per year.
print("\nRows per year:")
print(
    combined_df["year"]
    .value_counts()
    .sort_index()
)

# Display the number of missing values in every column.
print("\nMissing values per column:")
print(combined_df.isna().sum())


# STEP 19: SAVE THE CLEANED DATASET AS CSV


# Define the output file location.
output_file = (
    processed_folder / "apartments_2020_2025.csv"
)

# Save the combined DataFrame.
#
# index=False prevents Pandas from saving row numbers.
#
# encoding="utf-8-sig" preserves accented characters
# and improves compatibility with Excel.
combined_df.to_csv(
    output_file,
    index=False,
    encoding="utf-8-sig"
)

print("\nDataset saved successfully!")
print("File location:", output_file)
print("Total rows:", len(combined_df))
print("Total columns:", len(combined_df.columns))
