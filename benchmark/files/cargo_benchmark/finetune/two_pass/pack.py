#!/usr/bin/env python3
"""Build the two-pass training data (plans 1 to 4) and pack what the cluster needs into one small archive:
finetune/two_pass/two_pass_bundle.tar.gz

    python finetune/two_pass/pack.py               # from the cargo_benchmark folder: all plans
    python finetune/two_pass/pack.py plan3         # only plan 3's data (plans 1 and 2 are already on the cluster)

It holds only what is new for two-pass training: finetune/two_pass/ (code, job files, built data),
finetune/train_lora.py (which now also accepts P1/P2 data), evaluation/two_pass.py and run_ollama.py (prompts and
retries), and finetune/predict_hf.py with its job file (the one-pass base test of the 7B model). Everything else (databases, questions, evaluation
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


PLANS = ("plan1", "plan2", "plan3", "plan4")


def main():
    plans = [p for p in sys.argv[1:] if p in PLANS] or list(PLANS)
    for plan in plans:
        subprocess.run([sys.executable, os.path.join(HERE, plan, "build_data.py")], check=True)
    files = [os.path.join(ROOT, "finetune", "train_lora.py"), os.path.join(ROOT, "evaluation", "two_pass.py"),
             os.path.join(ROOT, "evaluation", "run_ollama.py"), os.path.join(ROOT, "finetune", "predict_hf.py"),
             os.path.join(ROOT, "finetune", "slurm", "predict.sbatch")]                # one-pass base test (7B)
    for d, dirs, names in os.walk(HERE):
        dirs[:] = sorted(x for x in dirs if x != "__pycache__")
        if os.path.basename(d) == "data":
            dirs[:] = [x for x in dirs if x in plans]          # only the data of the plans asked for
        files += [os.path.join(d, n) for n in sorted(names) if not n.endswith((".tar.gz", ".pyc"))]
    with tarfile.open(OUT, "w:gz") as tar:
        for p in files:
            add(tar, p)
    print(f"{len(files)} files -> {os.path.relpath(OUT, ROOT)} ({os.path.getsize(OUT) / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
