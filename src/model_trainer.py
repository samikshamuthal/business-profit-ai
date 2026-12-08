
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier
from sklearn.metrics import (
    r2_score,
    mean_absolute_error,
    mean_squared_error,
    accuracy_score,
    classification_report
)

from src.preprocessing import prepare_features


def train_model(df, target_column):
    """Train and compare suitable ML models for the selected target."""

    if target_column not in df.columns:
        raise ValueError("Selected target column does not exist.")

    df = df.dropna(subset=[target_column]).copy()

    if len(df) < 5:
        raise ValueError("At least 5 usable rows are required.")

    X = df.drop(columns=[target_column]).copy()
    y = df[target_column].copy()

    # Remove ID columns from the input features.
    id_cols = [
        col for col in X.columns
        if col.lower() == "id"
        or col.lower().endswith("_id")
    ]
    X = X.drop(columns=id_cols)

    if X.shape[1] == 0:
        raise ValueError("No input features are available.")

    # Detect regression or classification.
    task = (
        "regression"
        if pd.api.types.is_numeric_dtype(y)
        else "classification"
    )

    if task == "classification" and y.nunique() < 2:
        raise ValueError(
            "Classification requires at least two target classes."
        )

    # Split before preprocessing to avoid data leakage.
    stratify = None

    if task == "classification":
        counts = y.value_counts()
        if len(counts) >= 2 and counts.min() >= 2:
            stratify = y

    try:
        X_train, X_test, y_train, y_test = train_test_split(
            X,
            y,
            test_size=0.2,
            random_state=42,
            stratify=stratify
        )
    except ValueError as error:
        raise ValueError(
            f"Could not split the dataset: {error}"
        ) from error

    # Compare candidate models on the same test data.
    if task == "regression":
        candidates = {
            "Linear Regression": LinearRegression(),
            "Random Forest": RandomForestRegressor(
                n_estimators=200,
                random_state=42,
                min_samples_leaf=2
            )
        }
    else:
        candidates = {
            "Logistic Regression": LogisticRegression(
                max_iter=2000,
                random_state=42
            ),
            "Random Forest": RandomForestClassifier(
                n_estimators=200,
                random_state=42,
                class_weight="balanced"
            )
        }

    trained_models = {}
    comparison = {}

    for name, candidate in candidates.items():
        pipeline = Pipeline([
            ("preprocessor", prepare_features(X_train)),
            ("model", candidate)
        ])

        pipeline.fit(X_train, y_train)
        predictions = pipeline.predict(X_test)

        trained_models[name] = pipeline

        if task == "regression":
            comparison[name] = {
                "MAE": float(mean_absolute_error(y_test, predictions)),
                "RMSE": float(
                    mean_squared_error(y_test, predictions) ** 0.5
                ),
                "R2": float(r2_score(y_test, predictions))
            }
        else:
            comparison[name] = {
                "Accuracy": float(
                    accuracy_score(y_test, predictions)
                )
            }

    # Select the model using test-set metrics.
    if task == "regression":
        best_name = min(
            comparison,
            key=lambda name: comparison[name]["MAE"]
        )
    else:
        best_name = max(
            comparison,
            key=lambda name: comparison[name]["Accuracy"]
        )

    best_model = trained_models[best_name]
    predictions = best_model.predict(X_test)
    
    # Calculate feature importance for Random Forest
    feature_importance = None

    if best_name == "Random Forest":
        model_step = best_model.named_steps["model"]
        preprocessor = best_model.named_steps["preprocessor"]

        feature_names = preprocessor.get_feature_names_out()
        importances = model_step.feature_importances_

        feature_importance = (
            pd.DataFrame({
                "Feature": feature_names,
                "Importance": importances
            })
            .sort_values("Importance", ascending=False)
            .reset_index(drop=True)
        )


    if task == "regression":
        results = {
            "R2 Score": round(r2_score(y_test, predictions), 3),
            "Mean Absolute Error": round(
                mean_absolute_error(y_test, predictions), 3
            ),
            "RMSE": round(
                mean_squared_error(y_test, predictions) ** 0.5, 3
            ),
            "Best Model": best_name,
            "Model Comparison": comparison
        }
    else:
        results = {
            "Accuracy": round(
                accuracy_score(y_test, predictions), 3
            ),
            "Best Model": best_name,
            "Model Comparison": comparison,
            "Classification Report": classification_report(
                y_test,
                predictions,
                zero_division=0,
                output_dict=True
            )
        }

    return {
        "task": task,
        "target": target_column,
        "model": best_model,
        "results": results,
        "X_test": X_test,
        "y_test": y_test,
        "predictions": predictions,
        "feature_importance": feature_importance
    }
