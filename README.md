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
- `run_app.py` - another way to start the dashboard
- `src/clean_data.py` - reads and cleans the original Excel files
- `src/analyze_data.py` - compares prices and sales
- `src/price_changes.py` - calculates changes from 2020 to 2025
- `src/visualize_data.py` - creates a historical price chart
- `src/explore_data.py` - explores the original data
- `Datasets/raw/` - original Excel data
- `Datasets/processed/` - cleaned data and comparison table
- `figures/` - saved price trend graph

## How to run the dashboard

Install the Python packages:

```bash
python3 -m pip install -r requirements.txt
```

Then run:

```bash
python3 -m streamlit run app.py
```

The dashboard should open in your browser. You can also visit `http://localhost:8501`.

## Data source

Luxembourg open data portal: [Apartment sale prices by commune](https://data.public.lu/en/datasets/prix-de-vente-des-appartements-par-commune/).

The dashboard uses published commune-level statistics. The mean shown in the dashboard is an unweighted average of communes with published prices, not an official national apartment price.

## Work in progress

