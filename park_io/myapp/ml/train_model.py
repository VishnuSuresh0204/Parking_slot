# ============================================================
# PARKING OCCUPANCY ML MODEL
# IoT-Based Smart Parking Analytics System
# ============================================================

import os
import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor

from sklearn.metrics import (
    mean_absolute_error,
    r2_score
)


# ------------------------------------------------------------
# PATHS
# ------------------------------------------------------------

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

CSV_PATH = os.path.join(BASE_DIR, "parking_dataset.csv")

MODEL_PATH = os.path.join(BASE_DIR, "parking_model.pkl")


# ------------------------------------------------------------
# LOAD DATASET
# ------------------------------------------------------------

df = pd.read_csv(
    CSV_PATH
)


print("Dataset loaded successfully.")

print()

print(df.head())


# ------------------------------------------------------------
# INPUT FEATURES
# ------------------------------------------------------------

X = df[
    [
        "hour",
        "day_of_week",
        "total_slots"
    ]
]


# ------------------------------------------------------------
# TARGET
# ------------------------------------------------------------

y = df[
    "occupied_slots"
]


# ------------------------------------------------------------
# TRAIN / TEST SPLIT
# ------------------------------------------------------------

X_train, X_test, y_train, y_test = train_test_split(

    X,
    y,

    test_size=0.20,

    random_state=42
)


print()

print("Training records:", len(X_train))

print("Testing records:", len(X_test))


# ------------------------------------------------------------
# CREATE MODEL
# ------------------------------------------------------------

model = RandomForestRegressor(

    n_estimators=100,

    random_state=42

)


# ------------------------------------------------------------
# TRAIN MODEL
# ------------------------------------------------------------

model.fit(

    X_train,

    y_train

)


print()

print("Model training completed.")


# ------------------------------------------------------------
# PREDICTION
# ------------------------------------------------------------

y_pred = model.predict(

    X_test

)


# ------------------------------------------------------------
# MODEL EVALUATION
# ------------------------------------------------------------

mae = mean_absolute_error(

    y_test,

    y_pred

)


r2 = r2_score(

    y_test,

    y_pred

)


print()

print("==============================")

print("MODEL EVALUATION")

print("==============================")


print(
    "Mean Absolute Error:",
    round(mae, 2)
)


print(
    "R2 Score:",
    round(r2, 2)
)


# ------------------------------------------------------------
# SAVE MODEL
# ------------------------------------------------------------

joblib.dump(

    model,

    MODEL_PATH

)


print()

print(
    "Model saved as:",
    MODEL_PATH
)