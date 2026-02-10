import argparse
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sentence_transformers import SentenceTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, accuracy_score
from sklearn.model_selection import train_test_split

from config import load_config


def _embed(input_csv: Path, out_dir: Path, embed_model: str) -> tuple[np.ndarray, pd.DataFrame]:
    """Embed messages and save artifacts to out_dir. Returns (embeddings, metadata)."""
    df = pd.read_csv(input_csv)
    if "text" not in df.columns:
        raise ValueError("Input CSV must contain a 'text' column.")
    texts = df["text"].astype(str).tolist()
    if not texts:
        raise ValueError("Input CSV has no rows to embed.")

    model = SentenceTransformer(embed_model)
    embeddings = model.encode(texts, convert_to_numpy=True)

    out_dir.mkdir(parents=True, exist_ok=True)
    np.save(out_dir / "message_embeddings.npy", embeddings)
    metadata_cols = [col for col in ["id", "intent", "text"] if col in df.columns]
    meta = df[metadata_cols]
    meta.to_csv(out_dir / "message_embeddings_meta.csv", index=False)

    print(f"Embeddings shape: {embeddings.shape}")
    print(f"Saved: {out_dir / 'message_embeddings.npy'}")
    print(f"Saved: {out_dir / 'message_embeddings_meta.csv'}")
    return embeddings, meta


def main() -> None:
    cfg = load_config()
    gen_cfg = cfg.get("generator", {})
    emb_cfg = cfg.get("embeddings", {})
    clf_cfg = cfg.get("classifier", {})

    parser = argparse.ArgumentParser(description="Embed messages and train intent classifier.")
    parser.add_argument(
        "--in", dest="input_csv", type=Path,
        default=Path(gen_cfg.get("out", "data/raw/messages.csv")),
    )
    parser.add_argument(
        "--out-dir", type=Path,
        default=Path(emb_cfg.get("out_dir", "data/embeddings")),
    )
    parser.add_argument(
        "--embed-model", type=str,
        default=cfg.get("embed_model", "all-MiniLM-L6-v2"),
    )
    parser.add_argument(
        "--out-model", type=Path,
        default=Path(clf_cfg.get("model_path", "data/models/intent_classifier.joblib")),
    )
    args = parser.parse_args()

    # Step 1: embed
    X, meta = _embed(args.input_csv, args.out_dir, args.embed_model)

    # Step 2: train classifier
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
