# Split FX Message Detection

Detect and reconcile split FX trader messages using classifier confidence.

In real-time chat, traders often split a single intent across multiple messages — for example, `"done 5m EUR/USD"` followed a few messages later by `"1m @ 1.0842"`. Each fragment alone is ambiguous, but together they form a complete trade execution.

**Method.** An intent classifier (logistic regression over sentence embeddings) is trained on clean, complete messages across 6 intent classes: `RFQ`, `QUOTE`, `TRADE`, `AXE`, `MARKET_COLOR`, `OTHER`. Split fragments are detected by their low classifier confidence — the model can't assign a clear intent to an incomplete message. The detector then scans a lookahead window for another low-confidence fragment and tests whether concatenating the two restores high confidence. Among all candidates in the window, it picks the pair with the highest combined confidence.

**Evaluation.** A synthetic corpus with ground-truth splits (1-2 filler messages interleaved between A and B) is generated separately from the training data. Performance is measured at two levels:
- **Fragment-level** — can the detector identify that A is incomplete? (precision / recall / F1)
- **Pair-level** — given a correctly detected A, does it match with the right B? (pairing accuracy)

## Stack
- Python 3.10+

## Project Layout
```text
.
├── AGENTS.md
├── README.md
├── Makefile
├── config.yaml
├── data/
│   └── raw/
├── docs/
│   └── message_intent_generator_specs.md
├── pyproject.toml
└── src/
    ├── classify.py
    ├── config.py
    ├── detect_splits.py
    └── generator.py
```

## Configuration

All parameters live in `config.yaml` at the project root. Scripts read defaults from it; CLI flags override any value.

```yaml
embed_model: all-MiniLM-L6-v2        # shared by embed and detect-splits

generator:
  n_per_intent: 1000
  seed: 42
  out: data/raw/messages.csv
  prob_lingo: 0.35                    # probability of applying chat abbreviations

splits:
  split_ratio: 0.2
  split_boundary: 0.4                 # cut at this fraction (0.1 = short A, long B)
  out: data/raw/messages-splits.csv

embeddings:
  out_dir: data/embeddings

classifier:
  embeddings: data/embeddings/message_embeddings.npy
  meta: data/embeddings/message_embeddings_meta.csv
  model_path: data/models/intent_classifier.joblib

detect_splits:
  input: data/raw/messages-splits.csv
  confidence_threshold: 0.5
  lookahead: 4                        # how far ahead to search for matching B
```

Every CLI flag maps to a config key. For example `generate-messages --n-per-intent 500` overrides `generator.n_per_intent`. The `--split` flag on `generate-messages` switches to the `splits` section for `split_ratio` and `out`.

## Quick Start

```bash
make docker-pull              # pull from Docker Hub (or: make docker-build)
make docker-generate          # clean corpus -> messages.csv
make docker-classify          # embed + train classifier
```

The image is published on Docker Hub as [`dataskat/twoway:latest`](https://hub.docker.com/r/dataskat/twoway). It uses PyTorch CPU-only to keep the image small (~1.9GB vs ~8GB with CUDA). The `all-MiniLM-L6-v2` model is baked in so it doesn't re-download on every run.

For local development without Docker:

```bash
uv venv && source .venv/bin/activate && uv pip install -e .
make generate
make classify
```

## Split Detection

In real chat, traders often split a single intent across multiple messages (e.g. "done 5m EUR/USD" followed by "1m @ 1.0842"). The split detector finds these by looking for messages where the classifier has low confidence, then checking whether concatenating nearby low-confidence messages restores high confidence.

The classifier is trained on **clean** data (no splits), then evaluated against a **separate** corpus that contains splits. This keeps training and evaluation independent.

### 1. Generate clean data and train the classifier

```bash
make docker-pull
make docker-generate
make docker-classify
```

This embeds the clean messages and trains the classifier, saving it to the path in `classifier.model_path`.

### 2. Generate split corpus

```bash
make docker-generate-splits
```

This uses the `splits` section of `config.yaml` (`split_ratio`, `split_boundary`, and `out`). Each split inserts 1-2 non-split filler messages between parts A and B to simulate realistic chat interleaving. The output CSV includes ground-truth columns (`is_split`, `split_group`, `original_intent`) for evaluation.

### 3. Run split detection

```bash
make docker-detect-splits
```

This will:
- Embed each message and get classifier confidence scores
- Flag messages with max probability < `confidence_threshold` as split candidates
- For each candidate A, scan up to `lookahead` positions ahead for a matching B (picks the B with highest combined confidence)
- Save per-message confidence stats to `data/raw/confidence_stats.csv`
- Report detected splits with indices, texts, combined intent, and confidence
- Print evaluation against ground-truth labels:
  - **Fragment-level** — can we detect that A is incomplete? (precision/recall/F1)
  - **Pair-level** — of correctly detected A fragments, did we pair with the right B? (pairing accuracy)

### Local (without Docker)

```bash
make generate
make classify
make generate-splits
make detect-splits
```

## Notes
- Current scaffold is intentionally lightweight and does not include tests yet.
- Synthetic generator aligns with `docs/message_intent_generator_specs.md`.
