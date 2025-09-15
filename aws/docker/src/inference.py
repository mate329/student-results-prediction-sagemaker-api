#!/usr/bin/env python3

"""
SageMaker XGBoost inference script.
Simple and clean implementation.
"""

import os
import json
import joblib
import pandas as pd
from sklearn.preprocessing import LabelEncoder

# Define categorical columns (must match training script exactly)
CATEGORICAL_COLS = [
    'Parental_Involvement', 'Access_to_Resources', 'Extracurricular_Activities',
    'Motivation_Level', 'Internet_Access', 'Family_Income', 'Teacher_Quality',
    'School_Type', 'Peer_Influence', 'Learning_Disabilities', 'Parental_Education_Level',
    'Distance_from_Home', 'Gender'
]


def model_fn(model_dir: str) -> dict:
    """Load the model and encoders from the specified directory."""
    model = joblib.load(os.path.join(model_dir, "final_model.pkl"))
    encoders = joblib.load(os.path.join(model_dir, "label_encoders.pkl"))
    return {"model": model, "encoders": encoders}


def input_fn(request_body, content_type: str) -> pd.DataFrame:
    """Parse input data into DataFrame."""
    if content_type == 'application/json':
        data = json.loads(request_body)
        return pd.DataFrame([data]) if isinstance(data, dict) else pd.DataFrame(data)
    else:
        raise ValueError(f"Unsupported content type: {content_type}")


def predict_fn(input_data: pd.DataFrame, model_dict: dict) -> list:
    """Generate predictions using the model."""
    model = model_dict["model"]
    encoders = model_dict["encoders"]

    data = input_data.copy()

    # Encode categorical columns
    for col in CATEGORICAL_COLS:
        if col in data.columns:
            if col in encoders:
                # Use saved encoder
                data[col] = encoders[col].transform(data[col].astype(str))
            else:
                # Fallback: factorize unseen categorical column
                data[col], _ = pd.factorize(data[col].astype(str))

    # Ensure all non-categorical are numeric
    for col in data.columns:
        if data[col].dtype == "object":
            data[col], _ = pd.factorize(data[col].astype(str))

    predictions = model.predict(data)
    return predictions.tolist()


def output_fn(predictions: list, content_type: str) -> str:
    """Format predictions as JSON."""
    if content_type == 'application/json':
        return json.dumps({"predictions": predictions})
    else:
        raise ValueError(f"Unsupported content type: {content_type}")


def predict(body: dict, model_dict: dict) -> dict:
    """
    Generate predictions for Flask serving (compatible with serve.py).
    Expected input: {"features": {"col1": "val1", "col2": "val2", ...}}
    """
    # Handle both {"features": {...}} and direct {...} formats
    if "features" in body:
        features = body["features"]
    else:
        features = body
    
    # Convert to DataFrame with proper structure
    df = pd.DataFrame([features])
    
    # Use the predict_fn logic
    predictions = predict_fn(df, model_dict)
    
    return {"predictions": predictions}
