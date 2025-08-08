import os
import sys
import joblib
import pandas as pd

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from model.log_parser import LogParser


# 🚨 Rule-based critical keywords (you can expand this list)
CRITICAL_KEYWORDS = [
    "CRITICAL", "ERROR", "FAILURE", "EXCEPTION", "FATAL", "UNAUTHORIZED",
    "DISK FAILURE", "KERNEL PANIC", "OUT OF MEMORY", "NULLPOINTEREXCEPTION"
]


def detect_anomalies(log_file_path, model_dir="model", output_csv="detection_results.csv"):
    # Load model and vectorizer
    model_path = os.path.join(model_dir, "isolation_forest_model.joblib")
    vectorizer_path = os.path.join(model_dir, "tfidf_vectorizer.joblib")

    if not os.path.exists(model_path) or not os.path.exists(vectorizer_path):
        print("❌ Model or vectorizer not found. Please train the model first.")
        return

    print("📥 Loading model and vectorizer...")
    model = joblib.load(model_path)
    vectorizer = joblib.load(vectorizer_path)

    print("📄 Parsing logs...")
    parser = LogParser()
    parsed_logs = parser.parse_file(log_file_path)

    if not parsed_logs:
        print("❌ No logs parsed. Exiting.")
        return

    templates = [log['template'] for log in parsed_logs]
    X = vectorizer.transform(templates)

    print("🔍 Predicting anomalies...")
    predictions = model.predict(X)  # -1 = anomaly, 1 = normal

    results = []
    anomaly_count = 0
    rule_count = 0

    for log, pred in zip(parsed_logs, predictions):
        ml_anomaly = (pred == -1)

        # Check for critical keywords in raw log
        rule_anomaly = any(keyword.lower() in log['raw_log'].lower() for keyword in CRITICAL_KEYWORDS)

        # Final decision: If either ML or rule flags it, mark as anomaly
        is_anomaly = ml_anomaly or rule_anomaly

        if is_anomaly:
            anomaly_count += 1
            if rule_anomaly and not ml_anomaly:
                rule_count += 1

        log["anomaly"] = "Yes" if is_anomaly else "No"
        log["anomaly_source"] = (
            "Both" if ml_anomaly and rule_anomaly else
            "Rule" if rule_anomaly else
            "ML" if ml_anomaly else
            "None"
        )

        results.append(log)

    # Save results to CSV
    df = pd.DataFrame(results)
    df.to_csv(output_csv, index=False)

    # 🧮 Print summary
    total = len(parsed_logs)
    print("\n📊 Detection Summary:")
    print(f"🔢 Total logs processed: {total}")
    print(f"✅ Normal logs: {total - anomaly_count}")
    print(f"❗ Anomalous logs: {anomaly_count}")
   


if __name__ == "__main__":
    log_file_path = "DATA/charitha_system_logs.txt"
    detect_anomalies(log_file_path)
