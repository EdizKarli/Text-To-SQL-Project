"""The app's logic in plain Python (no Django), so it can be tested on its own (tests/test_frontend_engine.py).

It reuses the team's code instead of copying it, so an answer in the app is what a benchmark run would give:
  evaluation/run_ollama.py       one-pass prompt (build_prompt), SQL extraction, Ollama call
  evaluation/two_pass.py         BM25 linker, retry helpers
  evaluation/evaluate.py         result comparison (same_relaxed), the same as the EX score
  finetune/two_pass/common.py    plan 1 prompts (the prompts the plan 1 SQL writer was trained on)
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FRONTEND = os.path.dirname(HERE)
ROOT = os.path.dirname(FRONTEND)                      # benchmark/files/cargo_benchmark

for _path in (os.path.join(ROOT, "finetune", "two_pass"), os.path.join(ROOT, "evaluation")):
    if _path not in sys.path:
        sys.path.insert(0, _path)
