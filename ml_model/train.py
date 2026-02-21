import pandas as pd
import joblib
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error

# Load dataset
df = pd.read_csv("data.csv")

# Select features (simple & safe)
features = ["median_income", "housing_median_age", "total_rooms"]
target = "median_house_value"

X = df[features]
y = df[target]

# Train-test split
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# Train model
model = LinearRegression()
model.fit(X_train, y_train)

# Evaluate model
predictions = model.predict(X_test)
mse = mean_squared_error(y_test, predictions)

print("Model trained successfully")
print("Mean Squared Error:", mse)

# Save model
joblib.dump(model, "model.pkl")
print("Model saved as model.pkl")