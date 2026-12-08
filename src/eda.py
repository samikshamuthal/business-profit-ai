
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt


def show_eda(df):
    st.header("📊 Exploratory Data Analysis")

    if df is None or df.empty:
        st.warning("Please upload a dataset first.")
        return

    # Dataset overview
    st.subheader("1. Dataset Overview")
    col1, col2, col3 = st.columns(3)
    col1.metric("Rows", df.shape[0])
    col2.metric("Columns", df.shape[1])
    col3.metric("Missing Values", int(df.isnull().sum().sum()))

    # Column information
    st.subheader("2. Column Information")
    info = pd.DataFrame({
        "Column": df.columns,
        "Data Type": df.dtypes.astype(str).values,
        "Missing Values": df.isnull().sum().values,
        "Unique Values": df.nunique().values
    })
    st.dataframe(info, use_container_width=True)

    # Numeric analysis
    numeric_cols = df.select_dtypes(include="number").columns.tolist()

    if numeric_cols:
        st.subheader("3. Numeric Column Analysis")

        selected_col = st.selectbox(
            "Select a numeric column",
            numeric_cols
        )

        st.write(df[selected_col].describe())

        fig, ax = plt.subplots()
        df[selected_col].dropna().hist(ax=ax, bins=20)
        ax.set_title(f"Distribution of {selected_col}")
        ax.set_xlabel(selected_col)
        ax.set_ylabel("Frequency")
        st.pyplot(fig)
        plt.close(fig)

    # Categorical analysis
    categorical_cols = df.select_dtypes(
        include=["object", "category", "bool"]
    ).columns.tolist()

    if categorical_cols:
        st.subheader("4. Categorical Column Analysis")

        selected_cat = st.selectbox(
            "Select a categorical column",
            categorical_cols
        )

        st.write(df[selected_cat].value_counts().head(10))

        fig, ax = plt.subplots()
        df[selected_cat].value_counts().head(10).plot(
            kind="bar", ax=ax
        )
        ax.set_title(f"Top Categories in {selected_cat}")
        ax.set_ylabel("Count")
        plt.xticks(rotation=45, ha="right")
        fig.tight_layout()
        st.pyplot(fig)
        plt.close(fig)

    # Correlation analysis
    if len(numeric_cols) >= 2:
        st.subheader("5. Correlation Analysis")
        st.dataframe(
            df[numeric_cols].corr().round(2),
            use_container_width=True
        )