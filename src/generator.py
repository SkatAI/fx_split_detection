"""Synthetic FX trader message generator for demo datasets."""

import argparse
import re
from pathlib import Path
from random import Random

import pandas as pd
from tqdm import tqdm

from config import load_config

INTENTS = ["RFQ", "QUOTE", "TRADE", "AXE", "MARKET_COLOR", "OTHER"]
PAIRS = ["EUR/USD", "USD/JPY", "GBP/USD", "AUD/USD", "USD/CHF"]
TENORS = ["spot", "1w", "1m", "3m", "6m", "1y"]
STRATEGIES = ["ATM", "25d RR", "10d fly", "straddle", "risk reversal"]
SIZES = ["100k", "1m", "5m", "10m", "25m", "50m"]
SIDES = ["bid", "ask", "buyer", "seller"]
ACTIONS = ["show", "quote", "price", "run"]
EVENTS = ["after data", "into fix", "post CPI", "ahead NFP", "after NY cut"]
VENUES = ["EBS", "Reuters", "primary", "interbank"]
OPS_TOPICS = ["cutoff time", "ticket details", "settlement", "value date", "allocation"]
ABBREVIATIONS = [
    ("please", "pls"),
    ("your", "ur"),
    ("you", "u"),
    ("with", "w/"),
    ("market", "mkt"),
    ("liquidity", "liq"),
    ("confirm", "cnf"),
    ("indications", "inds"),
    ("value date", "vd"),
    ("cutoff time", "cutoff"),
    ("because", "bc"),
    ("thanks", "thx"),
    ("let me know", "lmk"),
    ("what do you think", "wdyt"),
    ("price", "px"),
    ("level", "lvl"),
    ("spread", "sprd"),
    ("ticket", "tk"),
    ("amount", "amt"),
    ("as soon as possible", "asap"),
    ("for your information", "fyi"),
]

def _price(rng: Random) -> str:
    """Return a random FX-like numeric value as a string."""

    return f"{rng.uniform(0.50, 2.00):.4f}"


def _template(intent: str, rng: Random, *, prob_lingo: float = 0.35) -> str:
    """Render one message template for the given intent."""

    pair = rng.choice(PAIRS)
    tenor = rng.choice(TENORS)
    strat = rng.choice(STRATEGIES)
    size = rng.choice(SIZES)
    side = rng.choice(SIDES)
    action = rng.choice(ACTIONS)
    event = rng.choice(EVENTS)
    venue = rng.choice(VENUES)
    ops = rng.choice(OPS_TOPICS)
    p1, p2 = sorted([_price(rng), _price(rng)])
    p3 = _price(rng)

    templates = {
        "RFQ": [
            f"{pair} {tenor} {strat} pls show {size}",
            f"can you show {size} {pair} {tenor}?",
            f"RFQ {pair} {tenor} {size}",
            f"{pair} {tenor} {size} {action} pls",
            f"need {side} in {pair} {tenor} for {size}",
            f"show me {pair} {tenor} {strat} {size} tgt",
            f"{pair} {tenor} straddle {size} indications?",
            f"any price {pair} {tenor} now for {size}",
            f"where {pair} {tenor} for {size}?",
            f"rfq {pair} {tenor} {strat} {size} quick",
            f"where u mkt {pair} {tenor} {size}",
            f"show ur best {pair} {tenor} {size}",
        ],
        "QUOTE": [
            f"{pair} {tenor} {strat} {p1}/{p2}",
            f"quote {pair} {tenor} {p1} bid {p2} ask",
            f"{pair} {tenor} firm {p1} for {size}",
            f"{pair} {tenor} {p1} {side} for {size}",
            f"{pair} {tenor} {strat} {p1} bid {p2} ask {size}",
            f"{pair} {tenor} showing {p1}/{p2} on {venue}",
            f"{pair} {tenor} my market {p1}/{p2}",
            f"{pair} {tenor} firm {p1}/{p2} {size}",
            f"{pair} {tenor} working {p1} bid",
            f"{pair} {tenor} {p1}/{p2} good for {size}",
            f"{pair} {tenor} px {p1}/{p2} gfy {size}",
        ],
        "TRADE": [
            f"done {size} {pair} {tenor} @ {p1}",
            f"{pair} {tenor} trade {size} @ {p1}",
            f"filled {size} {pair} {tenor} {p1}",
            f"done and paid {size} {pair} {tenor} {p1}",
            f"hit {p1} {pair} {tenor} {size}",
            f"lifted {p1} {pair} {tenor} {size}",
            f"you are done {size} {pair} {tenor} at {p1}",
            f"confirmed {pair} {tenor} {size} @ {p1}",
            f"printed {size} {pair} {tenor} {p1}",
            f"booked {pair} {tenor} {size} at {p1}",
            f"can hit now {pair} {tenor} {size} @ {p1}",
            f"can lift now {pair} {tenor} {size} @ {p1}",
        ],
        "AXE": [
            f"axe {pair} {tenor} seller {size}",
            f"better buyer in {pair} {tenor} {size}",
            f"axe on {pair} {strat}",
            f"we are {side} {pair} {tenor} up to {size}",
            f"interest to sell {pair} {tenor} {size}",
            f"have buyer axe {pair} {tenor} {size}",
            f"real money {side} in {pair} {tenor}",
            f"axis {pair} {tenor} {side} {size}",
            f"looking to buy {pair} {tenor} {size}",
            f"keep me posted if {pair} {tenor} offers show",
            f"rm better buyer {pair} {tenor} {size}",
            f"fm offers in {pair} {tenor}",
        ],
        "MARKET_COLOR": [
            f"flow better seller in {pair} after data",
            f"liquidity thin in {pair} {tenor}",
            f"market color: offers heavy in {pair}",
            f"street short gamma in {pair} {tenor}",
            f"real money bids in {pair} {tenor} {event}",
            f"fast money selling {pair} on rally",
            f"{pair} vols better bid across the curve",
            f"liquidity improving in {pair} on {venue}",
            f"{pair} {tenor} two way but topside capped",
            f"dealers report mixed flow in {pair} {event}",
            f"into ldn fix flow better seller {pair}",
            f"ny cut vols better bid {pair}",
        ],
        "OTHER": [
            "check cutoff time please",
            "any update on the fix?",
            "confirm ticket details",
            f"pls confirm {ops}",
            "resend trade recap pls",
            "can you share order id",
            "what is min clip for this pair",
            "need your NY desk contact",
            "running late, back in 5",
            f"can we roll this to next value date?",
            f"booking on our side at {p3}, confirm",
            "lmk when tk is booked",
            "fyi delay on settlement, cnf asap",
        ],
    }
    return _apply_desk_lingo(rng.choice(templates[intent]), rng, prob_lingo=prob_lingo)


def _apply_desk_lingo(text: str, rng: Random, *, prob_lingo: float = 0.35) -> str:
    """Randomly apply chat abbreviations to make language more desk-like."""

    updated = text
    for full, short in ABBREVIATIONS:
        if rng.random() < prob_lingo:
            updated = re.sub(rf"\b{re.escape(full)}\b", short, updated, flags=re.IGNORECASE)
    return updated


def _split_message(text: str, rng: Random, *, split_boundary: float = 0.4) -> tuple[str, str]:
    """Split a message at *split_boundary* fraction through (by word count).

    split_boundary=0.1 → ~10% of words in part A, ~90% in part B.
    split_boundary=0.4 → ~40% in A, ~60% in B.
    """
    words = text.split()
    if len(words) < 2:
        return words[0], words[0]
    cut = max(1, min(len(words) - 1, round(len(words) * split_boundary)))
    return " ".join(words[:cut]), " ".join(words[cut:])


def generate_samples(
    n_per_intent: int = 100,
    seed: int = 7,
    split_ratio: float = 0.0,
    prob_lingo: float = 0.35,
    split_boundary: float = 0.4,
) -> list[dict]:
    """Generate balanced synthetic messages across all intents.

    When *split_ratio* > 0, that fraction of messages is split into two
    consecutive fragments (A immediately followed by B) tagged with
    ``is_split``, ``split_group``, and ``original_intent``.
    """

    rng = Random(seed)
    records: list[dict] = []

    total = len(INTENTS) * n_per_intent
    with tqdm(total=total, desc="Generating messages", unit="msg") as pbar:
        for intent in INTENTS:
            for _ in range(n_per_intent):
                text = _template(intent, rng, prob_lingo=prob_lingo)
                records.append({"text": text, "intent": intent})
                pbar.update(1)

    rng.shuffle(records)

    if split_ratio <= 0.0:
        for rec in records:
            rec.update({"is_split": False, "split_group": -1, "original_intent": ""})
        return records

    n_to_split = max(1, int(len(records) * split_ratio))
    split_indices = set(rng.sample(range(len(records)), n_to_split))

    # Build a pool of non-split records for interleaving
    non_split = [r for i, r in enumerate(records) if i not in split_indices]
    to_split = [r for i, r in enumerate(records) if i in split_indices]

    for rec in non_split:
        rec.update({"is_split": False, "split_group": -1, "original_intent": ""})

    split_groups: list[list[dict]] = []
    for group_id, rec in enumerate(to_split):
        part_a, part_b = _split_message(rec["text"], rng, split_boundary=split_boundary)
        base = {
            "is_split": True,
            "split_group": group_id,
            "original_intent": rec["intent"],
        }
        frag_a = {"text": part_a, "intent": rec["intent"], **base}
        frag_b = {"text": part_b, "intent": rec["intent"], **base}

        # Insert 1-2 non-split filler messages between A and B
        n_filler = rng.randint(1, min(2, len(non_split)))
        fillers = [non_split[rng.randrange(len(non_split))] for _ in range(n_filler)]
        split_groups.append([frag_a, *fillers, frag_b])

    # Reassemble: non-split first, then splice in split groups at random positions
    result = list(non_split)
    for group in split_groups:
        pos = rng.randint(0, len(result))
        result[pos:pos] = group

    return result


def save_csv(samples: list[dict], output_path: Path) -> None:
    """Write generated samples to CSV."""

    output_path.parent.mkdir(parents=True, exist_ok=True)
    rows = []
    for i, sample in enumerate(samples, start=1):
        rows.append({
            "id": i,
            "text": sample["text"],
            "intent": sample["intent"],
            "is_split": sample.get("is_split", False),
            "split_group": sample.get("split_group", -1),
            "original_intent": sample.get("original_intent", ""),
        })
    cols = ["id", "text", "intent", "is_split", "split_group", "original_intent"]
    pd.DataFrame(rows, columns=cols).to_csv(output_path, index=False)


def main() -> None:
    """CLI entrypoint for generating and exporting synthetic messages."""

    cfg = load_config()
    gen_cfg = cfg.get("generator", {})
    splits_cfg = cfg.get("splits", {})

    parser = argparse.ArgumentParser(description="Generate synthetic FX trader messages.")
    parser.add_argument("--n-per-intent", type=int, default=None)
    parser.add_argument("--seed", type=int, default=None)
    parser.add_argument("--out", type=Path, default=None)
    parser.add_argument("--split-ratio", type=float, default=None)
    parser.add_argument("--prob-lingo", type=float, default=None)
    parser.add_argument("--split-boundary", type=float, default=None)
    parser.add_argument(
        "--split",
        action="store_true",
        help="Generate split corpus using values from config splits section.",
    )
    args = parser.parse_args()

    n_per_intent = args.n_per_intent if args.n_per_intent is not None else gen_cfg.get("n_per_intent", 1000)
    seed = args.seed if args.seed is not None else gen_cfg.get("seed", 42)
    prob_lingo = args.prob_lingo if args.prob_lingo is not None else gen_cfg.get("prob_lingo", 0.35)
    split_boundary = args.split_boundary if args.split_boundary is not None else splits_cfg.get("split_boundary", 0.4)

    if args.split:
        split_ratio = args.split_ratio if args.split_ratio is not None else splits_cfg.get("split_ratio", 0.2)
        out = args.out or Path(splits_cfg.get("out", "data/raw/messages-splits.csv"))
    else:
        split_ratio = args.split_ratio if args.split_ratio is not None else 0.0
        out = args.out or Path(gen_cfg.get("out", "data/raw/messages.csv"))

    samples = generate_samples(
        n_per_intent=n_per_intent,
        seed=seed,
        split_ratio=split_ratio,
        prob_lingo=prob_lingo,
        split_boundary=split_boundary,
    )
    save_csv(samples, out)
    n_splits = sum(1 for s in samples if s.get("is_split"))
    print(f"Wrote {len(samples)} rows to {out} ({n_splits} split fragments)")


if __name__ == "__main__":
    main()
