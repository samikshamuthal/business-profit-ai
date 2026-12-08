
import pandas as pd

from src.data_cleaner import inspect_data, clean_data


def test_cleaning():
    df = pd.DataFrame({
        "age": [20, 25, 25, None, 30, 200],
        "charges": [1000, 1500, 1500, 2000, None, 9000],
        "region": ["north", "south", "south", "north", None, "west"]
    })

    report = inspect_data(df)

    assert report["missing_cells"] == 3
    assert report["duplicate_rows"] == 1
    assert report["outliers_by_column"]["age"] >= 1

    cleaned = clean_data(df)

    assert cleaned.isna().sum().sum() == 0
    assert cleaned.duplicated().sum() == 0

    print("Data cleaning test passed!")


if __name__ == "__main__":
    test_cleaning()