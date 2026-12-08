
import pandas as pd


def predict_new_data(model, input_data):
    """Generate predictions for new rows using a trained pipeline."""

    if not isinstance(input_data, pd.DataFrame):
        input_data = pd.DataFrame(input_data)

    return model.predict(input_data)
