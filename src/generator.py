from __future__ import annotations
"""Synthetic FX trader message generator for demo datasets."""

import argparse
import re
from dataclasses import dataclass
from pathlib import Path
from random import Random
import pandas as pd
from tqdm import tqdm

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


@dataclass
class Sample:
    """Single generated message with its intent label."""

    text: str
    intent: str


def _price(rng: Random) -> str:
    """Return a random FX-like numeric value as a string."""

    return f"{rng.uniform(0.50, 2.00):.4f}"


def _template(intent: str, rng: Random) -> str:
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
    return _apply_desk_lingo(rng.choice(templates[intent]), rng)


def _apply_desk_lingo(text: str, rng: Random, prob: float = 0.35) -> str:
    """Randomly apply chat abbreviations to make language more desk-like."""

    updated = text
    for full, short in ABBREVIATIONS:
        if rng.random() < prob:
            updated = re.sub(rf"\b{re.escape(full)}\b", short, updated, flags=re.IGNORECASE)
    return updated


def generate_samples(n_per_intent: int = 100, seed: int = 7) -> list[Sample]:
    """Generate balanced synthetic messages across all intents.

    Duplicates are allowed to keep generation fast for large sample sizes.
    """

    rng = Random(seed)
    records: list[Sample] = []

    total = len(INTENTS) * n_per_intent
    with tqdm(total=total, desc="Generating messages", unit="msg") as pbar:
        for intent in INTENTS:
            for _ in range(n_per_intent):
                text = _template(intent, rng)
                records.append(Sample(text=text, intent=intent))
                pbar.update(1)

    rng.shuffle(records)
    return records


def save_csv(samples: list[Sample], output_path: Path) -> None:
    """Write generated samples to CSV with columns: id, text, intent."""

    output_path.parent.mkdir(parents=True, exist_ok=True)
    rows = [
        {"id": i, "text": sample.text, "intent": sample.intent}
        for i, sample in enumerate(samples, start=1)
    ]
    pd.DataFrame(rows, columns=["id", "text", "intent"]).to_csv(output_path, index=False)


def main() -> None:
    """CLI entrypoint for generating and exporting synthetic messages."""

    parser = argparse.ArgumentParser(description="Generate synthetic FX trader messages.")
    parser.add_argument("--n-per-intent", type=int, default=1000)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--out", type=Path, default=Path("data/raw/messages.csv"))
    args = parser.parse_args()

    samples = generate_samples(n_per_intent=args.n_per_intent, seed=args.seed)
    save_csv(samples, args.out)
    print(f"Wrote {len(samples)} rows to {args.out}")


if __name__ == "__main__":
    main()
