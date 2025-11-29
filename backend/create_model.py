import numpy as np
from sklearn.ensemble import RandomForestRegressor
from joblib import dump
from pathlib import Path
import os

# Create models directory
MODEL_DIR = Path('ml/models')
MODEL_DIR.mkdir(parents=True, exist_ok=True)

# Generate synthetic training data for sensor-based prediction
np.random.seed(42)
n_samples = 1000

# Generate sensor data
temperature = np.random.uniform(15, 35, n_samples)  # 15-35°C
humidity = np.random.uniform(30, 90, n_samples)     # 30-90%
soil_moisture = np.random.uniform(20, 80, n_samples)  # 20-80%

# Create synthetic yield based on sensor data
# Higher humidity and moderate temperature generally better for crops
# Optimal temperature around 25°C, humidity around 60-70%, soil moisture 50-70%
yield_base = (
    (100 - abs(temperature - 25)) * 0.02 +  # Temperature factor
    (humidity - 30) * 0.01 +                # Humidity factor  
    (soil_moisture - 20) * 0.015            # Soil moisture factor
)

# Add some noise
yield_synthetic = yield_base + np.random.normal(0, 0.5, n_samples)
yield_synthetic = np.maximum(yield_synthetic, 0)  # Ensure non-negative

# Prepare training data
X = np.column_stack([temperature, humidity, soil_moisture])
y = yield_synthetic

# Train model
model = RandomForestRegressor(n_estimators=50, random_state=42)
model.fit(X, y)

# Save model
model_path = MODEL_DIR / 'yield_model.joblib'
dump(model, model_path)

print(f"Model trained and saved to {model_path}")
print(f"Model score: {model.score(X, y):.3f}")
print("Model expects features: [temperature, humidity, soil_moisture]")