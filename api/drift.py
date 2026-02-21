import json
import pandas as pd
import numpy as np
import os
from datetime import datetime
from retrain import retrain_model

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

def calculate_drift():
    print("DRIFT FUNCTION EXECUTED")

    try:
        with open("../ml_model/baseline.json", "r") as f:
            baseline = json.load(f)
    except:
        return {"error": "Baseline not found"}

    try:
        predictions_path = os.path.join(BASE_DIR, "predictions.csv")
        df_live = pd.read_csv(predictions_path)
    except:
        return {
            "drift_score": 0,
            "status": "No live data yet",
            "feature_drift": {}
        }

    feature_scores = {}
    total_z = 0
    count = 0

    # 🔥 Z-Score Drift Calculation
    for feature in baseline:
        if feature in df_live.columns:

            baseline_mean = baseline[feature]["mean"]
            baseline_std = baseline[feature]["std"]

            if baseline_std == 0:
                continue

            live_mean = df_live[feature].mean()

            z_score = abs(live_mean - baseline_mean) / baseline_std

            feature_scores[feature] = round(z_score, 4)

            total_z += z_score
            count += 1

    # --- Calculate Overall Drift Score ---
    if count == 0:
        overall_score = 0
    else:
        overall_score = total_z / count

    # --- Classify Drift ---
    if overall_score < 1:
        status = "No Drift"
    elif overall_score < 2:
        status = "Moderate Drift"
    else:
        status = "High Drift"

    # --- Save Drift History ---
    history_file = os.path.join(BASE_DIR, "drift_history.csv")
    print("Saving drift history at:", os.path.abspath(history_file))

    drift_record = {
        "timestamp": datetime.now().isoformat(),
        "drift_score": round(overall_score, 4),
        "status": status
    }

    file_exists = os.path.isfile(history_file)

    pd.DataFrame([drift_record]).to_csv(
        history_file,
        mode="a",
        header=not file_exists,
        index=False
    )

    # --- Auto Retraining Trigger ---
    try:
        df_history = pd.read_csv(history_file)

        if len(df_history) >= 3:
            last_three = df_history.tail(3)
            statuses = last_three["status"].astype(str).str.strip().str.lower().tolist()

            print("Last three statuses:", statuses)

            if all(s == "high drift" for s in statuses):
                print("⚠ High Drift detected 3 times consecutively.")
                print("⚠ Triggering retraining process...")
                retrain_model(df_live)

    except Exception as e:
        print("Retrain check failed:", e)

    return {
        "status": status,
        "drift_score": round(overall_score, 4),
        "feature_drift": feature_scores
    }