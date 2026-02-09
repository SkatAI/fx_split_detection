# Synthetic Trading Message Generator – Demo Specs

### 1) Context

The generator must simulate short broker–trader style messages similar to those seen on execution chat systems.
Each generated line is a **complete standalone message** paired with a **single intent label**.
No split messages and no multilingual content.

Target volume: **1,000–10,000 messages**, balanced across intents.

---

### 2) Supported Intents

Generate messages equally across these classes:

1. RFQ – request for quote
2. QUOTE – price shown by dealer
3. TRADE – confirmation of execution
4. AXE – indication of interest
5. MARKET_COLOR – informational comment
6. OTHER – generic operational chat

---

### 3) Core Data Slots

Use fixed value pools to compose messages.

**Currency pairs**
EUR/USD, USD/JPY, GBP/USD, AUD/USD, USD/CHF

**Tenors**
spot, 1w, 1m, 3m, 6m, 1y

**Strategies**
ATM, 25d RR, 10d fly, straddle, risk reversal

**Sizes**
100k, 1m, 5m, 10m, 25m, 50m

**Prices/levels**
numeric values in realistic FX ranges (e.g., 0.50–2.00 or vol 4–15)

**Side words**
bid, ask, buyer, seller, lift, hit, done

---

### 4) Template Examples per Intent

**RFQ**

* “{PAIR} {TENOR} {STRATEGY} pls show {SIZE}”
* “can you show {SIZE} {PAIR} {TENOR}?”
* “RFQ {PAIR} {TENOR} {SIZE}”

**QUOTE**

* “{PAIR} {TENOR} {STRATEGY} {P1}/{P2}”
* “quote {PAIR} {TENOR} {P1} bid {P2} ask”
* “{PAIR} {TENOR} firm {P1} for {SIZE}”

**TRADE**

* “done {SIZE} {PAIR} {TENOR} @ {P1}”
* “{PAIR} {TENOR} trade {SIZE} @ {P1}”
* “filled {SIZE} {PAIR} {TENOR} {P1}”

**AXE**

* “axe {PAIR} {TENOR} seller {SIZE}”
* “better buyer in {PAIR} {TENOR} {SIZE}”
* “axe on {PAIR} {STRATEGY}”

**MARKET_COLOR**

* “flow better seller in {PAIR} after data”
* “liquidity thin in {PAIR} {TENOR}”
* “market color: offers heavy in {PAIR}”

**OTHER**

* “check cutoff time please”
* “any update on the fix?”
* “confirm ticket details”

---

### 5) Generation Rules

* Select intent with **uniform probability**
* Randomly choose a template from that intent
* Fill slots with random values from pools
* Ensure numeric coherence (P1 < P2 for quotes)
* Avoid duplicate lines

---

### 6) Output Format

Single CSV file:

```
id, text, intent
```

Example:

```
1,"EUR/USD 1m ATM pls show 10m",RFQ
2,"USD/JPY 3m 0.62/0.68",QUOTE
3,"done 25m GBP/USD 1m @ 1.2410",TRADE
```

---

### 7) Quality Goals

* Balanced intent distribution
* Short realistic messages (5–20 tokens)
* Deterministic generation given seed
* No multilingual or split lines


