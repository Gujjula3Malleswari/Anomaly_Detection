import os
import sys

# Ensure root directory is in Python path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from model.log_parser import LogParser
from model.anomaly_detector import AnomalyDetector

import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import IsolationForest
from itertools import product
import numpy as np


def train_model(log_file_path, model_output_dir="model", contamination=0.01, n_estimators=200):
    os.makedirs(model_output_dir, exist_ok=True)

    print("🔍 Parsing logs using Drain3...")
    parser = LogParser()
    parsed_logs = parser.parse_file(log_file_path)

    if not parsed_logs:
        print("⚠️ No logs parsed. Exiting.")
        return

    # Add log level to template features if available
    templates = []
    for log in parsed_logs:
        log_level = log.get('log_level') or ''
        template = log.get('template', '')
        if log_level:
            templates.append(f"{log_level}: {template}")
        else:
            templates.append(template)
    print(f"📄 Total unique templates: {len(set(templates))}")

    # Vectorize using TF-IDF
    print("🔠 Vectorizing templates using TF-IDF...")
    vectorizer = TfidfVectorizer()
    X = vectorizer.fit_transform(templates)

    # Train Isolation Forest with tuned parameters
    print(f"🌲 Training Isolation Forest model (contamination={contamination}, n_estimators={n_estimators})...")
    model = IsolationForest(contamination=contamination, n_estimators=n_estimators, random_state=42)
    model.fit(X)

    # Save model and vectorizer
    model_path = os.path.join(model_output_dir, "isolation_forest_model.joblib")
    vectorizer_path = os.path.join(model_output_dir, "tfidf_vectorizer.joblib")

    joblib.dump(model, model_path)
    joblib.dump(vectorizer, vectorizer_path)

    print(f"✅ Model saved to: {model_path}")
    print(f"✅ Vectorizer saved to: {vectorizer_path}")


def grid_search_train_model(log_file_path, model_output_dir="model"):
    # Define parameter grid
    contamination_grid = [0.005, 0.01, 0.02, 0.05]
    n_estimators_grid = [100, 200, 300]
    best_score = -np.inf
    best_params = None
    best_model = None
    best_vectorizer = None
    best_templates = None
    parser = LogParser()
    parsed_logs = parser.parse_file(log_file_path)
    if not parsed_logs:
        print("⚠️ No logs parsed. Exiting.")
        return
    templates = []
    for log in parsed_logs:
        log_level = log.get('log_level') or ''
        template = log.get('template', '')
        if log_level:
            templates.append(f"{log_level}: {template}")
        else:
            templates.append(template)
    for contamination, n_estimators in product(contamination_grid, n_estimators_grid):
        vectorizer = TfidfVectorizer()
        X = vectorizer.fit_transform(templates)
        model = IsolationForest(contamination=contamination, n_estimators=n_estimators, random_state=42)
        model.fit(X)
        preds = model.predict(X)
        # Score: maximize separation (number of anomalies, but not too many)
        anomaly_count = np.sum(preds == -1)
        # Prefer a moderate number of anomalies (not all, not none)
        score = -abs(anomaly_count - (0.01 * len(templates)))  # Target 1% anomalies
        print(f"Tried contamination={contamination}, n_estimators={n_estimators}, anomalies={anomaly_count}")
        if score > best_score:
            best_score = score
            best_params = (contamination, n_estimators)
            best_model = model
            best_vectorizer = vectorizer
            best_templates = templates
    # Save best model
    model_path = os.path.join(model_output_dir, "isolation_forest_model.joblib")
    vectorizer_path = os.path.join(model_output_dir, "tfidf_vectorizer.joblib")
    joblib.dump(best_model, model_path)
    joblib.dump(best_vectorizer, vectorizer_path)
    print(f"Best params: contamination={best_params[0]}, n_estimators={best_params[1]}")
    print(f"✅ Model saved to: {model_path}")
    print(f"✅ Vectorizer saved to: {vectorizer_path}")


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 2 and sys.argv[1] == "grid_search":
        log_file_path = sys.argv[2]
        grid_search_train_model(log_file_path)
    else:
        log_file_path = os.path.join("DATA", "combined_logs.log")  # Default
        train_model(log_file_path)
