from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error
import joblib
import os
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_DIR = os.path.join(BASE_DIR, "..", "ml_model")
MODEL_PATH = os.path.join(MODEL_DIR, "model.pkl")
MIN_ROWS = 10  # increase from 20
os.makedirs(MODEL_DIR, exist_ok=True)
def retrain_model(data):

    print("🚀 Retraining started...")

    if len(data) < MIN_ROWS:
        print(f"⚠ Not enough data for retraining (minimum {MIN_ROWS} rows required).")
        return
    
    if "actual_value" not in data.columns:
        print("❌ Target column missing. Cannot retrain.")
        return

    try:
        X = data.drop(["actual_value", "prediction", "timestamp"], axis=1)
        y = data["actual_value"]

        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )

        # Load old model if exists
        if os.path.exists(MODEL_PATH):
            old_model = joblib.load(MODEL_PATH)
            new_model = type(old_model)()
        else:
            print("⚠ No existing model found. Creating fresh model.")
            from sklearn.linear_model import LinearRegression
            new_model = LinearRegression()
            old_model = None

        # Train new model
        new_model.fit(X_train, y_train)
        new_pred = new_model.predict(X_test)
        new_mse = mean_squared_error(y_test, new_pred)

        print("📊 New Model MSE:", new_mse)

        if old_model:
            old_pred = old_model.predict(X_test)
            old_mse = mean_squared_error(y_test, old_pred)
            print("📊 Old Model MSE:", old_mse)
        else:
            old_mse = float("inf")

        # Compare models
        if new_mse < old_mse:
            print("✅ New model is better. Updating...")

            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            model_version_path = os.path.join(MODEL_DIR, f"model_{timestamp}.pkl")

            joblib.dump(new_model, model_version_path)
            joblib.dump(new_model, MODEL_PATH)

            print(f"📦 Saved as {model_version_path}")
            history_path = os.path.join(BASE_DIR, "drift_history.csv")
            if os.path.exists(history_path):
                os.remove(history_path)     

        else:
            print("❌ New model not better. Keeping old model.")

    except Exception as e:
        print("❌ Retraining failed:", str(e))
# Optional: clear drift history after retrain
       