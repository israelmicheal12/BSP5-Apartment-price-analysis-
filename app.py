
# imort libraries
# Pandas is used to read, filter, and analyze data.
import pandas as pd

# Streamlit is used to create the interactive dashboard.
import streamlit as st

# Path helps to locate files inside the project folder.
from pathlib import Path

# configure the dashboard

# Configure the browser tab and dashboard layout.
# This must be the first Streamlit command.
st.set_page_config(
    page_title="Luxembourg Apartment Prices",
    page_icon="🏠",
    layout="wide"
)

# Display the main heading.
st.title("🏠 Luxembourg Apartment Price Analysis")

st.write(
    "Explore apartment prices, sales, and historical trends "
    "across Luxembourg's communes from 2020 to 2025."
)

#Locate and load the dataset

# __file__ refers to the current Python file (app.py).
# .resolve() gets its absolute path.
# .parent gives the folder containing app.py.
project_folder = Path(__file__).resolve().parent

# Construct the path to our cleaned dataset.
csv_file = (
    project_folder
    / "Datasets"
    / "processed"
    / "apartments_2020_2025.csv"
)

# Construct the path to our price comparison dataset.
changes_file = (
    project_folder
    / "Datasets"
    / "processed"
    / "price_changes_2020_2025.csv"
)


# @st.cache_data stores the loaded data temporarily.
# This prevents Streamlit from reading the same CSV file
# every time the user changes a dashboard filter.
@st.cache_data
def load_data(file_path):

    # Read the CSV file and return a Pandas DataFrame.
    return pd.read_csv(file_path)


# Load the main apartment dataset.
df = load_data(csv_file)

# Load the 2020–2025 price comparison dataset.
changes_df = load_data(changes_file)

#Create sidebar filters 


st.sidebar.header("Dashboard Filters")

# Get the available years and sort them from newest to oldest.
available_years = sorted(
    df["year"].unique(),
    reverse=True
)

# Create a dropdown menu for selecting a year.
selected_year = st.sidebar.selectbox(
    "Select a year",
    options=available_years
)

# Create radio buttons for selecting apartment type.
apartment_type = st.sidebar.radio(
    "Apartment type",
    options=[
        "Existing apartments",
        "VEFA apartments"
    ]
)

# Select the appropriate columns based on apartment type.
#
# Existing apartments are previously constructed properties.
# VEFA refers to apartments sold before completion
# (Vente en l'État Futur d'Achèvement).
if apartment_type == "Existing apartments":

    price_column = "existing_price_m2"
    sales_column = "existing_sales"

else:

    price_column = "vefa_price_m2"
    sales_column = "vefa_sales"

# Filter the data by year

# Keep only records belonging to the selected year.
year_data = df[
    df["year"] == selected_year
].copy()

# Remove records without published apartment prices.
#
# dropna() removes rows containing missing values in
# the specified column.
#
# Missing prices do not mean the apartment price is zero.
price_data = year_data.dropna(
    subset=[price_column]
).copy()


# Market overview 

st.subheader(f"Market Overview — {selected_year}")

# Divide the dashboard into three columns.
col1, col2, col3 = st.columns(3)

# First metric: number of apartment transactions.
with col1:

    total_transactions = int(
        year_data[sales_column].sum()
    )

    st.metric(
        label="Total Transactions",
        value=f"{total_transactions:,}"
    )


# Second metric: communes with published prices.
with col2:

    published_communes = len(price_data)

    st.metric(
        label="Communes with Published Prices",
        value=published_communes
    )


# Third metric: arithmetic mean of published commune prices.
with col3:

    average_price = price_data[price_column].mean()

    if pd.notna(average_price):

        average_price_text = f"€{average_price:,.0f}/m²"

    else:

        average_price_text = "N/A"

    st.metric(
        label="Mean of Published Commune Prices",
        value=average_price_text
    )


st.caption(
    "The mean shown above is the unweighted average of "
    "communes with published prices. It is not an official "
    "national average apartment price."
)


#Most expensice communes


st.subheader(
    f"10 Most Expensive Communes — {selected_year}"
)

# nlargest(10, column) selects the 10 highest values.
top_10 = price_data.nlargest(
    10,
    price_column
)

# Set commune names as chart labels.
top_10_chart = top_10.set_index("commune")

# Display the price chart.
st.bar_chart(
    top_10_chart[price_column],
    y_label="Price (€/m²)"
)



# Least expensive communes


st.subheader(
    f"10 Least Expensive Communes — {selected_year}"
)

# nsmallest() selects the 10 lowest values.
bottom_10 = price_data.nsmallest(
    10,
    price_column
)

bottom_10_chart = bottom_10.set_index("commune")

st.bar_chart(
    bottom_10_chart[price_column],
    y_label="Price (€/m²)"
)



# Historical price trends
st.subheader("Historical Price Trends (2020–2025)")

st.write(
    "Select one or more communes to compare their "
    "apartment prices over time."
)

# Get all unique commune names.
communes = sorted(
    df["commune"].dropna().unique()
)

# Choose three communes as the default selection.
default_communes = [
    name
    for name in [
        "Luxembourg-Ville",
        "Esch-sur-Alzette",
        "Strassen"
    ]
    if name in communes
]

# Create a multiselect widget.
selected_communes = st.multiselect(
    "Select communes to compare",
    options=communes,
    default=default_communes
)

# Only display a chart when at least one commune is selected.
if selected_communes:

    # Keep records for the selected communes.
    trend_data = df[
        df["commune"].isin(selected_communes)
    ].copy()

    # Reshape the DataFrame for the line chart.
    #
    # Each row represents one year.
    # Each column represents one commune.
    # Each value represents the price per square metre.
    trend_table = trend_data.pivot(
        index="year",
        columns="commune",
        values=price_column
    )

    # Sort years chronologically.
    trend_table = trend_table.sort_index()

    # Display the line chart.
    st.line_chart(
        trend_table,
        x_label="Year",
        y_label="Price (€/m²)"
    )

else:

    st.info(
        "Select at least one commune to display price trends."
    )



# Price change analysis 2020 – 2025


st.divider()

st.subheader("Price Change Analysis (2020–2025)")

st.write(
    "Compare the percentage change in existing-apartment "
    "prices between 2020 and 2025."
)

# The price_changes_2020_2025.csv file was created
# earlier by our src/price_changes.py script.
#
# It contains:
# commune, price_2020, price_2025, change_percent

# Remove records where percentage change is missing.
valid_changes = changes_df.dropna(
    subset=["change_percent"]
).copy()

# Sort by percentage change, largest first.
valid_changes = valid_changes.sort_values(
    by="change_percent",
    ascending=False
)

# Show how many communes can be compared.
st.metric(
    label="Communes with Comparable Prices",
    value=len(valid_changes)
)

# Allow the user to choose how many communes to display.
number_of_communes = st.slider(
    "Number of communes to display",
    min_value=5,
    max_value=min(30, len(valid_changes)),
    value=10
)


# Largest price increases  

st.write("### Largest Price Increases")

# Keep only communes with positive percentage changes.
increases = valid_changes[
    valid_changes["change_percent"] > 0
]

# Select the communes with the largest increases.
largest_increases = increases.head(
    number_of_communes
)

if not largest_increases.empty:

    st.bar_chart(
        largest_increases.set_index("commune")[
            "change_percent"
        ],
        y_label="Price Change (%)"
    )

else:

    st.info("No price increases are available.")



# largest price decreases 


st.write("### Largest Price Decreases")

# Keep only communes with negative percentage changes.
decreases = valid_changes[
    valid_changes["change_percent"] < 0
]

# Sort from the largest decrease to the smallest decrease.
decreases = decreases.sort_values(
    by="change_percent",
    ascending=True
)

# Select the communes with the largest decreases.
largest_decreases = decreases.head(
    number_of_communes
)

if not largest_decreases.empty:

    st.bar_chart(
        largest_decreases.set_index("commune")[
            "change_percent"
        ],
        y_label="Price Change (%)"
    )

else:

    st.info("No price decreases are available.")



#complet price comparision table  
st.write("### Complete Price Comparison")

# Rename the columns to make the table easier to understand.
comparison_table = valid_changes.rename(
    columns={
        "commune": "Commune",
        "price_2020": "Price 2020 (€/m²)",
        "price_2025": "Price 2025 (€/m²)",
        "change_percent": "Price Change (%)"
    }
)

# Display the full comparison table.
st.dataframe(
    comparison_table,
    use_container_width=True,
    hide_index=True
)

st.caption(
    "This comparison uses existing-apartment prices only. "
    "A commune is included only when its price is published "
    "in both 2020 and 2025. Price changes are based on "
    "annual observed sales, not the repeated sale of "
    "identical apartments."
)

# Commune data table 

st.divider()

st.subheader(f"Commune Data — {selected_year}")

# Keep the relevant columns for the selected apartment type.
display_data = year_data[
    [
        "commune",
        price_column,
        sales_column
    ]
].copy()

# Rename columns for display.
display_data = display_data.rename(
    columns={
        "commune": "Commune",
        price_column: "Price (€/m²)",
        sales_column: "Transactions"
    }
)

# Display the data table.
st.dataframe(
    display_data,
    use_container_width=True,
    hide_index=True
)


# Dataset information 


st.divider()

st.subheader("About the Dataset")

st.write(
    "This dashboard analyzes apartment sales across "
    "Luxembourg's communes between 2020 and 2025."
)

st.write(
    "The analysis includes existing apartments, "
    "VEFA apartments, transaction counts, "
    "prices per square metre, and historical changes."
)

st.info(
    "Some prices are missing because they were not "
    "published in the original dataset. Missing values "
    "are excluded from price rankings and comparisons, "
    "rather than treated as zero."
)

st.caption(
    "BSP 5 — Luxembourg Apartment Price Analysis | "
    "Data period: 2020–2025"
)
