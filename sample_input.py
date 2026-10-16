import numpy as np

from crop_ml.data import FEATURES, load_dataset
from crop_ml.benchmark import build_tabpfn

# Replace these example values with your incoming input.
reading = {
    "N": 90,
    "P": 42,
    "K": 43,
    "temperature": 25,
    "humidity": 80,
    "ph": 6.5,
    "rainfall": 200,
}

# Load the reference training data and initialize the model.
X, y = load_dataset()
model = build_tabpfn(device="cuda", seed=42)
model.fit(np.asarray(X), np.asarray(y))

# Preserve the feature order expected by the model.
sample = np.asarray([[reading[name] for name in FEATURES]], dtype=float)

probabilities = model.predict_proba(sample)[0]
top_indices = np.argsort(probabilities)[::-1][:3]

for index in top_indices:
    print(f"{model.classes_[index]}: {probabilities[index]:.2%}")