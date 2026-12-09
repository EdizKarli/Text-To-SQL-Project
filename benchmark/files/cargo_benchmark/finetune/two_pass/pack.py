#!/usr/bin/env python3
"""Build the plan 1 and plan 2 training data and pack what the cluster needs into one small archive:
finetune/two_pass/two_pass_bundle.tar.gz

    python finetune/two_pass/pack.py               # from the cargo_benchmark folder

It holds only what is new for two-pass training: finetune/two_pass/ (code, job files, built data),
finetune/train_lora.py (which now also accepts P1/P2 data) and evaluation/two_pass.py (pass-2 prompts in a fixed
column order, so test prompts match the training data). Everything else (databases, questions, evaluation
scripts, the Python environment and the model) is already on the cluster from the first fine-tuning run.
On the cluster:  tar xzf ~/two_pass_bundle.tar.gz -C ~/text2sql      (adds and updates files in cargo_benchmark/)
"""
import io
import os
import subprocess
import sys
import tarfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(HERE, "two_pass_bundle.tar.gz")
TEXT_EXT = (".py", ".sh", ".sbatch", ".md", ".txt", ".json", ".jsonl")   # get Linux line endings (sbatch needs them)


def add(tar, path):
    arc = os.path.join("cargo_benchmark", os.path.relpath(path, ROOT)).replace(os.sep, "/")
    if not path.endswith(TEXT_EXT):
        tar.add(path, arcname=arc)
        return
    data = open(path, "rb").read().replace(b"\r\n", b"\n")
    info = tar.gettarinfo(path, arcname=arc)
    info.size = len(data)
    tar.addfile(info, io.BytesIO(data))


def main():
    for plan in ("plan1", "plan2"):
        subprocess.run([sys.executable, os.path.join(HERE, plan, "build_data.py")], check=True)
    files = [os.path.join(ROOT, "finetune", "train_lora.py"), os.path.join(ROOT, "evaluation", "two_pass.py")]
    for d, dirs, names in os.walk(HERE):
        dirs[:] = sorted(x for x in dirs if x != "__pycache__")
        files += [os.path.join(d, n) for n in sorted(names) if not n.endswith((".tar.gz", ".pyc"))]
    with tarfile.open(OUT, "w:gz") as tar:
        for p in files:
            add(tar, p)
    print(f"{len(files)} files -> {os.path.relpath(OUT, ROOT)} ({os.path.getsize(OUT) / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
