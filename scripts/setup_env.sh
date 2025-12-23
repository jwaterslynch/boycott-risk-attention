#!/usr/bin/env bash
set -euo pipefail

python3 -m venv .venv
source .venv/bin/activate

python3 -m pip install --upgrade pip

# core stack; keep versions aligned with your Brandwatch work
python3 -m pip install \
  duckdb==1.3.2 \
  pandas==2.3.2 \
  pyarrow==21.0.0 \
  polars==1.33.0 \
  python-dateutil \
  chardet \
  numpy \
  jupyter \
  matplotlib \
  seaborn \
  pyyaml \
  python-dotenv \
  requests

echo "Env ready. Activate with: source .venv/bin/activate"
