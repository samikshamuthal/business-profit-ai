
import pandas as pd

from src.feature_engineering import (
    detect_feature_types,
    extract_date_features,
    select_features,
)


def test_detect_feature_types():
    df = pd.DataFrame({
        "Profit": [100, 200, 300, 400, 500],
        "Category": ["A", "B", "A", "B", "A"],
        "Customer_ID": [1, 2, 3, 4, 5],
    })

    result = detect_feature_types(df)

    assert "Profit" in result["numeric"]
    assert "Category" in result["categorical"]
    assert "Customer_ID" in result["id"]


def test_extract_date_features():
    df = pd.DataFrame({
        "Date": pd.to_datetime([
            "2026-01-01",
            "2026-02-01",
            "2026-03-01",
        ])
    })

    result = extract_date_features(df)

    assert "Date_Month" in result.columns
    assert "Date_Quarter" in result.columns


def test_select_features():
    df = pd.DataFrame({
        "Sales": [100, 200, 300, 400, 500, 600],
        "Marketing": [10, 20, 30, 40, 50, 60],
        "Category": ["A", "B", "A", "B", "A", "B"],
        "Profit": [20, 40, 60, 80, 100, 120],
    })

    result = select_features(df, "Profit", top_n=2)

    assert not result.empty
    assert "Feature" in result.columns
    assert "Importance Score" in result.columns
