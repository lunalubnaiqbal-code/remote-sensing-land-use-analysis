import matplotlib
matplotlib.use("Agg")

import pandas as pd
import matplotlib.pyplot as plt
import os
def analyze_land_use(file_path):

    data = pd.read_csv(file_path)

    print("\nREMOTE SENSING AND LAND USE ANALYSIS")
    print("====================================")

    print("\nDataset:")
    print(data.head())

    print("\nLand Use Distribution:")

    land_counts = data["Land_Use"].value_counts()
    print(land_counts)

    os.makedirs("static", exist_ok=True)

    plt.figure(figsize=(9, 5))
    land_counts.plot(kind="bar")

    plt.title("Land Use Distribution")
    plt.xlabel("Land Use Type")
    plt.ylabel("Number of Areas")

    plt.tight_layout()
    plt.savefig("static/land_use_chart.png")
    plt.close()

    year_data = pd.crosstab(
        data["Year"],
        data["Land_Use"]
    )

    print("\nYear-wise Land Use Analysis:")
    print(year_data)

    year_data.plot(
        kind="bar",
        figsize=(9, 5)
    )

    plt.title("Year-wise Land Use Comparison")
    plt.xlabel("Year")
    plt.ylabel("Number of Areas")

    plt.xticks(rotation=0)
    plt.tight_layout()

    plt.savefig("static/year_wise_chart.png")
    plt.close()

    print("\nBoth charts generated successfully!")
