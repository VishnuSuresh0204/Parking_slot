# ============================================================
# DATASET GENERATION
# IoT-Based Smart Parking Analytics System
# ============================================================

import os
import pandas as pd
import numpy as np

from datetime import datetime, timedelta


# ------------------------------------------------------------
# PATHS
# ------------------------------------------------------------

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

CSV_PATH = os.path.join(BASE_DIR, "parking_dataset.csv")


# ------------------------------------------------------------
# SETTINGS
# ------------------------------------------------------------

TOTAL_SLOTS = 100

START_DATE = datetime(2026, 1, 1)

NUMBER_OF_DAYS = 180


# ------------------------------------------------------------
# CREATE DATA
# ------------------------------------------------------------

data = []

np.random.seed(42)


for day in range(NUMBER_OF_DAYS):

    current_date = START_DATE + timedelta(days=day)

    day_of_week = current_date.weekday()

    for hour in range(24):

        # --------------------------------------------
        # Base occupancy according to time
        # --------------------------------------------

        if 0 <= hour < 6:

            occupancy = 10

        elif 6 <= hour < 9:

            occupancy = 30 + (hour - 6) * 12

        elif 9 <= hour < 12:

            occupancy = 65

        elif 12 <= hour < 14:

            occupancy = 75

        elif 14 <= hour < 17:

            occupancy = 60

        elif 17 <= hour < 21:

            occupancy = 85

        else:

            occupancy = 35

        # --------------------------------------------
        # Weekend adjustment
        # --------------------------------------------

        if day_of_week >= 5:

            occupancy += 10

        # --------------------------------------------
        # Random variation
        # --------------------------------------------

        random_change = np.random.randint(-8, 9)

        occupancy += random_change

        # --------------------------------------------
        # Keep occupancy within valid range
        # --------------------------------------------

        occupancy = max(
            0,
            min(TOTAL_SLOTS, occupancy)
        )

        available = TOTAL_SLOTS - occupancy

        # --------------------------------------------
        # Store record
        # --------------------------------------------

        data.append({

            "date": current_date.date(),

            "hour": hour,

            "day_of_week": day_of_week,

            "total_slots": TOTAL_SLOTS,

            "occupied_slots": occupancy,

            "available_slots": available

        })


# ------------------------------------------------------------
# CREATE DATAFRAME
# ------------------------------------------------------------

df = pd.DataFrame(data)


# ------------------------------------------------------------
# SAVE DATASET
# ------------------------------------------------------------

df.to_csv(
    CSV_PATH,
    index=False
)


print("Parking dataset created successfully.")

print()

print("Saved to:", CSV_PATH)

print()

print("Total records:", len(df))

print()

print(df.head())

print()

print(df.describe())