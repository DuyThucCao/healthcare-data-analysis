"""Do repeated admissions inflate the test score?

The source file repeats thousands of admissions with only the age changed. This
script compares cross-validation on all rows with cross-validation on one row per
admission. It needs pandas and scikit-learn and runs in about half a minute.

    python analysis/leakage_check.py
"""

from pathlib import Path

import pandas as pd
from sklearn.compose import make_column_transformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_validate
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

DATA = Path(__file__).resolve().parents[1] / "data/healthcare_prediction_dataset.csv"
CATEGORICAL = ["Gender", "Blood Type", "Medical Condition", "Insurance Provider",
               "Admission Type", "Medication", "Weekday"]
NUMERIC = ["Age", "Billing Amount", "Length of Stay"]

df = pd.read_csv(DATA)
df = df[df["Billing Amount"] > 0].copy()
repeated = df.duplicated([c for c in df.columns if c != "Age"])
admitted = pd.to_datetime(df["Date of Admission"])
df["Weekday"] = admitted.dt.day_name()
df["Length of Stay"] = (pd.to_datetime(df["Discharge Date"]) - admitted).dt.days
df["Abnormal"] = (df["Test Results"] == "Abnormal").astype(int)
print(f"{len(df):,} rows, {repeated.sum():,} repeat an earlier admission\n")

models = {
    "Logistic regression": LogisticRegression(max_iter=500),
    "Random forest": RandomForestClassifier(100, min_samples_leaf=5, n_jobs=-1, random_state=1),
}
for label, data in {"All rows": df, "One row per admission": df[~repeated]}.items():
    print(f"{label}: always answering 'not abnormal' is right {1 - data['Abnormal'].mean():.1%} of the time")
    for name, model in models.items():
        pipeline = make_pipeline(
            make_column_transformer((OneHotEncoder(), CATEGORICAL), (StandardScaler(), NUMERIC)), model)
        scores = cross_validate(pipeline, data[CATEGORICAL + NUMERIC], data["Abnormal"],
                                cv=StratifiedKFold(5, shuffle=True, random_state=1),
                                scoring=["roc_auc", "accuracy"])
        print(f"  {name:20s} AUC {scores['test_roc_auc'].mean():.2f}, accuracy {scores['test_accuracy'].mean():.1%}")
