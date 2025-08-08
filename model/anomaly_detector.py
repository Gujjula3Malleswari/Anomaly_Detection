import os
import json
import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import IsolationForest
import re

CRITICAL_KEYWORDS = [
    "CRITICAL", "ERROR", "FAILURE", "EXCEPTION", "FATAL", "UNAUTHORIZED",
    "DISK FAILURE", "KERNEL PANIC", "OUT OF MEMORY", "NULLPOINTEREXCEPTION"
]

class AnomalyDetector:
    def __init__(self, model_path="model/isolation_forest_model.joblib", vectorizer_path="model/tfidf_vectorizer.joblib"):
        self.model_path = model_path
        self.vectorizer_path = vectorizer_path

        # Load model and vectorizer
        self.model = joblib.load(self.model_path)
        self.vectorizer = joblib.load(self.vectorizer_path)

    def extract_severity(self, log_line):
        # Common log levels
        levels = ["DEBUG", "INFO", "WARN", "WARNING", "ERROR", "FATAL", "CRITICAL"]
        for level in levels:
            if re.search(rf"\b{level}\b", log_line, re.IGNORECASE):
                return level.upper()
        return "UNKNOWN"

    def detect_anomalies(self, parsed_logs):
        if not parsed_logs:
            return []

        templates = [log['template'] for log in parsed_logs]
        X = self.vectorizer.transform(templates)

        predictions = self.model.predict(X)  # -1 for anomaly, 1 for normal
        scores = self.model.decision_function(X)  # The lower, the more abnormal

        anomalies = []
        for i, log in enumerate(parsed_logs):
            ml_anomaly = (predictions[i] == -1)
            rule_anomaly = any(keyword.lower() in log['raw_log'].lower() for keyword in CRITICAL_KEYWORDS)
            is_anomaly = ml_anomaly or rule_anomaly
            if is_anomaly:
                severity_level = self.extract_severity(log['raw_log'])
                anomaly = {
                    'line_number': log['line_number'],
                    'severity': severity_level,
                    'type': log.get('template', 'Unknown'),
                    'confidence': float(-scores[i]) if ml_anomaly else 1.0,
                    'description': log.get('template', ''),
                    'raw_log': log['raw_log'],
                }
                anomalies.append(anomaly)

        anomalies.sort(key=lambda x: x['line_number'])
        return anomalies
