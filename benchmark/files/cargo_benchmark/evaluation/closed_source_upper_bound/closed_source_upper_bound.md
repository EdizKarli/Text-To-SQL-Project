# Closed-Source Upper Bound: Gemini 4 Neon-High vs. Trained 1.5B

## Setup
To find the accuracy ceiling on our Air Cargo benchmark, we tested a strong closed-source frontier model (**Gemini 4 Neon, High thinking**) on the exact same **192 unseen test questions per schema** (**576 total**: `normal`, `mixed`, `cryptic`) used for our `Qwen2.5-Coder-1.5B` fine-tuning runs.

* **Prompt context:** Full 20-table compact schema + plain-English data dictionary (`descriptions.json`) — the exact same schema info our fine-tuned 1.5B models receive. No `answer_spec`, no BM25 pruning, no hints, and no retries.
* **No leakage between styles:** Using `evaluation/closed_source_upper_bound/chat_batches.py`, each schema was split into **8 fresh, isolated chats** (24 questions of one style per chat, run from `vague` first to `schema_aware` last) with no shared chat memory.

---

## 1. Overall Results (192 Test Questions per Schema)

| Model / Setup (all + Data Dictionary) | Normal EX% | Mixed EX% | Cryptic EX% | 3-Schema Avg EX% | Avg Valid SQL (VER%) |
|---|---:|---:|---:|---:|---:|
| Base 1.5B (no training, 1-pass) | 23.4 | 22.4 | 12.0 | 19.3 | 65.1 |
| 1.5B Plan 3 (trained Hint + SQL) | 37.5 | 32.8 | 30.7 | 33.7 | 81.4 |
| 1.5B Plan 2 (trained Linker + SQL) | 39.6 | 32.8 | 35.4 | 35.9 | 92.5 |
| 1.5B Model A (trained 1-pass SQL) | 39.6 | 34.9 | 34.9 | 36.5 | 83.3 |
| **1.5B Plan 1 (BM25 + trained SQL)** | **41.1** | **35.9** | **38.0** | **38.3** | 83.7 |
| **Gemini 4 Neon-High (Upper Bound)** | **63.5** | **64.6** | **62.0** | **63.4** | **100.0** |

---

## 2. Where the Gap Is (3-Schema Average EX%)

| Model / Setup | Easy | Moderate | Hard | Casual | Schema-Aware | Business | Vague |
|---|---:|---:|---:|---:|---:|---:|---:|
| Base 1.5B (no training) | 46.3 | 11.5 | 0.0 | 24.3 | 37.5 | 13.2 | 2.1 |
| 1.5B Model A (1-pass) | 66.1 | 39.6 | 3.6 | 43.1 | 54.8 | 30.6 | **17.4** |
| 1.5B Plan 1 (BM25 + SQL) | 68.2 | 46.4 | 0.5 | 46.5 | 56.2 | 36.1 | 14.6 |
| **Gemini 4 Neon-High** | **80.2** | **65.6** | **44.3** | **68.1** | **97.2** | **70.8** | **17.4** |

*Neon-High hit **100.0% EX** on `normal` `schema_aware` (48/48), **100.0% EX** on `mixed` `schema_aware` (48/48), and **91.7%** on `cryptic` `schema_aware` (44/48) — including **100%** of Hard `schema_aware` questions on both `normal` and `mixed` (**95.8%** avg across all 3 schemas).*

---

## Key Findings

* **Our benchmark and data dictionary are solid.** Neon-High produced **100.0% valid SQL** across all 576 queries (zero crashes) and solved **100% of `normal` and `mixed` `schema_aware` questions**, proving the Gold queries are fair and solvable. With the dictionary, schema naming no longer hurts performance (`63.5%` normal vs. `64.6%` mixed vs. `62.0%` cryptic).
* **The real zero-shot upper bound is ~63.4% overall (78.7% without `vague`), not 90%+.** Even a frontier model drops from `100%` on Easy `casual` / `schema_aware` / `business` down to **`16.7–18.8%`** on `vague`. On `cryptic`, **57 of 73 misses (78%)** were column-count mismatches (returning extra helpful columns when the question did not specify which columns to output).
* **Our trained 1.5B already reaches ~60% of the frontier score — and ties it on `vague`.** Plan 1 (`38.3%` avg) achieves roughly 60% of Neon-High's `63.4%` overall EX while running locally at 1.5B parameters. On `vague`, trained `1.5B Model A` (`17.4%`) **ties** Neon-High (`17.4%`) because fine-tuning taught it our benchmark's expected output columns.
* **Hard SQL is the clearest remaining gap.** On Easy (`68.2%` vs. `80.2%`) and Moderate (`46.4%` vs. `65.6%`), our small model is reasonably close. On **Hard** (`0.5–3.6%` vs. Neon-High's `44.3%` overall and `95.8%` `schema_aware`), 1.5B hits a wall.
* **Clear next steps:** Focus future improvements on **Hard SQL** (try `3B`/`7B` models and add more diverse Hard training examples) and handle **`vague` queries** by asking one short clarifying question instead of guessing columns.
