
import pandas as pd


def simulate_profit(
    df,
    discount,
    marketing_spend,
    units_sold=None,
    unit_price=None,
    unit_cost=None
):
    """Estimate profit using the business profit formula."""

    required_columns = [
        "Units_Sold",
        "Unit_Price",
        "Unit_Cost",
        "Discount",
        "Marketing_Spend"
    ]

    missing_columns = [
        col for col in required_columns if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {', '.join(missing_columns)}"
        )

    # Use dataset averages unless the user supplies specific values.
    units = (
        float(units_sold)
        if units_sold is not None
        else float(pd.to_numeric(df["Units_Sold"], errors="coerce").mean())
    )

    price = (
        float(unit_price)
        if unit_price is not None
        else float(pd.to_numeric(df["Unit_Price"], errors="coerce").mean())
    )

    cost = (
        float(unit_cost)
        if unit_cost is not None
        else float(pd.to_numeric(df["Unit_Cost"], errors="coerce").mean())
    )

    if pd.isna(units) or pd.isna(price) or pd.isna(cost):
        raise ValueError("Required numeric columns contain no valid values.")

    if units < 0 or price < 0 or cost < 0:
        raise ValueError("Units, price, and cost cannot be negative.")

    if not 0 <= discount <= 100:
        raise ValueError("Discount must be between 0 and 100.")

    if marketing_spend < 0:
        raise ValueError("Marketing spend cannot be negative.")

    revenue = units * price * (1 - discount / 100)
    total_cost = units * cost + marketing_spend
    profit = revenue - total_cost

    return {
        "Units Sold": round(units, 2),
        "Discount (%)": round(float(discount), 2),
        "Marketing Spend": round(float(marketing_spend), 2),
        "Estimated Revenue": round(revenue, 2),
        "Estimated Cost": round(total_cost, 2),
        "Estimated Profit": round(profit, 2)
    }

def compare_discount_scenarios(df, marketing_spend):
    """Compare estimated profit across different discount levels."""

    discounts = [0, 5, 10, 15, 20, 25, 30]
    results = []

    for discount in discounts:
        result = simulate_profit(
            df,
            discount=discount,
            marketing_spend=marketing_spend
        )

        results.append({
            "Discount (%)": discount,
            "Estimated Profit": result["Estimated Profit"],
            "Estimated Revenue": result["Estimated Revenue"],
            "Estimated Cost": result["Estimated Cost"]
        })

    return pd.DataFrame(results)

