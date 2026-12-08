
import pandas as pd


def answer_business_question(df, question):
    """Answer common business questions using the uploaded dataset."""

    if df is None or df.empty:
        return "Please upload a business dataset first."

    if not question or not question.strip():
        return "Please enter a question."

    question = question.lower().strip()

    # Find columns without assuming exact capitalization
    columns = {str(col).lower().strip(): col for col in df.columns}

    def find_column(*names):
        for name in names:
            if name in columns:
                return columns[name]
        return None

    sales_col = find_column("sales", "total_sales", "revenue")
    profit_col = find_column("profit", "net_profit", "profit_amount")
    product_col = find_column("product", "product_name", "item")
    region_col = find_column("region", "location", "area")

    # Total sales
    if "sales" in question or "revenue" in question:
        if any(word in question for word in ["total", "overall", "how much"]):
            if sales_col:
                total = pd.to_numeric(
                    df[sales_col], errors="coerce"
                ).sum()
                return f"Your total sales are {total:,.2f}."
            return "I couldn't find a Sales or Revenue column in your dataset."

    # Total profit
    if "profit" in question and any(
        word in question for word in ["total", "overall", "how much"]
    ):
        if profit_col:
            total = pd.to_numeric(
                df[profit_col], errors="coerce"
            ).sum()
            return f"Your total profit is {total:,.2f}."
        return "I couldn't find a Profit column in your dataset."

    # Best product by profit
    if product_col and profit_col and any(
        word in question for word in ["highest profit", "most profitable",
                                      "best product", "top product"]
    ):
        work = df[[product_col, profit_col]].copy()
        work[profit_col] = pd.to_numeric(
            work[profit_col], errors="coerce"
        )
        work = work.dropna(subset=[profit_col])

        if not work.empty:
            totals = work.groupby(product_col)[profit_col].sum()
            product = totals.idxmax()
            return (
                f"The most profitable product is **{product}**, "
                f"with a total profit of {totals.max():,.2f}."
            )

    # Best-performing region by profit
    if region_col and profit_col and any(
        word in question for word in ["best region", "top region",
                                      "region performs best",
                                      "best-performing region"]
    ):
        work = df[[region_col, profit_col]].copy()
        work[profit_col] = pd.to_numeric(
            work[profit_col], errors="coerce"
        )
        work = work.dropna(subset=[profit_col])

        if not work.empty:
            totals = work.groupby(region_col)[profit_col].sum()
            region = totals.idxmax()
            return (
                f"Your best region by total profit is **{region}**, "
                f"with {totals.max():,.2f} profit."
            )

    # Business summary
    if any(word in question for word in ["summary", "summarize",
                                         "business performance",
                                         "overview"]):
        summary = [f"Your dataset contains {len(df):,} records."]

        if sales_col:
            sales = pd.to_numeric(
                df[sales_col], errors="coerce"
            ).sum()
            summary.append(f"Total sales: {sales:,.2f}.")

        if profit_col:
            profit = pd.to_numeric(
                df[profit_col], errors="coerce"
            ).sum()
            summary.append(f"Total profit: {profit:,.2f}.")

        return "\n\n".join(summary)

    return (
        "I'm not sure how to answer that yet. Try asking:\n\n"
        "- What are my total sales?\n"
        "- What is my total profit?\n"
        "- Which product generates the highest profit?\n"
        "- Which region performs best?\n"
        "- Summarize my business performance."
    )
