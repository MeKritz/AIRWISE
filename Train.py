import pickle
import pandas as pd
from sklearn.ensemble import RandomForestRegressor

# Load dataset
df = pd.read_csv("bangalore_airwise_dataset.csv")

# Exact feature columns used in UI
feature_cols = [
    "latitude",
    "longitude",
    "temperature",
    "humidity",
    "wind_speed",
    "pressure",
    "rainfall",
    "hour",
    "day_of_week",
    "month",
    "NO2",
    "SO2",
    "CO",
    "O3",
    "PM10",
]

X = df[feature_cols]
y = df["PM2_5"]

# Train model
model = RandomForestRegressor(n_estimators=100, random_state=42)
model.fit(X, y)

# Save model file
with open("final_aqi_model.pkl", "wb") as f:
    pickle.dump(model, f)

print("✅ Model successfully trained and saved to final_aqi_model.pkl")