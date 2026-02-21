from flask import Flask, request, jsonify
from flask import render_template
import joblib
import pandas as pd
import os
from datetime import datetime
from drift import calculate_drift

app = Flask(__name__)

# Load trained model
model = joblib.load("../ml_model/model.pkl")


# -------------------- PREDICT --------------------
@app.route("/predict", methods=["POST"])
def predict():
    data = request.get_json()

    actual_value = data.pop("actual_value", None)

    df = pd.DataFrame([data])
    prediction = model.predict(df)[0]

    log_data = data.copy()
    log_data["prediction"] = float(prediction)
    log_data["timestamp"] = datetime.now().isoformat()

    if actual_value is not None:
        log_data["actual_value"] = float(actual_value)

    file_exists = os.path.isfile("predictions.csv")

    df_log = pd.DataFrame([log_data])
    df_log.to_csv(
        "predictions.csv",
        mode="a",
        header=not file_exists,
        index=False
    )

    return jsonify({"prediction": float(prediction)})


# -------------------- DRIFT --------------------
@app.route("/drift", methods=["GET"])
def drift_status():
    print("Using drift from:", calculate_drift.__code__.co_filename)
    result = calculate_drift()
    return jsonify(result)



if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)