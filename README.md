# FX Trader Messages Demo

Python demo repository for synthetic FX trader message generation.

## Stack
- Python 3.10+

## Project Layout
```text
.
├── AGENTS.md
├── README.md
├── Makefile
├── data/
│   └── raw/
├── docs/
│   └── message_intent_generator_specs.md
├── pyproject.toml
└── src/
    ├── classify.py
    ├── embed.py
    └── generator.py
```

## Quick Start
```bash
uv venv
source .venv/bin/activate
uv pip install -e .
```

Generate messages:
```bash
generate-messages
```

Run embedding demo:
```bash
embed-demo
```

Run intent classifier:
```bash
classify-intents
```

Embedding outputs are saved to:
- `data/embeddings/message_embeddings.npy`
- `data/embeddings/message_embeddings_meta.csv`

Or run without activating the environment:
```bash
uv run generate-messages --n-per-intent 200 --seed 42 --out data/raw/messages.csv
```

## Docker

The Docker image uses PyTorch CPU-only to keep the image small (~1.9GB vs ~8GB with CUDA). The `all-MiniLM-L6-v2` model is baked into the image so it doesn't re-download on every run.

```bash
make docker-build
make docker-generate
make docker-embed
make docker-classify
```

## Notes
- Current scaffold is intentionally lightweight and does not include tests yet.
- Synthetic generator aligns with `docs/message_intent_generator_specs.md`.
