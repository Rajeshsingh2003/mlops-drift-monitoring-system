import pandas as pd
import json

df = pd.read_csv("data.csv")

features = ["median_income", "housing_median_age", "total_rooms"]

baseline = {}

for feature in features:
    baseline[feature] = {
        "mean": float(df[feature].mean()),
        "std": float(df[feature].std())
    }

with open("../ml_model/baseline.json", "w") as f:
    json.dump(baseline, f, indent=4)

print("Baseline regenerated.")