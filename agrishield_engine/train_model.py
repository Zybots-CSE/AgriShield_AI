"""
train_model.py
Trains and serializes the multi-class Random Forest crop classifier
using the Kaggle Precision Agriculture dataset.
Saves model artifacts to agrishield_engine/models/
"""

import os
import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score
from sklearn.preprocessing import LabelEncoder

from agrishield_engine.config import (
    ML_TRAINING_CSV,
    RANDOM_FOREST_MODEL_PATH,
    LABEL_ENCODER_PATH,
    MODELS_DIR,
)

def train_crop_model():
    print("[*] Loading training dataset from:", ML_TRAINING_CSV)
    df = pd.read_csv(ML_TRAINING_CSV)
    print(f"[*] Dataset shape: {df.shape[0]} rows x {df.shape[1]} columns")

    features = ['N', 'P', 'K', 'temperature', 'humidity', 'ph', 'rainfall']
    X = df[features]
    y = df['label']

    le = LabelEncoder()
    y_encoded = le.fit_transform(y)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y_encoded, test_size=0.2, random_state=42, stratify=y_encoded
    )

    print("[*] Training Random Forest Classifier (n_estimators=100, max_depth=12)...")
    clf = RandomForestClassifier(
        n_estimators=100,
        max_depth=12,
        random_state=42,
        n_jobs=-1
    )
    clf.fit(X_train, y_train)

    y_pred = clf.predict(X_test)
    acc = accuracy_score(y_test, y_pred)
    print(f"[+] Model Accuracy on Test Set: {acc * 100:.2f}%")

    os.makedirs(MODELS_DIR, exist_ok=True)
    
    print("[*] Saving model artifacts to:", MODELS_DIR)
    joblib.dump(clf, RANDOM_FOREST_MODEL_PATH)
    joblib.dump(le, LABEL_ENCODER_PATH)

    metadata = {
        "features": features,
        "classes": list(le.classes_),
        "accuracy": float(acc),
        "n_estimators": 100,
        "max_depth": 12,
    }
    meta_path = MODELS_DIR / "model_metadata.joblib"
    joblib.dump(metadata, meta_path)
    print(f"[+] Model and artifacts successfully serialized ({len(le.classes_)} classes)!")

if __name__ == "__main__":
    train_crop_model()
