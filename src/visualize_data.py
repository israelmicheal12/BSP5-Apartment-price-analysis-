
# Visualizing Apartment Price Trends


import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# Find the project folder.
project_folder = Path(__file__).resolve().parent.parent

# Locate the cleaned CSV file.
csv_file = (
    project_folder
    / "Datasets"
    / "processed"
    / "apartments_2020_2025.csv"
)

# Load the dataset.
df = pd.read_csv(csv_file)


# STEP 1: SELECT COMMUNES TO COMPARE


# These communes will appear as separate lines on our chart.
selected_communes = [
    "Luxembourg-Ville",
    "Esch-sur-Alzette",
    "Bertrange",
    "Strassen",
    "Wiltz"
]

# isin() checks whether each commune name is in our list.
filtered_df = df[
    df["commune"].isin(selected_communes)
].copy()


# STEP 2: PREPARE THE DATA FOR VISUALIZATION


# pivot() transforms our data into a table where:
#
# - Each row represents a year.
# - Each column represents a commune.
# - Each cell contains the published average price/m².
#
# Missing prices remain NaN.
price_table = filtered_df.pivot(
    index="year",
    columns="commune",
    values="existing_price_m2"
)

# Sort the years chronologically.
price_table = price_table.sort_index()

print("\n========== PRICE TRENDS ==========")
print(price_table.round(2).to_string())


# STEP 3: CREATE A LINE CHART


# Create the chart and define its dimensions.
fig, ax = plt.subplots(figsize=(11, 6))

# Plot one line for each commune.
#
# marker="o" displays a circle at each yearly observation.
#
# Matplotlib automatically uses different colors.
price_table.plot(
    ax=ax,
    marker="o",
    linewidth=2
)

# Add a descriptive title.
ax.set_title(
    "Apartment Price Trends in Luxembourg (2020-2025)"
)

# Label the horizontal axis.
ax.set_xlabel("Year")

# Label the vertical axis.
ax.set_ylabel("Average Existing Apartment Price (€/m²)")

# Display all six years on the horizontal axis.
ax.set_xticks(range(2020, 2026))

# Add a grid to make the chart easier to read.
ax.grid(True, alpha=0.3)

# Display a legend identifying each commune.
ax.legend(title="Commune")

# Adjust spacing to prevent labels from being cut off.
fig.tight_layout()

# STEP 4: SAVE THE CHART


# Define the folder for generated figures.
figures_folder = project_folder / "figures"

# Create the folder if necessary.
figures_folder.mkdir(
    parents=True,
    exist_ok=True
)

# Define the output image filename.
output_file = figures_folder / "price_trends_2020_2025.png"

# Save a high-resolution image for the final report.
fig.savefig(
    output_file,
    dpi=300,
    bbox_inches="tight"
)

print("\nChart saved successfully!")
print("Location:", output_file)

# Open the chart in a window.
plt.show()
