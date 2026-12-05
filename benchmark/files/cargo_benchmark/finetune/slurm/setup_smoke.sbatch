#!/bin/bash
# One job that does the whole cluster setup and the smoke test on a GPU node, so nothing runs on the login node.
# Upload this file and cargo_cluster_bundle.tar.gz to your home folder, then from the home folder:
#   sbatch setup_smoke.sbatch
# Watch it with:  squeue -u $USER      and read the log:  cat cargo-setup-smoke-<job id>.out
#
# Steps: GPU check, internet check, unpack the bundle into ~/text2sql, Python environment and packages,
# model download, 5 training steps (condition B), 4 test questions with the small adapter.
# Running it again is safe: it unpacks again and reuses the environment and the model if they are already there.
#SBATCH --job-name=cargo-setup-smoke
#SBATCH --account=cuda
#SBATCH --partition=cuda
#SBATCH --qos=cuda
#SBATCH --gres=gpu:rtx_pro_6000:1
#SBATCH --cpus-per-task=4
#SBATCH --mem=32G
#SBATCH --time=01:30:00
#SBATCH --output=%x-%j.out
set -euo pipefail
BUNDLE=${BUNDLE:-$HOME/cargo_cluster_bundle.tar.gz}
WORK=${WORK:-$HOME/text2sql}
MODEL=Qwen/Qwen2.5-Coder-1.5B-Instruct
step() { echo; echo "===== $(date +%H:%M:%S)  $* ====="; }

step "1/7  node and GPU"
hostname
nvidia-smi

step "2/7  internet check"
for url in https://pypi.org https://download.pytorch.org https://huggingface.co; do
  if curl -sSI --max-time 30 "$url" > /dev/null; then echo "ok  $url"; else
    echo "NO INTERNET to $url from this GPU node. Stopping here: ask the HPC team how to install packages."; exit 2; fi
done

step "3/7  unpack the bundle"
test -f "$BUNDLE" || { echo "bundle not found: $BUNDLE"; exit 3; }
mkdir -p "$WORK"
tar xzf "$BUNDLE" -C "$WORK"
cd "$WORK/cargo_benchmark"
mkdir -p finetune/logs
echo "working in $PWD"

step "4/7  Python environment and packages (takes a few minutes the first time)"
# Use the system python3 (its sqlite3 works; the python/3.12.9 module's sqlite3 is broken on the nodes).
# It has no ensurepip, so the environment is made without pip and pip is added with get-pip.py.
# An environment whose Python cannot import sqlite3 (e.g. one made with the module) is removed and made again.
set +u                                     # the venv scripts use variables that may be unset
python3 --version
python3 -c "import sqlite3; print('system python3 sqlite3 ok, SQLite', sqlite3.sqlite_version)"
if [ -d finetune/.venv ] && ! finetune/.venv/bin/python -c "import sqlite3" > /dev/null 2>&1; then
  echo "removing an old environment that cannot import sqlite3"
  rm -rf finetune/.venv
fi
if [ ! -f finetune/.venv/bin/activate ]; then
  rm -rf finetune/.venv
  python3 -m venv --without-pip finetune/.venv
  curl -sS --max-time 120 https://bootstrap.pypa.io/get-pip.py -o finetune/get-pip.py
  finetune/.venv/bin/python finetune/get-pip.py --quiet
  rm -f finetune/get-pip.py
fi
# shellcheck disable=SC1091
source finetune/.venv/bin/activate
set -u
python --version
python -c "import sqlite3; print('environment sqlite3 ok')"
pip install --upgrade pip --quiet
pip install torch --index-url https://download.pytorch.org/whl/cu128 --quiet
pip install -r finetune/requirements.txt --quiet
python - <<'EOF'
import torch, transformers, peft
ok = torch.cuda.is_available()
print("torch", torch.__version__, "| cuda", torch.version.cuda, "| transformers", transformers.__version__, "| peft", peft.__version__)
print("GPU visible:", ok, "|", torch.cuda.get_device_name(0) if ok else "-", "| bf16:", ok and torch.cuda.is_bf16_supported())
if not ok:
    raise SystemExit("PyTorch cannot see the GPU: stopping")
EOF

step "5/7  model download (about 3 GB, only the first time)"
export HF_HOME=$PWD/finetune/hf_cache
python -c "from huggingface_hub import snapshot_download as d; print(d('$MODEL'))"

step "6/7  smoke test: 5 training steps (condition B)"
export HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false
python finetune/train_lora.py --condition B --out finetune/runs/smoke --max-steps 5

step "7/7  smoke test: 4 test questions with the small adapter"
python finetune/predict_hf.py --adapter finetune/runs/smoke/adapter --variant normal --split test --reasoning hint --limit 4 --tag smoke

step "DONE: setup and smoke test worked"
du -sh finetune/.venv finetune/hf_cache 2>/dev/null || true
