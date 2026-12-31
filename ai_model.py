from datetime import datetime
import numpy as np
from sklearn.ensemble import RandomForestRegressor

# Demonstration historical consumption examples: (available portions, typical demand)
TRAINING_DATA = [
    (10, 8), (15, 12), (20, 15), (25, 18), (30, 22),
    (12, 9), (18, 14), (22, 16), (28, 20), (35, 25),
    (8, 7), (40, 29), (50, 36), (16, 11), (24, 17)
]

_model = RandomForestRegressor(n_estimators=80, random_state=42)
X = np.array([[quantity, demand] for quantity, demand in TRAINING_DATA])
y = np.array([max(0, quantity - demand) for quantity, demand in TRAINING_DATA])
_model.fit(X, y)

def predict_surplus(available_quantity, historical_consumption):
    """Predict surplus portions from quantity and historical consumption."""
    prediction = _model.predict([[available_quantity, historical_consumption]])[0]
    return max(0, min(int(round(prediction)), int(available_quantity)))

def recommendation(surplus, expiry):
    try:
        hours_left = (datetime.fromisoformat(expiry) - datetime.now()).total_seconds() / 3600
    except ValueError:
        hours_left = 24
    if surplus <= 0:
        return "Demand is expected to cover the available quantity. No surplus action is needed."
    if hours_left <= 4:
        return f"About {surplus} portions may remain. Expiry is approaching: prioritize donation or free distribution immediately, if food-safety rules permit."
    return f"About {surplus} portions may remain. Offer a discount to sell them quickly, or arrange donation to a registered charitable organization."
