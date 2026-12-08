
import pandas as pd


def detect_feature_types(df):
    """Identify numeric, categorical, date, and ID-like columns."""

    numeric_features = []
    categorical_features = []
    date_features = []
    id_features = []

    for column in df.columns:
        name = str(column).lower()

        # Identify ID-like columns
        if (
            name == "id"
            or name.endswith("_id")
            or name.startswith("id_")
        ):
            id_features.append(column)
            continue

        # Identify date columns
        if (
            pd.api.types.is_datetime64_any_dtype(df[column])
            or "date" in name
            or name.endswith("_at")
        ):
            date_features.append(column)
            continue

        if pd.api.types.is_numeric_dtype(df[column]):
            numeric_features.append(column)
        else:
            categorical_features.append(column)

    return {
        "numeric": numeric_features,
        "categorical": categorical_features,
        "date": date_features,
        "id": id_features,
    }


def extract_date_features(df, date_columns=None):
    """Extract year, month, quarter, and day from date columns."""

    result = df.copy()

    if date_columns is None:
        date_columns = detect_feature_types(result)["date"]

    for column in date_columns:
        if column not in result.columns:
            continue

        dates = pd.to_datetime(result[column], errors="coerce")

        result[f"{column}_Year"] = dates.dt.year
        result[f"{column}_Month"] = dates.dt.month
        result[f"{column}_Quarter"] = dates.dt.quarter
        result[f"{column}_Day"] = dates.dt.day
        result[f"{column}_DayOfWeek"] = dates.dt.dayofweek

    return result

from sklearn.feature_selection import mutual_info_regression, mutual_info_classif
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import OrdinalEncoder
from sklearn.preprocessing import LabelEncoder


def select_features(df, target_column, top_n=10):
    """Rank input features by mutual information with the target."""

    if target_column not in df.columns:
        raise ValueError("Target column does not exist.")

    data = df.dropna(subset=[target_column]).copy()

    if len(data) < 5:
        raise ValueError("At least 5 usable rows are required.")

    y = data[target_column]
    X = data.drop(columns=[target_column])

    # Remove ID-like columns from candidate features.
    id_columns = detect_feature_types(X)["id"]
    X = X.drop(columns=id_columns)

    if X.empty:
        raise ValueError("No features are available for selection.")

    # Convert date columns into useful numeric date features.
    X = extract_date_features(X)

    date_columns = detect_feature_types(X)["date"]
    X = X.drop(columns=date_columns)

    # Remove columns that contain no useful variation.
    X = X.loc[:, X.nunique(dropna=False) > 1]

    if X.empty:
        raise ValueError("No varying features are available.")

    numeric_columns = X.select_dtypes(include="number").columns.tolist()
    categorical_columns = [
        col for col in X.columns if col not in numeric_columns
    ]

    transformers = []

    if numeric_columns:
        transformers.append((
            "numeric",
            Pipeline([
                ("imputer", SimpleImputer(strategy="median"))
            ]),
            numeric_columns
        ))

    if categorical_columns:
        transformers.append((
            "categorical",
            Pipeline([
                ("imputer", SimpleImputer(strategy="most_frequent")),
                ("encoder", OrdinalEncoder(
                    handle_unknown="use_encoded_value",
                    unknown_value=-1
                ))
            ]),
            categorical_columns
        ))

    preprocessor = ColumnTransformer(transformers)
    X_encoded = preprocessor.fit_transform(X)

    # Determine whether the target is numeric or categorical.
    if pd.api.types.is_numeric_dtype(y):
        task = "regression"
        y_encoded = pd.to_numeric(y, errors="coerce")
        valid = y_encoded.notna()

        X_encoded = X_encoded[valid.to_numpy()]
        y_encoded = y_encoded[valid].to_numpy()

        score_function = mutual_info_regression
    else:
        task = "classification"
        y_encoded = LabelEncoder().fit_transform(y.astype(str))
        score_function = mutual_info_classif

    scores = score_function(
        X_encoded,
        y_encoded,
        random_state=42
    )

    # Map encoded columns back to their original feature names.
    feature_names = preprocessor.get_feature_names_out()

    ranking = pd.DataFrame({
        "Feature": feature_names,
        "Importance Score": scores
    })

    ranking["Feature"] = ranking["Feature"].str.replace(
        r"^(numeric|categorical)__",
        "",
        regex=True
    )

    ranking = ranking.sort_values(
        "Importance Score",
        ascending=False
    ).head(max(1, int(top_n)))

    return ranking.reset_index(drop=True)
