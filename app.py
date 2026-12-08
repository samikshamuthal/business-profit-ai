import streamlit as st
from database.db_manager import (
    save_uploaded_file,
    save_cleaning_history,
    save_prediction_history,
    get_prediction_history

)
import pandas as pd
import plotly.express as px
from pathlib import Path
from src.auth_page import show_auth_page
from src.model_trainer import train_model
from src.prediction import predict_new_data
from src.data_cleaner import inspect_data, clean_data
from src.eda import show_eda
from src.business_metrics import calculate_business_metrics
from src.scenario_simulator import (
    simulate_profit,
    compare_discount_scenarios
)
from src.feature_engineering import select_features
from src.history_page import show_history_page

# ---------------- PAGE CONFIGURATION ----------------
st.set_page_config(
    page_title="Business AI | Profit Optimization",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)
# Check user login
if not st.session_state.get("logged_in", False):
    show_auth_page()
    st.stop()
# ---------------- CUSTOM DESIGN ----------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background: #f7f9fe;
    color: #172b4d;
}

[data-testid="stHeader"] {
    background: rgba(247,249,254,0.95);
    color: #163e80 !important;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #142440 0%, #1b3154 100%);
    border-right: none;
}

[data-testid="stSidebar"] * {
    color: #edf3ff;
}

[data-testid="stSidebar"] [data-testid="stRadio"] label {
    padding: 9px 10px;
    border-radius: 8px;
}

.brand {
    font-size: 23px;
    font-weight: 800;
    letter-spacing: -0.5px;
}

.brand-sub {
    color: #c3d0e6;
    font-size: 12px;
}

.sidebar-bottom {
    margin-top: 100px;
    color: #c6d4eb;
    line-height: 1.8;
    font-size: 13px;
}

.hero-title {
    color: #142747;
    font-size: clamp(29px, 3vw, 43px);
    font-weight: 800;
    letter-spacing: -1.4px;
    line-height: 1.18;
    margin: 10px 0 12px;
}

.gradient {
    background: linear-gradient(90deg, #3788f5, #7b3ff2);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

.hero-subtitle {
    font-size: 19px;
    font-weight: 600;
    color: #36557f;
    margin-bottom: 16px;
}

.muted {
    color: #62799d;
    font-size: 14px;
    line-height: 1.8;
}

.panel {
    background: white;
    border: 1px solid #e0e9f8;
    border-radius: 13px;
    padding: 20px;
    box-shadow: 0 4px 14px rgba(35, 65, 120, 0.035);
    margin-bottom: 14px;
}

.panel-title {
    font-size: 17px;
    font-weight: 700;
    color: #18345d;
    margin-bottom: 14px;
}

.upload-title {
    font-size: 17px;
    font-weight: 700;
    color: #18345d;
    margin-bottom: 4px;
}

.upload-hint {
    color: #5b759d;
    font-size: 13px;
}

.success-banner {
    background: #e9fbf4;
    border: 1px solid #a8f0d4;
    border-radius: 8px;
    padding: 13px 16px;
    margin: 8px 0 18px;
    color: #08784d;
    font-size: 13px;
}

.info-card {
    background: #ffffff;
    border: 1px solid #e0e9f8;
    border-radius: 12px;
    padding: 18px;
    box-shadow: 0 3px 12px rgba(35, 65, 120, 0.04);
    min-height: 120px;
}

.info-label {
    color: #6981a6;
    font-size: 12px;
}

.info-value {
    color: #18345d;
    font-size: 22px;
    font-weight: 800;
}

.next-steps {
    background: #f0f6ff;
    border: 1px solid #e0ebff;
    border-radius: 9px;
    padding: 13px;
    color: #36557f;
    font-size: 12px;
    line-height: 1.9;
}


/* Metric cards */
div[data-testid="stMetric"] {
    background: #eaf2ff !important;
    border: 1px solid #b8d0ff;
    border-radius: 10px;
    padding: 18px;
    min-height: 110px;
}

/* Metric labels: Missing Cells, Duplicate Rows, R² Score, etc. */
div[data-testid="stMetric"] [data-testid="stMetricLabel"],
div[data-testid="stMetric"] [data-testid="stMetricLabel"] *,
div[data-testid="stMetric"] label,
div[data-testid="stMetric"] label * {
    color: #163e80 !important;
    -webkit-text-fill-color: #163e80 !important;
    opacity: 1 !important;
}

/* Metric numbers */
div[data-testid="stMetric"] [data-testid="stMetricValue"],
div[data-testid="stMetric"] [data-testid="stMetricValue"] * {
    color: #163e80 !important;
    -webkit-text-fill-color: #163e80 !important;
    opacity: 1 !important;
}

div[data-testid="stMetricLabel"],
div[data-testid="stMetricLabel"] *,
div[data-testid="stMetricLabel"] p,
div[data-testid="stMetricLabel"] label {
    color: #163e80 !important;
    -webkit-text-fill-color: #163e80 !important;
    font-size: 14px !important;
    font-weight: 600 !important;
    opacity: 1 !important;
}

div[data-testid="stMetricValue"] {
    color: #163e80 !important;
    font-size: 32px !important;
    font-weight: 800 !important;
    opacity: 1 !important;
}

div[data-testid="stMetricValue"] > div {
    color: #163e80 !important;
    opacity: 1 !important;
}
.stButton button, .stDownloadButton button {
    background: #3478f6;
    color: white;
    border: none;
    border-radius: 7px;
    font-weight: 600;
}

hr {
    border-color: #e3eaf5;
}

footer {
    visibility: hidden;
}
/* Make metric box labels dark blue */
div[data-testid="stMetricLabel"],
div[data-testid="stMetricLabel"] p {
    color: #163e80 !important;
    opacity: 1 !important;
}

/* Keep metric numbers dark blue */
div[data-testid="stMetricValue"],
div[data-testid="stMetricValue"] div {
    color: #163e80 !important;
    opacity: 1 !important;
}
</style>
""", unsafe_allow_html=True)


# ---------------- SIDEBAR ----------------
with st.sidebar:
    st.markdown(
        '<div style="font-size:27px">📊</div>'
        '<div class="brand">Business AI</div>'
        '<div class="brand-sub">Profit Prediction & Optimization</div>',
        unsafe_allow_html=True
    )

    st.write("")
    st.divider()
    
    
    page = st.radio(
        "NAVIGATION",
        [
            "⌂  Home",
            "▥  Analytics",
            "📜  History"
            
            
        ],
        label_visibility="collapsed"
        )

    st.markdown(
        '<div class="sidebar-bottom">'
        '💡 Better data.<br>'
        '&nbsp;&nbsp;&nbsp;&nbsp;Smarter decisions.<br>'
        '&nbsp;&nbsp;&nbsp;&nbsp;Higher profits.'
        '</div>',
        unsafe_allow_html=True
    )
if page == "📜  History":
    show_history_page()
    st.stop()
if page == "⌂  Home":
    # ---------------- HERO HEADER ----------------
    hero_left, hero_right = st.columns(
        [1.25, 0.75],
        gap="large"
        )
    with hero_left:
        st.markdown(
            '<div class="hero-title">AI-Powered<br>'
            '<span class="gradient">Business Intelligence</span></div>'
            '<div class="hero-subtitle">'
            'Profit Prediction and Optimization System</div>'
            '<div class="muted">Upload your business sales data to analyze sales,'
            '<br>calculate profit, and explore business performance.</div>',
            unsafe_allow_html=True
            )

    with hero_right:
        st.markdown("""
        <div style="height:220px; display:flex; align-items:center;
        justify-content:center; background:radial-gradient(ellipse,#e6edff 0%,#f7f9fe 72%);
        border-radius:25px; margin-top:8px;">
        <div style="text-align:center;">
           <div style="font-size:66px;">📊</div>
              <div style="font-size:15px;font-weight:700;color:#4169dc;">
                BUSINESS ANALYTICS
                </div>
                <div style="font-size:12px;color:#7184a6;">
                Data · Insights · Decisions
                </div>
                </div>
                </div>
        """, unsafe_allow_html=True)

    st.write("")


# ---------------- UPLOAD PANEL ----------------
with st.container(border=True):
    st.markdown(
        '<div class="upload-title">☁️ &nbsp; Upload your sales dataset</div>'
        '<div class="upload-hint">Drag and drop your file here, or click to browse'
        '<br>Supports: CSV, XLSX</div>',
        unsafe_allow_html=True
    )

    uploaded_file = st.file_uploader(
        "Choose a file",
        type=["csv", "xlsx"],
        label_visibility="collapsed"
    )
    
if uploaded_file is not None:

    if "saved_file_name" not in st.session_state:
        st.session_state.saved_file_name = None

    if st.session_state.saved_file_name != uploaded_file.name:

        user_id = st.session_state.get("user_id")

        if user_id is None:
            st.error("Please log in again.")
            st.stop()

        file_id = save_uploaded_file(uploaded_file, user_id)

        st.session_state.saved_file_name = uploaded_file.name
        st.session_state.file_id = file_id

        st.success("File uploaded and saved successfully!")



# ---------------- READ FILE ----------------
df = None

if uploaded_file is not None:
    try:
        if uploaded_file.name.lower().endswith(".csv"):
            df = pd.read_csv(uploaded_file)
        else:
            df = pd.read_excel(uploaded_file)

        if df.empty:
            st.warning("The uploaded file contains no data rows.")
            df = None
        else:
            st.markdown(
                f'<div class="success-banner">'
                f'🟢 &nbsp; <b>Dataset uploaded successfully!</b><br>'
                f'&nbsp;&nbsp;&nbsp;&nbsp;{uploaded_file.name} '
                f'&nbsp; ({uploaded_file.size / 1024:.1f} KB)'
                f'</div>',
                unsafe_allow_html=True
            )

    except Exception as error:
        st.error(f"Could not read this file: {error}")
        df = None


# ---------------- DATA CLEANING ----------------

st.markdown("---")
st.header("🧹 Data Cleaning")
st.write("Check missing values, duplicate rows, and outliers.")

if df is not None:

    try:
        report = inspect_data(df)

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Missing Cells",
            report["missing_cells"]
        )

        col2.metric(
            "Duplicate Rows",
            report["duplicate_rows"]
        )

        col3.metric(
            "Total Outliers",
            sum(report["outliers_by_column"].values())
        )

        st.subheader("Cleaning Options")

        duplicate_action = st.selectbox(
            "Duplicate Rows",
            ["remove", "keep"],
            format_func=lambda x: (
                "Remove duplicates"
                if x == "remove"
                else "Keep duplicates"
            ),
            key="duplicate_action"
        )

        outlier_action = st.selectbox(
            "Outlier Handling",
            ["keep", "cap", "remove"],
            format_func=lambda x: {
                "keep": "Keep outliers",
                "cap": "Cap outliers",
                "remove": "Remove outlier rows"
            }[x],
            key="outlier_action"
        )
        

        if st.button("🧹 Clean Dataset", key="clean_dataset"):
            # Clean the dataset
            cleaned_df = clean_data(
                df.copy(),
                duplicate_action=duplicate_action,
                outlier_action=outlier_action)
            # Create folder for cleaned files
            user_id = st.session_state.get("user_id")
            cleaned_folder = Path("data/cleaned")
            cleaned_folder.mkdir(parents=True, exist_ok=True)
            # Save cleaned dataset
            cleaned_file_path = cleaned_folder / (
                f"cleaned_{Path(uploaded_file.name).stem}.csv" )
            cleaned_df.to_csv(cleaned_file_path, index=False)
            # Save cleaning history in SQLite
            save_cleaning_history(
                file_id=st.session_state.file_id,
                missing_values=report["missing_cells"],
                duplicate_rows=report["duplicate_rows"],
                cleaned_file_path=str(cleaned_file_path),
                user_id=st.session_state.get("user_id")
                )
        # Store cleaned data in Streamlit session
        st.session_state["cleaned_df"] = cleaned_df
        st.session_state["cleaned_filename"] = uploaded_file.name
        st.success("Dataset cleaned and history saved successfully!")

        # Display results after cleaning
        if (
            "cleaned_df" in st.session_state
            and st.session_state.get("cleaned_filename") == uploaded_file.name
        ):
            cleaned_df = st.session_state["cleaned_df"]

            st.success("Dataset cleaning completed!")

            st.write("### Cleaned Dataset Preview")

            st.dataframe(
                cleaned_df.head(10),
                use_container_width=True,
                hide_index=True
            )

            original_rows = len(df)
            cleaned_rows = len(cleaned_df)

            result1, result2, result3 = st.columns(3)

            result1.metric("Original Rows", original_rows,border=True,delta_color="blue")
            result2.metric("Cleaned Rows", cleaned_rows,border=True,delta_color="blue")
            result3.metric(
                "Rows Removed",
                original_rows - cleaned_rows,border=True,delta_color="blue"
            )

            st.download_button(
                "⬇️ Download Cleaned Dataset",
                data=cleaned_df.to_csv(
                    index=False
                ).encode("utf-8"),
                file_name="cleaned_dataset.csv",
                mime="text/csv",
                key="download_cleaned_dataset"
            )

    except Exception as error:
        st.error(f"Data cleaning error: {error}")

else:
    st.info(
        "Please upload a CSV or Excel file to start data cleaning."
    )


# ---------------- DATA PREVIEW & ANALYTICS ----------------
if df is not None:

    left, right = st.columns(
        [1.65, 1],
        gap="medium"
    )

    # ---------------- DATASET PREVIEW ----------------
    with left:
        with st.container(border=True):
            st.markdown(
                '<div class="panel-title">▦ &nbsp; Dataset Preview</div>',
                unsafe_allow_html=True
            )

            st.dataframe(
                df.head(5),
                use_container_width=True,
                hide_index=True
            )
            st.subheader("🔎 Check Business Columns")
            st.write("Available columns:")
            st.write(df.columns.tolist())

            st.caption(
                f"Showing {min(5, len(df))} of {len(df)} rows."
            )


            with st.expander("View full dataset"):
                st.dataframe(
                    df,
                    use_container_width=True,
                    hide_index=True
                )

    # ---------------- DATASET INFORMATION ----------------
    with right:
        with st.container(border=True):
            st.markdown(
                '<div class="panel-title">ⓘ &nbsp; Dataset Information</div>',
                unsafe_allow_html=True
            )

            a, b = st.columns(2)

            with a:
                st.markdown(
                    f'<div class="info-card">'
                    f'<div class="info-label">▤ &nbsp; Rows</div>'
                    f'<div class="info-value">{len(df):,}</div></div>',
                    unsafe_allow_html=True
                )

            with b:
                st.markdown(
                    f'<div class="info-card">'
                    f'<div class="info-label">▦ &nbsp; Columns</div>'
                    f'<div class="info-value">{len(df.columns):,}</div></div>',
                    unsafe_allow_html=True
                )

            st.write("")

            c, d = st.columns(2)

            with c:
                st.markdown(
                    f'<div class="info-card">'
                    f'<div class="info-label">◉ &nbsp; File Size</div>'
                    f'<div class="info-value" style="font-size:19px;">'
                    f'{uploaded_file.size / 1024:.1f} KB</div></div>',
                    unsafe_allow_html=True
                )

            with d:
                extension = (
                    Path(uploaded_file.name)
                    .suffix.upper()
                    .replace(".", "")
                )

                st.markdown(
                    f'<div class="info-card">'
                    f'<div class="info-label">▣ &nbsp; File Type</div>'
                    f'<div class="info-value">{extension}</div></div>',
                    unsafe_allow_html=True
                )

            st.write("")

            st.markdown(
                '<div class="next-steps"><b>💡 Next Steps</b><br>'
                '• Explore data trends and patterns<br>'
                '• Calculate profit margins<br>'
                '• Prepare data for demand forecasting<br>'
                '• Generate business insights</div>',
                unsafe_allow_html=True
            )

    # ---------------- DATA QUALITY ----------------
    with st.expander("🔍 Inspect data quality"):

        quality = pd.DataFrame({
            "Column": df.columns,
            "Data Type": [str(x) for x in df.dtypes],
            "Missing Values": [
                int(x) for x in df.isna().sum()
            ],
            "Unique Values": [
                int(df[c].nunique()) for c in df.columns
            ]
        })

        st.dataframe(
            quality,
            use_container_width=True,
            hide_index=True
        )

    # ---------------- ANALYTICS ----------------
    
    # ---------------- ANALYTICS ----------------
    st.markdown("---")
    st.subheader("📊 Data Analysis")

    analysis_df = st.session_state.get("cleaned_df")
    if analysis_df is not None:
        metrics = calculate_business_metrics(analysis_df)
        
        st.subheader("📊 Business Overview")
        metric_items = list(metrics.items())
        if metric_items:
            cols = st.columns(min(len(metric_items), 4))
            for i, (name, value) in enumerate(metric_items):
                with cols[i % len(cols)]:
                    st.metric(name, value)
        st.divider()
        show_eda(analysis_df)
        
    st.divider()
    st.subheader("🔍 Feature Selection")

    available_targets = [
        col for col in analysis_df.columns
        if analysis_df[col].nunique(dropna=True) > 1
    ]

    if available_targets:
        target_column_fs = st.selectbox(
            "Select target column",
            available_targets,
            index=(
                available_targets.index("Profit")
                if "Profit" in available_targets
                else 0
            ),
            key="feature_selection_target"
        )

        top_n = st.slider(
            "Number of features to display",
            min_value=1,
            max_value=min(10, len(analysis_df.columns) - 1),
            value=min(5, len(analysis_df.columns) - 1),
            key="feature_selection_top_n"
        )

        if st.button("Analyze Features", key="analyze_features"):
            try:
                feature_ranking = select_features(
                    analysis_df,
                    target_column_fs,
                    top_n=top_n
                )

                st.markdown("#### Top-ranked Features")

                st.dataframe(
                    feature_ranking,
                    use_container_width=True,
                    hide_index=True
                )

                feature_fig = px.bar(
                    feature_ranking.sort_values(
                        "Importance Score",
                        ascending=True
                    ),
                    x="Importance Score",
                    y="Feature",
                    orientation="h",
                    title=f"Features Related to {target_column_fs}",
                    template="plotly_white"
                )

                st.plotly_chart(
                    feature_fig,
                    use_container_width=True
                )

            except (ValueError, TypeError, KeyError) as error:
                st.warning(f"Feature analysis failed: {error}")
    else:
        st.info("The dataset has no varying columns to analyze.")




        st.divider()
        st.subheader("💡 Profit Optimization Simulator")
        required_columns = [
            "Units_Sold", "Unit_Price", "Unit_Cost",
            "Discount", "Marketing_Spend"]

        if all(col in analysis_df.columns for col in required_columns):
            col1, col2 = st.columns(2)
            with col1:
                discount = st.slider(
                    "Discount (%)",
                    min_value=0.0,
                    max_value=500.0,
                    value=float(
                        analysis_df["Discount"].median()
                        ),
                        step=1.0,
                        key="scenario_discount"
                        )
            with col2:
                marketing_spend = st.number_input(
                    "Marketing Spend (₹)",
                    min_value=0.0,
                    value=float(
                        analysis_df["Marketing_Spend"].median()
                        ),
                        step=500.0,
                        key="scenario_marketing"
                        )
                
                
            try:
                result = simulate_profit(
                    analysis_df,
                    discount=discount,
                    marketing_spend=marketing_spend)
                st.write("### Estimated Scenario Results")
                result_cols = st.columns(3)
                result_cols[0].metric(
                    "Estimated Revenue",
                    f"₹{result['Estimated Revenue']:,.2f}"
                    )
                result_cols[1].metric(
                    "Estimated Cost",
                     f"₹{result['Estimated Cost']:,.2f}"
                    )

                result_cols[2].metric(
                    "Estimated Profit",
                     f"₹{result['Estimated Profit']:,.2f}"
                    )

                st.caption(
                    "Estimates use average units sold, unit price, "
                    "and unit cost from your cleaned dataset. "
                    "They do not predict changes in sales volume."
                )
                comparison_df = compare_discount_scenarios(
                    analysis_df,
                    marketing_spend=marketing_spend
                    )
                fig = px.bar(
                    comparison_df,
                    x="Discount (%)",
                    y="Estimated Profit",
                    title="Estimated Profit at Different Discount Levels",
                    text_auto=".2s",
                    template="plotly_white",
                )

                st.plotly_chart(fig, use_container_width=True)

                st.dataframe(
                    comparison_df,
                    use_container_width=True,
                    hide_index=True,
                )


            except (ValueError, TypeError) as error:
                st.warning(f"Unable to simulate this scenario: {error}")
            else:
                st.info("This simulator requires Units_Sold, Unit_Price, "
            "Unit_Cost, Discount, and Marketing_Spend columns."
        )

    

    if (
        analysis_df is not None
        and st.session_state.get("cleaned_filename")
        == uploaded_file.name
    ):
        st.success("Analyzing cleaned data.")
        

    else:
        st.info(
            "Please click 'Clean Dataset' above "
            "before starting Data Analysis."
        )

        # ---------------- MODEL TRAINING & PREDICTIONS ----------------
    st.markdown("---")
    st.subheader("🤖 Model Training & Predictions")

    analysis_df = st.session_state.get("cleaned_df")

    if (
        analysis_df is not None
        and st.session_state.get("cleaned_filename") == uploaded_file.name
    ):
        st.write("Select the column you want the AI model to predict.")

        target_column = st.selectbox(
            "Select Target Column",
            options=analysis_df.columns.tolist(),
            key="prediction_target_column"
        )

        # ---------------- TRAIN MODEL ----------------
        if st.button("🚀 Train AI Model", key="train_ai_model"):
            try:
                with st.spinner("Training your machine learning model..."):
                    training_result = train_model(
                        analysis_df,
                        target_column
                    )

                st.session_state["training_result"] = training_result
                st.session_state["training_filename"] = uploaded_file.name
                st.success("Model trained successfully!")

            except Exception as error:
                st.session_state.pop("training_result", None)
                st.error(f"Model training failed: {error}")

        # Use the trained model only for the current uploaded dataset
        training_result = st.session_state.get("training_result")

        if (
            training_result is not None
            and st.session_state.get("training_filename") == uploaded_file.name
            and training_result.get("target") == target_column
        ):
            # ---------------- MODEL PERFORMANCE ----------------
            st.markdown("### 📈 Model Performance")

            results = training_result["results"]
            

            if training_result["task"] == "regression":
                col1, col2 = st.columns(2)

                with col1:
                    st.metric(
                        "R² Score",
                        results["R2 Score"]
                    )

                with col2:
                    st.metric(
                        "Mean Absolute Error",
                        results["Mean Absolute Error"]
                    )

            else:
                st.metric(
                    "Model Accuracy",
                    f'{results["Accuracy"] * 100:.2f}%'
                )
            # Show comparison between trained models
            st.markdown("### 🏆 Model Comparison")
            comparison = results.get("Model Comparison", {})
            if comparison:
                comparison_df = pd.DataFrame(comparison).T
                comparison_df.index.name = "Model"
                st.dataframe(comparison_df, use_container_width=True)
            st.success(f"Best Model: {results['Best Model']}")


            
            # Feature importance chart
            feature_importance = training_result.get(
                "feature_importance"
            )

            if feature_importance is not None and not feature_importance.empty:
                st.markdown("### 🔍 Feature Importance")

                importance_fig = px.bar(
                    feature_importance.head(10).sort_values(
                        "Importance", ascending=True
                    ),
                    x="Importance",
                    y="Feature",
                    orientation="h",
                    title="Top 10 Features Influencing Predictions",
                    template="plotly_white"
                )

                st.plotly_chart(
                    importance_fig,
                    use_container_width=True
                )
            else:
                st.info(
                    "Feature importance is available when Random Forest "
                    "is selected as the best model."
                )

            
            if training_result["task"] == "regression":
                st.markdown("### 📊 Actual vs Predicted Values")

                actual_vs_predicted = pd.DataFrame({
                    "Actual": training_result["y_test"].values,
                    "Predicted": training_result["predictions"]
                })

                fig = px.scatter(
                    actual_vs_predicted,
                    x="Actual",
                    y="Predicted",
                    title="Actual Profit vs Predicted Profit",
                    template="plotly_white"
                )

                fig.add_shape(
                    type="line",
                    x0=actual_vs_predicted["Actual"].min(),
                    y0=actual_vs_predicted["Actual"].min(),
                    x1=actual_vs_predicted["Actual"].max(),
                    y1=actual_vs_predicted["Actual"].max(),
                    line=dict(dash="dash")
                )

                st.plotly_chart(fig, use_container_width=True)



            
            # ---------------- DOWNLOAD MODEL PREDICTIONS ----------------
            st.markdown("### 📥 Download Model Predictions")

            evaluation_df = pd.DataFrame({
                "Actual": training_result["y_test"].reset_index(drop=True),
                "Predicted": training_result["predictions"]
            })

            st.download_button(
                "⬇️ Download Predictions as CSV",
                data=evaluation_df.to_csv(index=False).encode("utf-8"),
                file_name="model_predictions.csv",
                mime="text/csv",
                key="download_model_predictions"
            )

                       
            # ---------------- PREDICT NEW DATA ----------------
            st.markdown("---")
            st.subheader("🔮 Predict for New Data")

            st.write(
                "Enter values for the input features to get a prediction."
            )

            model = training_result["model"]

            feature_columns = [
                col for col in analysis_df.columns
                if col != target_column
                and col.lower() != "id"
                and not col.lower().endswith("_id")
            ]

            if not feature_columns:
                st.warning("No input features are available for prediction.")
            else:
                with st.form("new_prediction_form"):
                    input_values = {}

                    for column in feature_columns:
                        st.markdown(f"**{column}**")
                        if pd.api.types.is_numeric_dtype(analysis_df[column]):
                            median_value = analysis_df[column].median()

                            default_value = (
                                float(median_value)
                                if pd.notna(median_value)
                                else 0.0
                            )

                            input_values[column] = st.number_input(
                                f"{column}",
                                value=default_value,
                                key=f"predict_{column}"
                            )

                        else:
                            choices = (
                                analysis_df[column]
                                .dropna()
                                .unique()
                                .tolist()
                            )

                            if choices:
                                input_values[column] = st.selectbox(
                                    f"{column}",
                                    options=choices,
                                    key=f"predict_{column}"
                                )
                            else:
                                input_values[column] = st.text_input(
                                    f"{column}",
                                    key=f"predict_{column}"
                                )

                    submitted = st.form_submit_button("🔮 Predict")

                if submitted:
                    try:
                        new_data = pd.DataFrame(
                            [input_values],
                            columns=feature_columns
                        )

                        prediction = predict_new_data(model, new_data)

                        st.success(
                            f"Predicted {target_column}: {prediction[0]}"
                        )
                        # Save prediction in database
                        file_id = st.session_state.get("file_id")
                        if file_id is not None:
                            save_prediction_history(
                                file_id,
                                float(prediction[0]),
                                st.session_state.get("user_id")
                            )
                            st.success("Prediction saved to history!")
                        else:
                            st.warning("File ID not found. Prediction was not saved.")
                    except Exception as error:
                        st.error(f"Prediction failed: {error}")

                    except Exception as error:
                        st.error(f"Prediction failed: {error}")

        elif training_result is None:
            st.info("Click 'Train AI Model' to train your model.")

    else:
        st.info(
            "Please clean your dataset before training an AI model."
        )

    # ---------------- DOWNLOAD ORIGINAL DATASET ----------------
    st.download_button(
        "⬇️ Download Original Dataset as CSV",
        data=df.to_csv(index=False).encode("utf-8"),
        file_name="business_dataset.csv",
        mime="text/csv",
        key="download_original_dataset"
    )
# ---------------- EMPTY STATE ----------------
else:
    st.markdown("### ✨ What you can do here")

    st.info(
        "Upload your CSV or Excel dataset above to get started."
    )

    f1, f2, f3 = st.columns(3)

    with f1:
        with st.container(border=True):
            st.markdown("### 📊 Explore Your Data")
            st.caption(
                "Preview your dataset and understand its structure."
            )

    with f2:
        with st.container(border=True):
            st.markdown("### 💰 Understand Profit")
            st.caption(
                "Prepare sales and cost data for profit analysis."
            )

    with f3:
        with st.container(border=True):
            st.markdown("### 🤖 Predict Performance")
            st.caption(
                "Build toward demand forecasts and what-if analysis."
            )


# ---------------- FOOTER ----------------
st.divider()
st.caption("Business AI · Profit Prediction & Optimization")
