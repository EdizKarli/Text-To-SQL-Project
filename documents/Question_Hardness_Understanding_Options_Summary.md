# Options for Understanding Question Hardness

Our goal is to spot how hard an employee's question is **before** our 1.5B SQL model runs. This borrows **EllieSQL’s routing idea** (and optionally its tiny `0.5B` model in Options 2–3).

---

## Three Options (Rules vs. AI)

### Option 1: Rule-Based Only *(No AI Classifier — EllieSQL Idea Only)*
* **How it classifies (Rules only):** Uses Pass 1 table count (`1` table = Easy, `2–3` = Moderate, `4+` = Hard), simple cue words (`"every"`, `"running total"`, `"consecutive"`, `"what if"`), and short/low-match checks for vague wording. Uses **zero EllieSQL code or models**.
* **Pros:** Fastest (<15 ms), needs no extra RAM or training, easy to debug, fits ENS 491 right away.
* **Cons:** Can mislabel unusually phrased questions that lack obvious keywords.

### Option 2: Trained AI Classifier Only *(Tiny AI Model)*
* **How it classifies (AI only):** A tiny trained model (`RoBERTa-base` or **EllieSQL’s downloadable `Qwen2.5-0.5B` router**) reads the English question + Pass 1 tables and predicts `Easy`, `Moderate/Hard`, `Vague`, or `What-If` (~30–100 ms on CPU).
* **Pros:** Understands natural wording and vague phrasing without hand-written keyword rules.
* **Cons:** Requires extra RAM/disk for a second model; EllieSQL's checkpoint was trained on BIRD and needs light fine-tuning on Air Cargo questions for best accuracy.

### Option 3: Hybrid — Both Rules + Tiny AI *(Recommended)*
* **How it classifies (Rules + AI):** **Rules** catch obvious cases instantly (`"what if"`, clear 1-table lookups, explicit hard words); the **tiny trained AI** handles tricky or strangely worded questions that rules are unsure about. *(Start with Option 1 in ENS 491, add the tiny AI step in ENS 492.)*
* **Pros:** Combines rule speed/safety with AI language understanding; low schedule risk since Option 1 works standalone first.
* **Cons:** Slightly more code and still loads a tiny second model once Phase 2 is added.

---

## When, What, and How It Works in Our System

* **When:**
  * **Online (Employee query):** Runs right after a cache miss and **before** the 1.5B model writes SQL.
  * **Offline (Team prep):** `sqlglot` *(pure rules, no AI)* checks our training/test SQL ahead of time to count joins, sub-queries, `WITH` blocks, and window functions.
* **What it tells our single 1.5B model to do:**
  * **`Easy`** → Fast 1-line SQL prompt (Condition A, ~1–2s).
  * **`Moderate / Hard`** → Step-by-step `#trace` + SQL prompt (Condition B) + join hints + error retry.
  * **`Vague`** → Ask the employee 1 short clarifying question instead of guessing.
  * **`What-If`** → Send to the What-If sandbox (ENS 492) instead of running normal SQL.
