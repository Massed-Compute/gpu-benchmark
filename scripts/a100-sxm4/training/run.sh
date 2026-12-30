#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
umask 077
python3 - <<'PYTHON'
import shutil, sys, os
from pathlib import Path
if sys.version_info[:2] not in ((3,11),(3,12)):
    sys.exit("Use Python 3.11 or 3.12 with its venv package")
cache = Path(os.environ.get("HF_HUB_CACHE", os.environ.get("HF_HOME", "~/.cache/huggingface"))).expanduser()
while not cache.exists():
    cache = cache.parent
if shutil.disk_usage(".").free < 20*2**30 or shutil.disk_usage(cache).free < 230*2**30:
    sys.exit("Insufficient space for the training environment and model cache")
PYTHON
mkdir raw
date +%s.%N > raw/start.epoch
export CUDA_DEVICE_ORDER=PCI_BUS_ID TOKENIZERS_PARALLELISM=false OMP_NUM_THREADS=2
[[ -z "${CUDA_VISIBLE_DEVICES:-}" || "$CUDA_VISIBLE_DEVICES" == "0,1,2,3,4,5,6,7" ]] || exit 1
nvidia-smi --query-gpu=name --format=csv,noheader > raw/gpus.txt
[[ $(grep -c 'A100-SXM4-80GB' raw/gpus.txt) == 8 && $(wc -l < raw/gpus.txt) == 8 ]] || { echo "Expected exactly eight A100-SXM4-80GB cards"; exit 1; }
nvidia-smi topo -m > raw/topology.txt
grep -q 'NV[0-9]' raw/topology.txt || { echo "Expected NVLink"; exit 1; }
python3 -m venv .venv
source .venv/bin/activate
python -m pip install pip==25.1.1 setuptools==75.8.0 wheel==0.45.1 packaging==24.2 numpy==1.26.4 ninja==1.11.1.4
python -m pip install torch==2.6.0 --index-url https://download.pytorch.org/whl/cu124
# DeepSpeed inspects nvcc even with prebuilt ops disabled.
if ! command -v nvcc >/dev/null; then
    export CUDA_HOME="$PWD/.cuda124"
    mkdir -p "$CUDA_HOME"
    curl --fail --location --retry 2 --output cuda-nvcc.tar.xz https://developer.download.nvidia.com/compute/cuda/redist/cuda_nvcc/linux-x86_64/cuda_nvcc-linux-x86_64-12.4.131-archive.tar.xz
    echo '7ffba1ada0e4b8c17e451ac7a60d386aa2642ecd08d71202a0b100c98bd74681  cuda-nvcc.tar.xz' | sha256sum -c -
    tar -xf cuda-nvcc.tar.xz -C "$CUDA_HOME" --strip-components=1
    export PATH="$CUDA_HOME/bin:$PATH"
fi
nvcc --version > raw/nvcc.txt
DS_BUILD_OPS=0 python -m pip install --no-build-isolation -r requirements.txt
python -m pip check
python -m pip freeze --all > raw/versions.txt
python -V >> raw/versions.txt
python - <<'PYTHON'
import torch, deepspeed, peft, pyarrow.parquet, transformers
from transformers.integrations import HfDeepSpeedConfig
from config import DS
if torch.cuda.device_count() != 8 or not torch.cuda.is_bf16_supported():
    raise RuntimeError("Expected eight BF16-capable GPUs")
for index in range(8):
    if torch.cuda.get_device_properties(index).total_memory < 75*2**30:
        raise RuntimeError("Unexpected device memory on GPU %d" % index)
if not HfDeepSpeedConfig(DS).is_zero3():
    raise RuntimeError("DeepSpeed ZeRO-3 required")
PYTHON
sha256sum config.py prepare.py train.py run.sh requirements.txt report.py > raw/scripts.sha256
python prepare.py
date +%s.%N > raw/prepared.epoch
nvidia-smi --query-gpu=timestamp,index,name,memory.used,memory.total,utilization.gpu,power.draw,driver_version --format=csv,noheader,nounits --loop-ms=500 > raw/nvidia-smi.txt &
monitor=$!
trap 'kill "$monitor" 2>/dev/null || true; wait "$monitor" 2>/dev/null || true' EXIT
HF_HUB_OFFLINE=1 torchrun --standalone --nnodes=1 --nproc-per-node=8 train.py 2>&1 | tee training.private.log
kill "$monitor"
wait "$monitor" || true
trap - EXIT
date +%s.%N > raw/end.epoch
cp adapter/adapter_config.json raw/
sha256sum adapter/adapter_model.safetensors > raw/adapter.sha256
python report.py raw
touch raw/DONE
