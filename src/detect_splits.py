"""Detect split messages using classifier confidence drop + concatenation recovery."""

import argparse
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sentence_transformers import SentenceTransformer

from config import load_config


def main() -> None:
    cfg = load_config()
    det_cfg = cfg.get("detect_splits", {})
    clf_cfg = cfg.get("classifier", {})

    parser = argparse.ArgumentParser(description="Detect split messages in a corpus.")
    parser.add_argument(
        "--in", dest="input_csv", type=Path,
        default=Path(det_cfg.get("input", "data/raw/messages-splits.csv")),
    )
    parser.add_argument(
        "--model-path", type=Path,
        default=Path(clf_cfg.get("model_path", "data/models/intent_classifier.joblib")),
    )
    parser.add_argument(
        "--embed-model", type=str,
        default=cfg.get("embed_model", "all-MiniLM-L6-v2"),
    )
    parser.add_argument("--confidence-threshold", type=float, default=None)
    parser.add_argument("--lookahead", type=int, default=None)
    args = parser.parse_args()

    confidence_threshold = (
        args.confidence_threshold
        if args.confidence_threshold is not None
        else det_cfg.get("confidence_threshold", 0.5)
    )
    lookahead = (
        args.lookahead if args.lookahead is not None else det_cfg.get("lookahead", 4)
    )

    clf = joblib.load(args.model_path)
    embedder = SentenceTransformer(args.embed_model)
    df = pd.read_csv(args.input_csv)
    texts = df["text"].astype(str).tolist()

    # Embed all messages and get per-message confidence
    embeddings = embedder.encode(texts, convert_to_numpy=True)
    probas = clf.predict_proba(embeddings)
    max_probs = probas.max(axis=1)

    # Save per-message confidence stats
    predicted_intents = clf.classes_[probas.argmax(axis=1)]
    stats_df = pd.DataFrame({
        "text": texts,
        "is_split": df["is_split"] if "is_split" in df.columns else False,
        "split_group": df["split_group"] if "split_group" in df.columns else -1,
        "intent": df["intent"] if "intent" in df.columns else "",
        "predicted_intent": predicted_intents,
        "prob_min": np.round(probas.min(axis=1), 2),
        "prob_max": np.round(probas.max(axis=1), 2),
        "prob_mean": np.round(probas.mean(axis=1), 2),
        "prob_median": np.round(np.median(probas, axis=1), 2),
        "prob_std": np.round(probas.std(axis=1), 2),
    })
    stats_path = args.input_csv.parent / "confidence_stats.csv"
    stats_path.parent.mkdir(parents=True, exist_ok=True)
    stats_df.to_csv(stats_path, index=False)
    print(f"Saved confidence stats: {stats_path}")

    low_conf = max_probs < confidence_threshold
    print(f"Total messages: {len(texts)}")
    print(f"Low-confidence candidates (< {confidence_threshold}): {low_conf.sum()}")
    print()

    # Detect splits by concatenation — pick best B within lookahead window
    detected: list[dict] = []
    used: set[int] = set()

    for i in range(len(texts)):
        if not low_conf[i] or i in used:
            continue
        best = None
        for j in range(i + 1, min(i + 1 + lookahead, len(texts))):
            if not low_conf[j] or j in used:
                continue
            combined = texts[i] + " " + texts[j]
            emb = embedder.encode([combined], convert_to_numpy=True)
            combo_proba = clf.predict_proba(emb)[0]
            combo_max = float(combo_proba.max())
            if combo_max >= confidence_threshold:
                if best is None or combo_max > best["combined_confidence"]:
                    best = {
                        "idx_a": i,
                        "idx_b": j,
                        "text_a": texts[i],
                        "text_b": texts[j],
                        "combined_intent": clf.classes_[combo_proba.argmax()],
                        "combined_confidence": round(combo_max, 4),
                        "conf_a": round(float(max_probs[i]), 4),
                        "conf_b": round(float(max_probs[j]), 4),
                    }
        if best is not None:
            detected.append(best)
            used.update({best["idx_a"], best["idx_b"]})

    print(f"Detected splits: {len(detected)}")
    print("-" * 80)
    for d in detected:
        print(f"  [{d['idx_a']}] {d['text_a']!r}  (conf {d['conf_a']})")
        print(f"  [{d['idx_b']}] {d['text_b']!r}  (conf {d['conf_b']})")
        print(f"  -> combined intent: {d['combined_intent']}  "
              f"(conf {d['combined_confidence']})")
        print()

    # Evaluate against ground truth if available
    if "is_split" in df.columns and "split_group" in df.columns:
        _evaluate(df, detected)


def _evaluate(df: pd.DataFrame, detected: list[dict]) -> None:
    """Print precision / recall of detected splits vs ground-truth labels."""
    # Ground-truth pairs: consecutive is_split rows sharing a split_group
    gt_groups: dict[int, list[int]] = {}
    for idx, row in df.iterrows():
        if row["is_split"]:
            g = int(row["split_group"])
            gt_groups.setdefault(g, []).append(idx)

    gt_pairs: set[tuple[int, int]] = set()
    for indices in gt_groups.values():
        # The first and last index in each group are the actual A/B fragments
        if len(indices) >= 2:
            gt_pairs.add((indices[0], indices[-1]))

    detected_pairs = {(d["idx_a"], d["idx_b"]) for d in detected}

    tp = len(detected_pairs & gt_pairs)
    fp = len(detected_pairs - gt_pairs)
    fn = len(gt_pairs - detected_pairs)

    precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    f1 = 2 * precision * recall / (precision + recall) if (precision + recall) > 0 else 0.0

    # Fragment-level: was each ground-truth A detected as part of any split?
    gt_a_indices = {indices[0] for indices in gt_groups.values() if len(indices) >= 2}
    detected_a_indices = {d["idx_a"] for d in detected}

    frag_tp = len(detected_a_indices & gt_a_indices)
    frag_fp = len(detected_a_indices - gt_a_indices)
    frag_fn = len(gt_a_indices - detected_a_indices)

    frag_prec = frag_tp / (frag_tp + frag_fp) if (frag_tp + frag_fp) > 0 else 0.0
    frag_rec = frag_tp / (frag_tp + frag_fn) if (frag_tp + frag_fn) > 0 else 0.0
    frag_f1 = (
        2 * frag_prec * frag_rec / (frag_prec + frag_rec)
        if (frag_prec + frag_rec) > 0
        else 0.0
    )

    print("-" * 80)
    print("Fragment-level evaluation (A-detection)")
    print(f"  True A fragments:     {len(gt_a_indices)}")
    print(f"  Detected A fragments: {len(detected_a_indices)}")
    print(f"  True positives:       {frag_tp}")
    print(f"  False positives:      {frag_fp}")
    print(f"  False negatives:      {frag_fn}")
    print(f"  Precision:            {frag_prec:.4f}")
    print(f"  Recall:               {frag_rec:.4f}")
    print(f"  F1:                   {frag_f1:.4f}")

    # Pair-level: of correctly detected A fragments, how many paired with the right B?
    correctly_detected_a = detected_a_indices & gt_a_indices
    detected_pairs_for_true_a = {(a, b) for a, b in detected_pairs if a in correctly_detected_a}
    paired_correctly = len(detected_pairs_for_true_a & gt_pairs)
    paired_incorrectly = len(detected_pairs_for_true_a - gt_pairs)

    pairing_accuracy = (
        paired_correctly / len(correctly_detected_a)
        if correctly_detected_a
        else 0.0
    )

    print()
    print("Pair-level evaluation (conditioned on detected A)")
    print(f"  Correctly detected A: {len(correctly_detected_a)}")
    print(f"  Paired with correct B:{paired_correctly}")
    print(f"  Paired with wrong B:  {paired_incorrectly}")
    print(f"  Pairing accuracy:     {pairing_accuracy:.4f}")


if __name__ == "__main__":
    main()
