import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

from config import load_config


def main() -> None:
    cfg = load_config()
    gen_cfg = cfg.get("generator", {})
    emb_cfg = cfg.get("embeddings", {})

    parser = argparse.ArgumentParser(description="Create embeddings from generated messages.")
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
    args = parser.parse_args()

    df = pd.read_csv(args.input_csv)
    if "text" not in df.columns:
        raise ValueError("Input CSV must contain a 'text' column.")
    texts = df["text"].astype(str).tolist()
    if not texts:
        raise ValueError("Input CSV has no rows to embed.")

    model = SentenceTransformer(args.embed_model)
    embeddings = model.encode(texts, convert_to_numpy=True)
    similarity = cosine_similarity(embeddings[: min(5, len(embeddings))])

    args.out_dir.mkdir(parents=True, exist_ok=True)
    np.save(args.out_dir / "message_embeddings.npy", embeddings)
    metadata_cols = [col for col in ["id", "intent", "text"] if col in df.columns]
    df[metadata_cols].to_csv(args.out_dir / "message_embeddings_meta.csv", index=False)

    print("Embeddings shape:", embeddings.shape)
    print("First vector (first 8 dims):", np.round(embeddings[0][:8], 4))
    print("Sample cosine similarity matrix:")
    print(np.round(similarity, 4))
    print(f"Saved: {args.out_dir / 'message_embeddings.npy'}")
    print(f"Saved: {args.out_dir / 'message_embeddings_meta.csv'}")


if __name__ == "__main__":
    main()
