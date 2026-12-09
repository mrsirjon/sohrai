#!/usr/bin/env bash
# Experiments added after the main run, from the literature review. Each is resumable.
#   bash scripts/extra_experiments.sh e9   # freeze lower encoder layers: speed test, cost check, train, evaluate vs E8a
set -euo pipefail
cd "$(dirname "$0")/.."
case "${1:-}" in
  e9)
    python -m sohrai_asr.train --config configs/e9_small_freeze2.yaml --speed-test
    python - <<'PY'
import json
c = json.load(open("runs/e9/speed_test.json"))["estimated_cost_usd"]
print(f"E9 estimated cost: ${c}")
if c > 2.5:
    raise SystemExit("E9 would cost more than $2.50: lower epochs in configs/e9_small_freeze2.yaml")
PY
    [ -f runs/e9/best_model/config.json ] || python -m sohrai_asr.train --config configs/e9_small_freeze2.yaml
    python -m sohrai_asr.bench --config configs/bench.yaml \
      --system "whisper:e8a-native=runs/e8a/best_model" --system "whisper:e9-freeze2=runs/e9/best_model" \
      --anchor e8a-native
    python - "${RESULTS_REPO:-mrsirjon/sohrai-bench-results}" <<'PY' || true
import sys
from huggingface_hub import upload_folder
upload_folder(repo_id=sys.argv[1], repo_type="dataset", folder_path="runs/sohrai/bench/full", path_in_repo="runs/sohrai/bench/full",
              allow_patterns=["*.csv", "*.json", "*.md", "*.parquet"])
print("pushed")
PY
    ;;
  *) echo "usage: $0 e9"; exit 1 ;;
esac
