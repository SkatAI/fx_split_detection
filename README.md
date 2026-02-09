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

Or run without activating the environment:
```bash
uv run generate-messages --n-per-intent 200 --seed 42 --out data/raw/messages.csv
```

## Notes
- Current scaffold is intentionally lightweight and does not include tests yet.
- Synthetic generator aligns with `docs/message_intent_generator_specs.md`.
