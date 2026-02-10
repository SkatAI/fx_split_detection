import argparse
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, accuracy_score
from sklearn.model_selection import train_test_split

from config import load_config


def main() -> None:
    cfg = load_config()
    clf_cfg = cfg.get("classifier", {})

    parser = argparse.ArgumentParser(description="Train intent classifier on pre-computed embeddings.")
    parser.add_argument(
        "--embeddings",
        type=Path,
        default=Path(clf_cfg.get("embeddings", "data/embeddings/message_embeddings.npy")),
    )
    parser.add_argument(
        "--meta",
        type=Path,
        default=Path(clf_cfg.get("meta", "data/embeddings/message_embeddings_meta.csv")),
    )
    parser.add_argument(
        "--out-model",
        type=Path,
        default=Path(clf_cfg.get("model_path", "data/models/intent_classifier.joblib")),
    )
    args = parser.parse_args()

    X = np.load(args.embeddings)
    meta = pd.read_csv(args.meta)
    if "intent" not in meta.columns:
        raise ValueError("Metadata CSV must contain an 'intent' column.")
    y = meta["intent"].values

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, stratify=y, random_state=42
    )

    clf = LogisticRegression(max_iter=1000)
    clf.fit(X_train, y_train)

    y_pred = clf.predict(X_test)
    print(classification_report(y_test, y_pred))
    print(f"Accuracy: {accuracy_score(y_test, y_pred):.4f}")

    args.out_model.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(clf, args.out_model)
    print(f"Saved model: {args.out_model}")


if __name__ == "__main__":
    main()
