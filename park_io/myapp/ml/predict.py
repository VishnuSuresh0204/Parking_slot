# ============================================================
# PARKING OCCUPANCY PREDICTION
# IoT-Based Smart Parking Analytics System
# ============================================================

import os
import joblib
import pandas as pd


# ------------------------------------------------------------
# MODEL PATH
# ------------------------------------------------------------

BASE_DIR = os.path.dirname(
    os.path.abspath(__file__)
)


MODEL_PATH = os.path.join(

    BASE_DIR,

    "parking_model.pkl"

)


# ------------------------------------------------------------
# LOAD MODEL
# ------------------------------------------------------------

model = joblib.load(

    MODEL_PATH

)


# ------------------------------------------------------------
# PREDICT OCCUPANCY
# ------------------------------------------------------------

def predict_occupancy(

    hour,

    day_of_week,

    total_slots

):

    # --------------------------------------------
    # Create input
    # --------------------------------------------

    data = pd.DataFrame({

        "hour": [hour],

        "day_of_week": [day_of_week],

        "total_slots": [total_slots]

    })


    # --------------------------------------------
    # Prediction
    # --------------------------------------------

    prediction = model.predict(

        data

    )


    # --------------------------------------------
    # Convert to integer
    # --------------------------------------------

    predicted_occupancy = round(

        prediction[0]

    )


    # --------------------------------------------
    # Keep within slot limits
    # --------------------------------------------

    predicted_occupancy = max(

        0,

        min(
            total_slots,
            predicted_occupancy
        )

    )


    return predicted_occupancy


# ------------------------------------------------------------
# QUICK MANUAL TEST
# Run this file directly to sanity-check the model:
#     python myapp/ml/predict.py
# ------------------------------------------------------------

if __name__ == "__main__":

    result = predict_occupancy(

        hour=18,

        day_of_week=0,

        total_slots=100

    )

    print(
        "Predicted occupied slots:",
        result
    )

    print(
        "Predicted available slots:",
        100 - result
    )