
from flask import Flask, render_template, request, redirect, url_for, send_file
from analysis import analyze_land_use
import pandas as pd
import os

from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet

app = Flask(__name__)

DATA_FILE = "data/land_use.csv"


@app.route("/")
def home():

    data = pd.read_csv(DATA_FILE)

    counts = data["Land_Use"].value_counts().to_dict()

    total_records = len(data)
    total_regions = data["Area"].nunique()

    percentages = {
        land: round((count / total_records) * 100, 1)
        for land, count in counts.items()
    }

    analyze_land_use(DATA_FILE)

    return render_template(
        "index.html",
        counts=counts,
        total_records=total_records,
        total_regions=total_regions,
        percentages=percentages
    )


@app.route("/upload", methods=["POST"])
def upload():

    file = request.files.get("file")

    if not file or file.filename == "":
        return "Please select a CSV file."

    if not file.filename.lower().endswith(".csv"):
        return "Only CSV files are allowed."

    try:
        data = pd.read_csv(file)

        required_columns = ["Area", "Land_Use", "Year"]

        if data.empty or not all(
            column in data.columns for column in required_columns
        ):
            return "CSV must contain Area, Land_Use and Year columns."

        os.makedirs("data", exist_ok=True)
        data.to_csv(DATA_FILE, index=False)

        return redirect(url_for("home"))

    except Exception:
        return "Unable to read this CSV file."


@app.route("/download-report")
def download_report():

    data = pd.read_csv(DATA_FILE)

    counts = data["Land_Use"].value_counts()

    os.makedirs("reports", exist_ok=True)

    pdf_path = "reports/land_use_report.pdf"

    document = SimpleDocTemplate(
        pdf_path,
        pagesize=A4
    )

    styles = getSampleStyleSheet()

    content = []

    content.append(
        Paragraph("Remote Sensing and Land Use Analysis", styles["Title"])
    )

    content.append(Spacer(1, 20))

    content.append(
        Paragraph(f"Total Records: {len(data)}", styles["Normal"])
    )

    content.append(
        Paragraph(
            f"Total Regions: {data['Area'].nunique()}",
            styles["Normal"]
        )
    )

    content.append(Spacer(1, 20))

    content.append(
        Paragraph("Land Use Distribution", styles["Heading2"])
    )

    table_data = [["Land Use", "Count", "Percentage"]]

    for land, count in counts.items():

        percentage = round((count / len(data)) * 100, 1)

        table_data.append([
            land,
            count,
            f"{percentage}%"
        ])

    table = Table(table_data)

    table.setStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.darkgreen),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 1, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 10)
    ])

    content.append(table)

    content.append(Spacer(1, 20))

    content.append(
        Paragraph("Year-wise Land Use Comparison", styles["Heading2"])
    )

    year_data = pd.crosstab(data["Year"], data["Land_Use"])

    year_table = [["Year"] + list(year_data.columns)]

    for year, row in year_data.iterrows():
        year_table.append([str(year)] + list(row.values))

    year_table = Table(year_table)

    year_table.setStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.darkgreen),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 1, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 8)
    ])

    content.append(year_table)

    document.build(content)

    return send_file(
        pdf_path,
        as_attachment=True,
        download_name="Land_Use_Analysis_Report.pdf"
    )


if __name__ == "__main__":
    app.run(debug=True)
