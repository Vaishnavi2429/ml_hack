"""
Evaluate the placement prediction model (model.pkl) and print accuracy.
Uses Campus_Selection.csv with mapped features: degree_p, etest_p, mba_p -> coding, aptitude, communication;
interview = average of the three. Target: status (Placed=1, Not Placed=0).
Uses only stdlib + joblib/sklearn (no pandas).
"""
import csv
import os
import sys

def main():
    model_path = "model.pkl"
    csv_path = "Campus_Selection.csv"

    if not os.path.exists(model_path):
        print("Error: model.pkl not found. Train the model first or ensure model.pkl is in the project root.")
        sys.exit(1)

    if not os.path.exists(csv_path):
        print("Error: Campus_Selection.csv not found. Cannot evaluate without a dataset.")
        sys.exit(1)

    import joblib
    from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

    # Load model
    bundle = joblib.load(model_path)
    model = bundle.get("model")
    if model is None:
        print("Error: model.pkl does not contain a 'model' key.")
        sys.exit(1)

    # Load CSV and map to the 4 features the app uses (no pandas)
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

    # Predict and compute accuracy
    y_pred = model.predict(X)
    acc = accuracy_score(y, y_pred)

    print("Model: model.pkl")
    print("Dataset: Campus_Selection.csv (features mapped: degree_p, etest_p, mba_p -> coding, aptitude, communication; interview = avg)")
    print("-" * 50)
    print(f"Accuracy: {acc:.4f} ({acc*100:.2f}%)")
    print()
    print("Classification report:")
    print(classification_report(y, y_pred, target_names=["Not Placed", "Placed"]))
    print("Confusion matrix:")
    print(confusion_matrix(y, y_pred))
    print("(rows: true, cols: predicted)")
    if acc < 0.75:
        print()
        print("Note: Low accuracy often means this model.pkl was trained with different features or data.")
        print("To get ~88%% again: (1) Copy the same model.pkl from the system where you had 88%%, or")
        print("(2) Retrain here with:  python train_model.py   then run this script again.")

if __name__ == "__main__":
    main()
