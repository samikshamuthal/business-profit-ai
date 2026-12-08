
import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime
from io import BytesIO

st.set_page_config(
    page_title="Business Prediction Report",
    page_icon="📑",
    layout="wide"
)

# ---------------- PAGE STYLE ----------------
st.markdown("""
<style>
.stApp {
    background-color: #f5f7fc;
}
.report-header {
    padding: 28px;
    border-radius: 18px;
    background: linear-gradient(120deg, #172554, #4f46e5);
    color: white;
    margin-bottom: 22px;
}
.report-header h1 {
    color: white;
}
.report-header p {
    color: #e0e7ff;
}

/* FORCE DARK TEXT IN MAIN REPORT PAGE */
[data-testid="stMain"] {
    color: #1e293b !important;
}

[data-testid="stMain"] h1,
[data-testid="stMain"] h2,
[data-testid="stMain"] h3,
[data-testid="stMain"] h4,
[data-testid="stMain"] p,
[data-testid="stMain"] label,
[data-testid="stMain"] span,
[data-testid="stMain"] li,
[data-testid="stMain"] [data-testid="stMetricLabel"],
[data-testid="stMain"] [data-testid="stMetricValue"] {
    color: #1e293b !important;
}

/* Keep report banner white text */
[data-testid="stMain"] .report-header h1 {
    color: #ffffff !important;
}

[data-testid="stMain"] .report-header p {
    color: #e0e7ff !important;
}

/* Keep sidebar blue with white text */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #172554, #3730a3) !important;
}

section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] span,
section[data-testid="stSidebar"] a {
    color: #ffffff !important;
}

</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="report-header">
    <h1>📑 Business Prediction Report</h1>
    <p>Model performance, profit insights and business recommendations</p>
</div>
""", unsafe_allow_html=True)

# ---------------- READ SAVED RESULTS ----------------
df = st.session_state.get("cleaned_df")
if df is None:
    df = st.session_state.get("business_df")

model_results = st.session_state.get("model_results", {})
predictions = st.session_state.get("predictions")
metrics = st.session_state.get("model_metrics", {})
best_model = st.session_state.get("best_model", "Not available")

# ---------------- REPORT STATUS ----------------
if df is None or not isinstance(df, pd.DataFrame):
    st.warning(
        "No business dataset is available in this session. "
        "Open Home and upload your dataset first."
    )
    st.stop()

st.caption(
    f"Generated on {datetime.now().strftime('%d %b %Y, %I:%M %p')}"
)

# ---------------- BUSINESS METRICS ----------------
st.subheader("📊 Business Overview")

sales_col = next(
    (c for c in df.columns if str(c).lower() in
     ["sales", "total_sales", "revenue"]),
    None
)
profit_col = next(
    (c for c in df.columns if str(c).lower() in
     ["profit", "net_profit", "profit_amount"]),
    None
)
product_col = next(
    (c for c in df.columns if str(c).lower() in
     ["product", "product_name", "item"]),
    None
)
region_col = next(
    (c for c in df.columns if str(c).lower() in
     ["region", "location", "area"]),
    None
)

total_sales = (
    pd.to_numeric(df[sales_col], errors="coerce").sum()
    if sales_col else None
)
total_profit = (
    pd.to_numeric(df[profit_col], errors="coerce").sum()
    if profit_col else None
)

c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "Total Sales",
    f"{total_sales:,.2f}" if total_sales is not None else "N/A"
)
c2.metric(
    "Total Profit",
    f"{total_profit:,.2f}" if total_profit is not None else "N/A"
)
c3.metric("Dataset Records", f"{len(df):,}")
c4.metric("Best Model", str(best_model))

# ---------------- MODEL PERFORMANCE ----------------
st.divider()
st.subheader("🤖 Prediction Model Performance")

if isinstance(metrics, dict) and metrics:
    st.json(metrics)
elif isinstance(model_results, dict) and model_results:
    st.write("Saved model results")
    st.json(model_results)
else:
    st.info(
        "Prediction metrics have not been saved yet. "
        "Run the Predictions page and save the model results "
        "to display them here."
    )

# ---------------- PREDICTIONS ----------------
st.divider()
st.subheader("🔮 Prediction Results")

if isinstance(predictions, pd.DataFrame) and not predictions.empty:
    st.dataframe(predictions, use_container_width=True)

elif predictions is not None:
    try:
        pred_df = pd.DataFrame({"Prediction": list(predictions)})
        st.dataframe(pred_df, use_container_width=True)
    except (TypeError, ValueError):
        st.info("Saved prediction results could not be displayed as a table.")
else:
    st.info(
        "No saved predictions found. Run the prediction model first."
    )

# ---------------- PRODUCT INSIGHTS ----------------
st.divider()
st.subheader("🏆 Business Insights")

if product_col and profit_col:
    product_data = df[[product_col, profit_col]].copy()
    product_data[profit_col] = pd.to_numeric(
        product_data[profit_col], errors="coerce"
    )
    product_data = product_data.dropna(subset=[profit_col])

    if not product_data.empty:
        product_profit = (
            product_data.groupby(product_col)[profit_col]
            .sum()
            .sort_values(ascending=False)
        )

        st.markdown(
            f"**Most profitable product:** {product_profit.index[0]}"
        )
        fig = px.bar(
            product_profit.reset_index(),
            x=product_col,
            y=profit_col,
            title="Total Profit by Product",
            labels={profit_col: "Total Profit"}
        )
        st.plotly_chart(fig, use_container_width=True)

if region_col and profit_col:
    region_data = df[[region_col, profit_col]].copy()
    region_data[profit_col] = pd.to_numeric(
        region_data[profit_col], errors="coerce"
    )
    region_data = region_data.dropna(subset=[profit_col])

    if not region_data.empty:
        region_profit = (
            region_data.groupby(region_col)[profit_col]
            .sum()
            .sort_values(ascending=False)
        )
        st.markdown(
            f"**Best region by total profit:** {region_profit.index[0]}"
        )

# ---------------- RECOMMENDATIONS ----------------
st.divider()
st.subheader("💡 Business Recommendations")

recommendations = []

if total_sales is not None and total_profit is not None:
    if total_sales != 0:
        margin = (total_profit / total_sales) * 100
        st.metric("Overall Profit Margin", f"{margin:.2f}%")

        if margin < 0:
            recommendations.append(
                "Overall profit is negative. Review costs, discounts "
                "and pricing before increasing sales."
            )
        elif margin < 10:
            recommendations.append(
                "Profit margin is below 10%. Review operating costs "
                "and discount levels."
            )
        else:
            recommendations.append(
                "Your overall profit margin is positive. Monitor it "
                "while testing pricing and discount changes."
            )

if product_col and profit_col and "product_profit" in locals():
    if len(product_profit) > 1:
        recommendations.append(
            f"Compare lower-performing products with "
            f"{product_profit.index[0]} to identify improvement opportunities."
        )

if recommendations:
    for item in recommendations:
        st.write(f"• {item}")
else:
    st.write(
        "Add Sales and Profit columns to generate more business insights."
    )

# ---------------- DOWNLOAD REPORT ----------------
st.divider()
st.subheader("📥 Download Report")

report_buffer = BytesIO()

with pd.ExcelWriter(report_buffer, engine="openpyxl") as writer:
    df.to_excel(writer, sheet_name="Business Data", index=False)

    if isinstance(predictions, pd.DataFrame) and not predictions.empty:
        predictions.to_excel(
            writer, sheet_name="Predictions", index=False
        )
    elif predictions is not None:
        try:
            pd.DataFrame(
                {"Prediction": list(predictions)}
            ).to_excel(writer, sheet_name="Predictions", index=False)
        except (TypeError, ValueError):
            pass

    if isinstance(metrics, dict) and metrics:
        pd.DataFrame(
            list(metrics.items()), columns=["Metric", "Value"]
        ).to_excel(writer, sheet_name="Model Metrics", index=False)

st.download_button(
    label="⬇️ Download Business Report (Excel)",
    data=report_buffer.getvalue(),
    file_name="business_prediction_report.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    use_container_width=True
)

st.caption(
    "Report insights are calculated from the available dataset. "
    "Prediction metrics and predictions appear only when your main "
    "app saves them to session state."
)
