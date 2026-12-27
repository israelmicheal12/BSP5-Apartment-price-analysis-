# BSP 5 - Apartment Prices in Luxembourg

This is my BSP 5 project. I am using apartment price data from Luxembourg's open data portal for the years 2020 to 2025.

The aim is to compare apartment prices between communes and see how the prices changed over time.

## What I have done so far

- Collected the Excel files for 2020 to 2025.
- Cleaned the files and combined them into one dataset using Pandas.
- Kept missing prices as missing values instead of replacing them with zero.
- Compared published apartment prices between communes.
- Calculated percentage price changes between 2020 and 2025.
- Made a Streamlit dashboard with year and apartment-type filters, charts, and tables.

The cleaned dataset contains 606 commune-year records and 10 columns. The 2020 to 2025 price change table includes 48 communes with published existing apartment prices in both years.

## Project files

- `app.py` - main Streamlit dashboard
- `src/clean_data.py` - reads and cleans the original Excel files
- `src/analyze_data.py` - compares prices and sales
- `src/price_changes.py` - calculates changes from 2020 to 2025
- `src/visualize_data.py` - creates a historical price chart
- `src/explore_data.py` - explores the original data
- `Datasets/raw/` - original Excel data
- `Datasets/processed/` - cleaned data and comparison table
- `figures/` - saved price trend graph

## How to run the dashboard

Open Terminal in the folder containing `app.py` and install the Python packages.

```bash
python3 -m pip install -r requirements.txt
```

You can now start the dashboard directly.

```bash
python3 app.py
```

The dashboard should open in your browser. Keep Terminal open while using it. Press Control+C to stop it.

You can also open `app.py` in IDLE and press F5. The original command `python3 -m streamlit run app.py` still works.

## Data source

Luxembourg open data portal: [Apartment sale prices by commune](https://data.public.lu/en/datasets/prix-de-vente-des-appartements-par-commune/).

The dashboard uses published commune-level statistics. The mean shown in the dashboard gives each commune with a published price the same weight. I also added the national average from the original Excel file so that you can see both figures.

## What I added to the dashboard

In the first version, I calculated the percentage change for existing apartments from 2020 to 2025. I updated the dashboard so I can choose any two years in that period. I can also check the price change for apartments sold before completion (VEFA).

For example, the average price per square metre for existing apartments in Wiltz went up by 27.63% from 2020 to 2025. When I change the starting year to 2022, the same comparison shows a drop of 14.15%.

I also added a table to compare existing and VEFA prices in the same commune, a chart showing the number of sales each year and an option to download the tables as CSV files.
