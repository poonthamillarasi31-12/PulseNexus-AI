import pandas as pd
from database import get_patient_data

df = get_patient_data()

print("WAITING TIME DISTRIBUTION")
print(df["waiting_time_minutes"].describe())

print("\nWAITING TIME BY PRIORITY")
print(
    df.groupby("priority")["waiting_time_minutes"]
    .agg(["count", "mean", "min", "max"])
)

print("\nWAITING TIME BY DEPARTMENT")
print(
    df.groupby("department")["waiting_time_minutes"]
    .agg(["count", "mean", "min", "max"])
)