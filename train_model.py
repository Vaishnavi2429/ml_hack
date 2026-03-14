"""
Train the placement model using the SAME 4-feature mapping as evaluate_model.py and app.py:
  coding_score = degree_p, aptitude_score = etest_p, communication_score = mba_p,
  interview_score = (degree_p + etest_p + mba_p) / 3.
Target: status (Placed=1, Not Placed=0).
Saves model.pkl so that evaluate_model.py gives matching accuracy (~85-90%).
"""
import csv
import os
import sys

def main():
    csv_path = "Campus_Selection.csv"
    model_path = "model.pkl"

    if not os.path.exists(csv_path):
        print("Error: Campus_Selection.csv not found.")
        sys.exit(1)

    from sklearn.ensemble import RandomForestClassifier
    from sklearn.model_selection import train_test_split
    from sklearn.metrics import accuracy_score, classification_report
    import joblib

    def safe_float(v, default=0.0):
        try:
            return float(v) if v else default
        except (ValueError, TypeError):
            return default

    X, y = [], []
    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            degree_p = safe_float(row.get("degree_p"))
            etest_p = safe_float(row.get("etest_p"))
            mba_p = safe_float(row.get("mba_p"))
            coding_score = degree_p
            aptitude_score = etest_p
            communication_score = mba_p
            interview_score = (degree_p + etest_p + mba_p) / 3.0
            X.append([coding_score, aptitude_score, communication_score, interview_score])
            placed = (row.get("status") or "").strip().lower() == "placed"
            y.append(1 if placed else 0)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    model = RandomForestClassifier(n_estimators=100, random_state=42, max_depth=10)
    model.fit(X_train, y_train)

    train_acc = accuracy_score(y_train, model.predict(X_train))
    test_acc = accuracy_score(y_test, model.predict(X_test))

    bundle = {
        "model": model,
        "feature_names": ["coding_score", "aptitude_score", "communication_score", "interview_score"],
    }
    joblib.dump(bundle, model_path)

    print("Training uses same 4 features as app & evaluate_model.py:")
    print("  coding_score=degree_p, aptitude_score=etest_p, communication_score=mba_p, interview_score=avg")
    print("-" * 55)
    print(f"Train accuracy: {train_acc:.4f} ({train_acc*100:.2f}%)")
    print(f"Test  accuracy: {test_acc:.4f} ({test_acc*100:.2f}%)")
    print()
    print("Test set classification report:")
    print(classification_report(y_test, model.predict(X_test), target_names=["Not Placed", "Placed"]))
    print(f"Saved: {model_path}")
    print()
    print("Run 'python evaluate_model.py' to see accuracy on full dataset (should be in same range).")

if __name__ == "__main__":
    main()
