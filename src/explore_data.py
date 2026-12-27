# Import Pandas to read and inspect Excel files.
import pandas as pd


# Loop through the six years: 2020, 2021, ..., 2025.
for year in range(2020, 2026):

    # Construct the file path for the current year.
    # Example: "Datasets/raw/2020.xls"
    file_path = f"Datasets/raw/{year}.xls"

    # Identify the row containing the column headings.
    #
    # The 2020 file uses row position 13.
    # The other files use row position 10.
    if year == 2020:
        header_row = 13
    else:
        header_row = 10

    # Read the Excel file into a Pandas DataFrame.
    #
    # header=header_row tells Pandas which row
    # should be used as the column headings.
    df = pd.read_excel(file_path, header=header_row)

    # Display the current year.
    print(f"\n========== YEAR {year} ==========")

    # Display the total number of rows and columns.
    #
    # df.shape returns (rows, columns).
    print("DataFrame shape:", df.shape)

    # Select the last 12 rows of the DataFrame.
    #
    # tail(12) returns the final 12 rows.
    #
    # We are interested in finding national averages,
    # transaction totals, blank rows, and source notes.
    last_rows = df.tail(12)

    # Display only three columns to make the output readable.
    #
    # Double square brackets select multiple columns.
    #
    # to_string() prints the selected table completely.
    print(
        last_rows[
            ["Commune", "Nombre de ventes", "Nombre de VEFA"]
        ].to_string()
    )
