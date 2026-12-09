#!/usr/bin/env bash
# Bodhan Indic-Transcribe and Udgam Labs Shruti, each in its OWN Python environment (their dependencies clash
# with the main one), on the same 500+500 clips (test, valid_seen) as the main benchmark, then scored together.
#   bash scripts/extra_baselines.sh export   # write the WAV clips (main env, a few minutes)
#   bash scripts/extra_baselines.sh shruti   # CPU, can run while the main GPU run is going
#   bash scripts/extra_baselines.sh bodhan   # GPU, ~1 h; run after the main run (or while only CPU work is going)
#   bash scripts/extra_baselines.sh score    # after the main run has finished
#   bash scripts/extra_baselines.sh check-bodhan / check-shruti   # print 3 outputs first, a 1-minute sanity check
set -euo pipefail
cd "$(dirname "$0")/.."
LIMIT="${LIMIT:-500}"
command -v uv >/dev/null || pip install -q uv

env_shruti() {
  [ -x /workspace/venv_shruti/bin/python ] && return
  uv venv -q -p 3.11 /workspace/venv_shruti
  uv pip install -q --python /workspace/venv_shruti/bin/python cactus-compute huggingface_hub pandas pyarrow soundfile
}
env_bodhan() {
  [ -x /workspace/venv_bodhan/bin/python ] && return
  uv venv -q -p 3.10 /workspace/venv_bodhan
  uv pip install -q --python /workspace/venv_bodhan/bin/python torch torchaudio "transformers>=4.44,<5" \
     sentencepiece soundfile librosa huggingface_hub pandas pyarrow
}

case "${1:-}" in
  export) python -m sohrai_asr.export_clips --config configs/bench.yaml --sets test,valid_seen --limit "$LIMIT" --out runs/ext/clips ;;
  check-shruti) env_shruti; /workspace/venv_shruti/bin/python scripts/ext/run_external.py --system shruti --check 3 ;;
  check-bodhan) env_bodhan; /workspace/venv_bodhan/bin/python scripts/ext/run_external.py --system bodhan --check 3 ;;
  shruti) env_shruti; /workspace/venv_shruti/bin/python scripts/ext/run_external.py --system shruti ;;
  bodhan) env_bodhan; /workspace/venv_bodhan/bin/python scripts/ext/run_external.py --system bodhan ;;
  score)
    python scripts/ext/merge_and_score.py
    python - "${RESULTS_REPO:-mrsirjon/sohrai-bench-results}" <<'PY' || true
import sys
from huggingface_hub import upload_folder
upload_folder(repo_id=sys.argv[1], repo_type="dataset", folder_path="runs/sohrai/bench/subset_ext",
              path_in_repo="runs/sohrai/bench/subset_ext", allow_patterns=["*.csv", "*.json", "*.md", "*.parquet"])
print("pushed")
PY
    ;;
  *) echo "usage: $0 export|check-shruti|check-bodhan|shruti|bodhan|score"; exit 1 ;;
esac
