#imort libraries
# Use the same Python installation for IDLE and the dashboard.
import sys
from importlib.util import find_spec

if __name__ == "__main__":
    packages = ["streamlit", "pandas", "altair"]
    missing = [name for name in packages if find_spec(name) is None]
    if missing:
        print("Install the missing libraries in Terminal, then open the app again.")
        print(f'"{sys.executable}" -m pip install "streamlit>=1.46" pandas altair xlrd')
        raise SystemExit(1)


# pandas is used to read, filter, and analyze data.
import pandas as pd

# streamlit is used to create the interactive dashboard.
import streamlit as st

# path helps to locate files inside the project folder.
from pathlib import Path

# BytesIO lets Pandas read a file from memory.
from io import BytesIO

# Altair keeps the bars in the same order as the price rankings.
import altair as alt

# If we run this file in IDLE or with python3, start Streamlit first.
# When Streamlit runs the file again, the dashboard opens only once.
if __name__ == "__main__" and not st.runtime.exists():
    import time
    import webbrowser
    from threading import Thread
    from urllib.request import urlopen
    from streamlit.web import cli

    def open_dashboard():
        # Streamlit chooses the next port if the usual one is busy.
        for attempt in range(150):
            time.sleep(0.1)
            if not st.runtime.exists():
                continue

            port = st.get_option("server.port")
            address = f"http://127.0.0.1:{port}"

            # Wait until the server is ready before opening the browser.
            try:
                with urlopen(address + "/_stcore/health", timeout=1) as response:
                    if response.read(10).strip() == b"ok":
                        webbrowser.open(address)
                        return
            except OSError:
                continue

        print("Open the local address shown above in your browser.")

    # Start on this computer without the first time email question.
    # We open the browser ourselves once the dashboard is ready.
    options = [
        "--server.address=127.0.0.1",
        "--server.headless=true",
        "--browser.gatherUsageStats=false"
    ]
    if not any(arg.startswith("--server.headless") for arg in sys.argv[1:]):
        Thread(target=open_dashboard, daemon=True).start()

    sys.argv = ["streamlit", "run", str(Path(__file__).resolve()), *options, *sys.argv[1:]]
    cli.main()


# Configure the dashboard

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

# Locate and load the dataset

# __file__ refers to the current Python file (app.py).
# .resolve() gets its absolute path.
# .parent gives the folder containing app.py.
project_folder = Path(__file__).resolve().parent

# Construct the path to the cleaned dataset.
csv_file = (
    project_folder
    / "Datasets"
    / "processed"
    / "apartments_2020_2025.csv"
)

# We calculate price changes from this file using the selected years.
# The separate price_changes_2020_2025.csv file only covers one period.

# @st.cache_data stores the loaded data temporarily.
# A new version of the file will be read when its contents change.
@st.cache_data
def load_data(file_contents):

    # An asterisk or an empty price cell means the price was not published.
    data = pd.read_csv(BytesIO(file_contents), na_values=["*"])

    # Check that we opened the correct CSV file.
    columns = [
        "year", "commune", "existing_sales", "existing_price_m2",
        "vefa_sales", "vefa_price_m2"
    ]
    missing = [column for column in columns if column not in data]
    if missing:
        raise ValueError("Missing columns: " + ", ".join(missing))

    data["commune"] = data["commune"].astype("string").str.strip()
    if data.empty or data["commune"].fillna("").eq("").any():
        raise ValueError("Check the commune names in the CSV file.")

    # Each commune should appear only once in the same year.
    if not data["year"].isin(range(2020, 2026)).all():
        raise ValueError("The years should be between 2020 and 2025.")
    data["year"] = data["year"].astype(int)
    if data.duplicated(["year", "commune"]).any():
        raise ValueError("A commune appears twice in the same year.")

    # A sales count can be zero. A published price must be positive.
    for category in ["existing", "vefa"]:
        sales = category + "_sales"
        price = category + "_price_m2"
        counts = pd.to_numeric(data[sales])
        if counts.isna().any() or (counts < 0).any() or (counts % 1 != 0).any():
            raise ValueError(f"Check the transaction counts in {sales}.")
        data[sales] = counts.astype(int)
        data[price] = pd.to_numeric(data[price])
        prices = data[price].dropna()
        if (prices <= 0).any() or (prices == float("inf")).any():
            raise ValueError(f"Check the prices in {price}.")

    return data


# Load the main apartment dataset.
try:
    if csv_file.is_file():
        df = load_data(csv_file.read_bytes())
    else:
        # This also allows the dashboard to work if app.py was moved.
        st.info("Choose apartments_2020_2025.csv from Datasets/processed.")
        uploaded_file = st.file_uploader("Open the cleaned apartment data", type="csv")
        if uploaded_file is None:
            st.stop()
        df = load_data(uploaded_file.getvalue())

except (OSError, ValueError, OverflowError) as error:
    st.error(f"Could not read the cleaned apartment data. {error}")
    st.info("Run python3 src/clean_data.py in the project folder to create the CSV file.")
    st.stop()

# Create sidebar filters

st.sidebar.header("Dashboard Filters")

# Get the available years and sort them from newest to oldest.
available_years = sorted(
    df["year"].unique(),
    reverse=True
)

# Create a dropdown menu for selecting a year.
selected_year = st.sidebar.selectbox(
    "Select a year",
    options=available_years,
    key="year"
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
# Keep the selected apartment type visible when the sidebar is closed.
st.caption(f"Selected category: {apartment_type}")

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

        average_price_text = f"€{average_price:,.2f}/m²"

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


# The workbook gives a separate national average below the commune rows.
# The dashboard can still run with just the cleaned CSV.
@st.cache_data
def read_national_price(workbook, category):
    sheet = pd.read_excel(BytesIO(workbook), header=None, engine="xlrd")
    national_row = sheet[sheet[1] == "Moyenne nationale"]

    # Column D is for existing apartments and column G is for VEFA.
    column = 3 if category == "existing_price_m2" else 6
    return float(national_row.iloc[0, column])


workbook_file = project_folder / "Datasets" / "raw" / f"{selected_year}.xls"
if csv_file.is_file() and workbook_file.is_file():
    try:
        national_price = read_national_price(workbook_file.read_bytes(), price_column)
        if 0 < national_price < float("inf"):
            st.caption(
                f"National average in the original workbook for {selected_year} "
                f"({apartment_type}): €{national_price:,.2f}/m²."
            )
    except (ImportError, OSError, ValueError, IndexError, KeyError, TypeError):
        st.caption("The national average could not be read from the Excel file.")


# Display the prices in the same order as the ranking.
# Otherwise the chart may sort commune names alphabetically.
def show_ranking(data, column, label, maximum=None):

    # Use the same price scale for the two price charts.
    scale = alt.Scale(zero=True)
    if maximum is not None:
        scale = alt.Scale(domain=[0, float(maximum)])

    chart = alt.Chart(data).mark_bar().encode(
        x=alt.X("commune:N", sort=data["commune"].tolist(), title=None,
                axis=alt.Axis(labelAngle=-35)),
        y=alt.Y(column + ":Q", title=label, scale=scale),
        tooltip=[
            alt.Tooltip("commune:N", title="Commune"),
            alt.Tooltip(column + ":Q", title=label, format=",.2f")
        ]
    ).properties(height=285)

    st.altair_chart(chart)


# Most expensive communes

# nlargest(10, column) selects the 10 highest values.
top_10 = price_data.nlargest(
    10,
    price_column
)

# Some years have fewer than ten published VEFA prices.
if top_10.empty:
    st.info("No prices were published for this selection.")

else:
    st.subheader(
        f"{len(top_10)} Most Expensive Communes — {selected_year}"
    )

    highest_price = price_data[price_column].max()
    show_ranking(top_10, price_column, "Price (€/m²)", highest_price)


# Least expensive communes

# If there are ten or fewer prices, the first chart already shows them all.
if len(price_data) > 10:

    st.subheader(
        f"10 Least Expensive Communes — {selected_year}"
    )

    # nsmallest() selects the 10 lowest values.
    bottom_10 = price_data.nsmallest(
        10,
        price_column
    )

    show_ranking(bottom_10, price_column, "Price (€/m²)", highest_price)


# Allow the user to download the records shown in each table.
def download_csv(table, name):

    # Keep the original values and the accents in commune names.
    st.download_button(
        "Download CSV",
        data=table.to_csv(index=False).encode("utf-8-sig"),
        file_name=name + ".csv",
        mime="text/csv",
        key=name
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

    # Sort the years and keep a gap when a price is missing.
    trend_table = trend_table.reindex(range(2020, 2026))

    if trend_table.isna().all().all():
        st.info("No prices were published for this selection. The sales are shown below.")

    else:
        # Put each commune and year on a separate row for the chart.
        chart_data = trend_table.reset_index().melt(
            id_vars="year",
            var_name="commune",
            value_name="price"
        )

        # A missing year starts a new line segment.
        # This prevents the chart from drawing a line across a missing price.
        chart_data["segment"] = (
            chart_data["price"].isna()
            .groupby(chart_data["commune"]).cumsum()
        )

        chart = alt.Chart(chart_data.dropna(subset=["price"])).mark_line(
            point=True
        ).encode(
            x=alt.X("year:O", title="Year", axis=alt.Axis(labelAngle=0),
                    scale=alt.Scale(domain=list(range(2020, 2026)))),
            # Leave enough space on the left for prices like 12,000.
            y=alt.Y(
                "price:Q",
                title="Price (€/m²)",
                scale=alt.Scale(zero=False),
                axis=alt.Axis(format=",.0f", minExtent=60, labelPadding=6, tickCount=6)
            ),
            color=alt.Color("commune:N", title=None, legend=alt.Legend(orient="bottom")),
            detail="segment:N",
            tooltip=["commune:N", "year:O", alt.Tooltip("price:Q", title="€/m²", format=",.3f")]
        ).properties(
            height=380,
            padding=alt.Padding(left=20, right=10, top=10, bottom=5),
            autosize=alt.AutoSizeParams(type="fit", contains="padding", resize=True)
        )

        st.altair_chart(chart)
        st.caption("A gap means that no price was available for that year.")

    # Keep the sales count when the price is missing.
    history_table = trend_data[
        ["year", "commune", price_column, sales_column]
    ].copy()
    history_table.columns = ["Year", "Commune", "Price (€/m²)", "Transactions"]

    with st.expander("View prices and sales for the selected communes"):
        st.dataframe(history_table, hide_index=True)
        download_csv(history_table, price_column + "_history")


else:

    st.info(
        "Select at least one commune to display price trends."
    )


# Price change analysis

st.divider()

st.subheader("Price Change Analysis")

# The year selected in the sidebar is the last year.
earlier_years = sorted(
    year for year in available_years if year < selected_year
)

if not earlier_years:

    st.info("Select a later year in the sidebar to compare two years.")

else:

    # Reset the starting year if the user chooses an earlier end year.
    if st.session_state.get("start_year") not in earlier_years:
        st.session_state["start_year"] = earlier_years[0]

    start_year = st.selectbox(
        "Select the starting year",
        options=earlier_years,
        key="start_year"
    )

    st.write(f"{apartment_type} from {start_year} to {selected_year}")

    # Keep the same apartment type for both years.
    columns = ["commune", price_column, sales_column]
    start_data = df[df["year"] == start_year][columns]
    end_data = year_data[columns]

    # Match the communes by name, as in src/price_changes.py.
    changes_df = pd.merge(
        start_data,
        end_data,
        on="commune",
        how="inner",
        validate="one_to_one",
        suffixes=("_start", "_end")
    )

    # Give the price and sales columns a shorter name for each year.
    changes_df = changes_df.rename(columns={
        price_column + "_start": "start_price",
        price_column + "_end": "end_price",
        sales_column + "_start": "start_sales",
        sales_column + "_end": "end_sales"
    })

    # Only compare communes with a price in both years.
    valid_changes = changes_df.dropna(
        subset=["start_price", "end_price"]
    ).copy()

    # Divide the price difference by the starting price.
    valid_changes["change_eur_m2"] = (
        valid_changes["end_price"] - valid_changes["start_price"]
    )
    valid_changes["change_percent"] = (
        valid_changes["change_eur_m2"] / valid_changes["start_price"]
    ) * 100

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

    # Check the sign before selecting the largest changes.
    increases = valid_changes[
        valid_changes["change_percent"] > 0
    ]
    decreases = valid_changes[
        valid_changes["change_percent"] < 0
    ]
    unchanged = len(valid_changes) - len(increases) - len(decreases)

    st.write(
        f"{len(increases)} increases, {len(decreases)} decreases, "
        f"{unchanged} unchanged."
    )

    # Some years have only a few VEFA prices.
    # A slider needs at least two different choices.
    maximum = min(30, max(len(increases), len(decreases)))
    number_of_communes = 1

    if maximum > 1:
        number_of_communes = st.slider(
            "Maximum number of communes per chart",
            min_value=1,
            max_value=maximum,
            value=min(10, maximum)
        )

    if valid_changes.empty:
        st.info("No commune has a published price in both years.")

    else:

        # Largest price increases

        st.write("### Largest Price Increases")

        # Select the communes with the largest increases.
        largest_increases = increases.head(
            number_of_communes
        )

        if not largest_increases.empty:

            show_ranking(largest_increases, "change_percent", "Price Change (%)")

        else:

            st.info("No price increases are available.")


        # Largest price decreases

        st.write("### Largest Price Decreases")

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

            show_ranking(largest_decreases, "change_percent", "Price Change (%)")

        else:

            st.info("No price decreases are available.")


        # Complete price comparison table

        st.write("### Complete Price Comparison")

        # Rename the columns to make the table easier to understand.
        comparison_table = valid_changes.rename(
            columns={
                "commune": "Commune",
                "start_price": f"Price {start_year} (€/m²)",
                "start_sales": f"Sales {start_year}",
                "end_price": f"Price {selected_year} (€/m²)",
                "end_sales": f"Sales {selected_year}",
                "change_eur_m2": "Change (€/m²)",
                "change_percent": "Price Change (%)"
            }
        )

        # Display the full comparison table.
        st.dataframe(
            comparison_table,
            hide_index=True,
            column_config={
                "Price Change (%)": st.column_config.NumberColumn(format="%.2f")
            }
        )

        download_csv(comparison_table, f"{price_column}_{start_year}_{selected_year}")

        st.caption(
            "Each change compares two annual averages for the same commune. "
            "Different apartments may have been sold in the two years."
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
    hide_index=True
)


download_csv(display_data, f"{price_column}_communes_{selected_year}")


# Compare existing and VEFA apartments

st.divider()
st.subheader(f"Existing and VEFA Apartments — {selected_year}")

# Use the same communes for both averages so the comparison is fairer.
paired = year_data.dropna(
    subset=["existing_price_m2", "vefa_price_m2"]
).copy()

if paired.empty:
    st.info("No commune has both prices for this year.")

else:
    # A positive difference means that the VEFA price was higher.
    paired["difference"] = paired["vefa_price_m2"] - paired["existing_price_m2"]
    higher = int((paired["difference"] > 0).sum())

    st.write(
        f"{len(paired)} communes have both prices. "
        f"The VEFA price was higher in {higher} of them."
    )

    left, middle, right = st.columns(3)
    left.metric("Existing mean", f"€{paired['existing_price_m2'].mean():,.2f}/m²")
    middle.metric("VEFA mean", f"€{paired['vefa_price_m2'].mean():,.2f}/m²")
    right.metric("Mean difference", f"€{paired['difference'].mean():,.2f}/m²")

    st.caption(
        "The difference is the VEFA price minus the existing price. "
        "These averages only include communes with both prices."
    )

    paired_table = paired[[
        "commune", "existing_price_m2", "vefa_price_m2", "difference",
        "existing_sales", "vefa_sales"
    ]].copy()

    paired_table.columns = [
        "Commune", "Existing (€/m²)", "VEFA (€/m²)", "Difference (€/m²)",
        "Existing sales", "VEFA sales"
    ]
    st.dataframe(paired_table, hide_index=True)
    download_csv(paired_table, f"existing_and_vefa_{selected_year}")


# Compare transactions by year

st.divider()
st.subheader("Apartment Transactions (2020–2025)")

# Group the complete dataset by year. Keep sales even if a price is missing.
transactions = df.groupby("year")[["existing_sales", "vefa_sales"]].sum()
transactions.columns = ["Existing", "VEFA"]
transactions["Total"] = transactions["Existing"] + transactions["VEFA"]

# Show separate bars for the two apartment types.
sales_chart = transactions[["Existing", "VEFA"]].copy()
sales_chart.index = sales_chart.index.astype(str)
st.bar_chart(sales_chart, stack=False, x_label="Year", y_label="Transactions")

st.caption("Both apartment types are shown for every year, regardless of the sidebar selection.")
sales_table = transactions.rename_axis("Year").reset_index()
st.dataframe(sales_table, hide_index=True)
download_csv(sales_table, "apartment_transactions")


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
    "A price is only published when a commune has at least ten qualifying "
    "sales in that category. All sales count towards the total. Missing values "
    "are excluded from price rankings and comparisons."
)

st.markdown(
    "[View the original Excel files on Luxembourg’s open data portal]"
    "(https://data.public.lu/en/datasets/prix-de-vente-des-appartements-par-commune/)"
)

st.caption(
    "BSP 5 — Luxembourg Apartment Price Analysis | "
    "Data period: 2020–2025"
)
