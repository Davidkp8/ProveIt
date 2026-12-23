import pandas as pd

FEATURES = [
    "age", "bmi", "sodium", "hemoglobin", "creatinine",
    "stay_days", "followup_calls", "visit_count",
]
TARGET = "readmitted_30d"


def load(path="data/discharges.csv"):
    df = pd.read_csv(path, parse_dates=["discharge_date"])
    df = df.sort_values("discharge_date").reset_index(drop=True)
    df["visit_count"] = df.groupby("patient_id")["discharge_date"].transform("count")
    return df
