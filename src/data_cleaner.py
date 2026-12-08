
import pandas as pd
import numpy as np


def inspect_data(df):
    """Inspect missing values, duplicates, and outliers."""

    report = {
        "total_rows": len(df),
        "total_columns": len(df.columns),
        "missing_cells": int(df.isna().sum().sum()),
        "duplicate_rows": int(df.duplicated().sum()),
        "missing_by_column": df.isna().sum().to_dict(),
        "outliers_by_column": {}
    }

    numeric_cols = df.select_dtypes(
        include=np.number
    ).columns

    for col in numeric_cols:
        series = df[col].dropna()

        if len(series) < 4:
            report["outliers_by_column"][col] = 0
            continue

        q1 = series.quantile(0.25)
        q3 = series.quantile(0.75)
        iqr = q3 - q1

        lower = q1 - 1.5 * iqr
        upper = q3 + 1.5 * iqr

        count = int(
            ((series < lower) | (series > upper)).sum()
        )

        report["outliers_by_column"][col] = count

    return report


def clean_data(
    df,
    duplicate_action="remove",
    outlier_action="keep"
):
    """Clean missing values, duplicates, and outliers."""

    cleaned = df.copy()

    # Validate options
    if duplicate_action not in ("remove", "keep"):
        raise ValueError(
            "duplicate_action must be 'remove' or 'keep'"
        )

    if outlier_action not in ("keep", "cap", "remove"):
        raise ValueError(
            "outlier_action must be 'keep', 'cap', or 'remove'"
        )

    # Replace infinite values with missing values
    cleaned = cleaned.replace(
        [np.inf, -np.inf],
        np.nan
    )

    # Convert numeric columns to float before decimal assignments
    numeric_cols = cleaned.select_dtypes(
        include=np.number
    ).columns.tolist()

    for col in numeric_cols:
        cleaned[col] = cleaned[col].astype("float64")

    # Remove duplicate rows
    if duplicate_action == "remove":
        cleaned = cleaned.drop_duplicates()

    # Fill missing values
    for col in cleaned.columns:

        if cleaned[col].isna().sum() == 0:
            continue

        if pd.api.types.is_numeric_dtype(cleaned[col]):
            median_value = cleaned[col].median()

            if pd.notna(median_value):
                cleaned[col] = cleaned[col].fillna(
                    median_value
                )
        else:
            modes = cleaned[col].mode(dropna=True)

            if not modes.empty:
                cleaned[col] = cleaned[col].fillna(
                    modes.iloc[0]
                )

    # Identify outlier bounds using IQR
    numeric_cols = cleaned.select_dtypes(
        include=np.number
    ).columns.tolist()

    bounds = {}

    for col in numeric_cols:
        series = cleaned[col].dropna()

        if len(series) < 4:
            continue

        q1 = series.quantile(0.25)
        q3 = series.quantile(0.75)
        iqr = q3 - q1

        lower = q1 - 1.5 * iqr
        upper = q3 + 1.5 * iqr

        bounds[col] = (lower, upper)

    # Handle outliers
    if outlier_action in ("remove", "cap"):

        for col, (lower, upper) in bounds.items():

            # Identify zeros that are statistical outliers
            zero_outlier = (
                (cleaned[col] == 0)
                & (
                    (cleaned[col] < lower)
                    | (cleaned[col] > upper)
                )
            )

            # Replace zero outliers with the mean
            if zero_outlier.any():

                valid_values = cleaned.loc[
                    ~zero_outlier, col
                ].dropna()

                if not valid_values.empty:
                    mean_value = round(
                        valid_values.mean(), 2
                    )

                    cleaned[col] = cleaned[col].astype(
                        "float64"
                    )

                    cleaned.loc[
                        zero_outlier, col
                    ] = mean_value

            # Cap remaining outliers
            if outlier_action == "cap":
                cleaned[col] = cleaned[col].clip(
                    lower=lower,
                    upper=upper
                )

            # Remove rows containing remaining outliers
            elif outlier_action == "remove":

                remaining_outlier = (
                    (cleaned[col] < lower)
                    | (cleaned[col] > upper)
                )

                cleaned = cleaned.loc[
                    ~remaining_outlier
                ].copy()

    # Round numeric columns to 2 decimal places
    numeric_cols = cleaned.select_dtypes(
        include=np.number
    ).columns.tolist()

    for col in numeric_cols:
        cleaned[col] = cleaned[col].round(2)

    return cleaned