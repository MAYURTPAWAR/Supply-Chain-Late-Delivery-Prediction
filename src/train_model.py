"""Train and evaluate a baseline late-delivery risk classifier."""
from pathlib import Path
import argparse
import re
import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.metrics import classification_report, roc_auc_score, confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

TARGET_CANDIDATES = ["Late_delivery_risk", "late_delivery_risk"]

def find_column(df, candidates):
    lookup = {re.sub(r"[^a-z0-9]", "", c.lower()): c for c in df.columns}
    for candidate in candidates:
        key = re.sub(r"[^a-z0-9]", "", candidate.lower())
        if key in lookup:
            return lookup[key]
    return None

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", required=True, help="Path to DataCo CSV")
    parser.add_argument("--target", default=None, help="Optional target column override")
    args = parser.parse_args()
    df = pd.read_csv(args.data, encoding="latin1", low_memory=False)
    target = args.target or find_column(df, TARGET_CANDIDATES)
    if not target or target not in df:
        raise ValueError("Could not find Late_delivery_risk. Pass --target with the correct column name.")

    # Remove identifiers, free-text fields and columns that reveal actual delivery outcome.
    leakage_or_id = [
        "Days for shipping (real)", "Delivery Status", "Late_delivery_risk",
        "Order Id", "Order Item Id", "Order Customer Id", "Customer Email",
        "Customer Password", "Customer Fname", "Customer Lname", "Customer Street",
        "Order Zipcode", "Product Description", "Product Image"
    ]
    drop = [c for c in df.columns if c in leakage_or_id and c != target]
    X = df.drop(columns=[target] + drop, errors="ignore").copy()
    y = pd.to_numeric(df[target], errors="coerce")
    valid = y.notna()
    X, y = X.loc[valid], y.loc[valid].astype(int)
    # Drop very high-cardinality identifiers and columns with no useful variation.
    X = X.loc[:, X.nunique(dropna=False) > 1]
    high_card = [c for c in X if X[c].nunique(dropna=True) > 0.8 * len(X)]
    X = X.drop(columns=high_card)

    numeric = X.select_dtypes(include="number").columns.tolist()
    categorical = X.select_dtypes(exclude="number").columns.tolist()
    transformers = []
    if numeric:
        transformers.append(("num", SimpleImputer(strategy="median"), numeric))
    if categorical:
        cat_pipe = Pipeline([("imputer", SimpleImputer(strategy="most_frequent")),
                             ("onehot", OneHotEncoder(handle_unknown="ignore"))])
        transformers.append(("cat", cat_pipe, categorical))
    if not transformers:
        raise ValueError("No usable feature columns found.")

    model = Pipeline([
        ("preprocess", ColumnTransformer(transformers)),
        ("classifier", RandomForestClassifier(n_estimators=250, min_samples_leaf=2,
                                               class_weight="balanced", random_state=42,
                                               n_jobs=-1))
    ])
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    model.fit(X_train, y_train)
    pred = model.predict(X_test)
    print("\nClassification report\n", classification_report(y_test, pred, zero_division=0))
    print("Confusion matrix:\n", confusion_matrix(y_test, pred))
    if y_test.nunique() == 2:
        print("ROC-AUC:", round(roc_auc_score(y_test, model.predict_proba(X_test)[:, 1]), 4))

    out = Path("outputs")
    out.mkdir(exist_ok=True)
    joblib.dump(model, out / "late_delivery_model.joblib")
    print(f"Saved model to {out / 'late_delivery_model.joblib'}")
    print("Note: review the feature set for leakage against your exact dataset version.")

if __name__ == "__main__":
    main()
