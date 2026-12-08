
import pandas as pd


def calculate_business_metrics(df):
    """Calculate key business metrics from a sales dataset."""

    metrics = {}

    if "Sales" in df.columns:
        metrics["Total Sales"] = round(
            pd.to_numeric(df["Sales"], errors="coerce").sum(), 2
        )

    if "Cost" in df.columns:
        metrics["Total Cost"] = round(
            pd.to_numeric(df["Cost"], errors="coerce").sum(), 2
        )

    if "Profit" in df.columns:
        profit = pd.to_numeric(df["Profit"], errors="coerce")
        metrics["Total Profit"] = round(profit.sum(), 2)

        if "Sales" in df.columns:
            sales = pd.to_numeric(df["Sales"], errors="coerce").sum()

            metrics["Profit Margin (%)"] = (
                round((profit.sum() / sales) * 100, 2)
                if sales != 0
                else 0
            )

    if "Units_Sold" in df.columns:
        metrics["Total Units Sold"] = int(
            pd.to_numeric(
                df["Units_Sold"], errors="coerce"
            ).sum()
        )

    return metrics
