#!/usr/bin/env bash
# One-command Vast.ai run for the Santali benchmark + E8 tokenizer experiment, sized for a ~$12 balance.
#
# Rent: 1x RTX 4090 (24 GB), >= 100 GB disk, >= 16 CPU cores, PyTorch image, ~$0.30-0.50/h.
# Copy this repo and inputs/ (manifest_v1.parquet, data_report.json) to /workspace/santali-whisper-asr, then:
#   export HF_TOKEN=hf_...            # read: IndicVoices + your models + gated baselines; write: result repo
#   export PRICE=0.45                 # the instance's $/h, shown on Vast
#   bash scripts/vast_run.sh all      # or one stage: setup | smoke | bench | lm | e8 | e8eval | pack
#
# Every stage is resumable: if the instance stops, rerun the same command and finished work is skipped.
# Results are pushed to a PRIVATE Hugging Face dataset repo after each stage, so destroying the
# instance never loses them. Estimated spend at $0.45/h is printed before each paid stage.
set -euo pipefail
cd "$(dirname "$0")/.."
PRICE="${PRICE:-0.45}"
RESULTS_REPO="${RESULTS_REPO:-mrsirjon/sohrai-bench-results}"   # private dataset repo, created if missing
START=$(date +%s)

spent() { python - "$START" "$PRICE" <<'PY'
import sys, time; s, p = float(sys.argv[1]), float(sys.argv[2]); print(f"${(time.time()-s)/3600*p:.2f}")
PY
}
note() { echo; echo "=== $* (spent so far this session: $(spent)) ==="; }

push() {  # upload results/predictions privately; never fails the run
  python - "$RESULTS_REPO" <<'PY' || true
import sys, os
from huggingface_hub import create_repo, upload_folder
repo = sys.argv[1]
create_repo(repo, repo_type="dataset", private=True, exist_ok=True)
for d in ["runs/sohrai/bench", "runs/sohrai/lm", "runs/e8a/train_log.json", "runs/e8b/train_log.json", "results_new"]:
    if os.path.isdir(d):
        upload_folder(repo_id=repo, repo_type="dataset", folder_path=d, path_in_repo=d, allow_patterns=["*.csv", "*.json", "*.md", "*.parquet"])
    elif os.path.isfile(d):
        from huggingface_hub import upload_file
        upload_file(repo_id=repo, repo_type="dataset", path_or_fileobj=d, path_in_repo=d)
print("pushed to", repo)
PY
}

setup() {
  note "setup"
  [ -f inputs/manifest_v1.parquet ] || { echo "Missing inputs/manifest_v1.parquet: copy inputs/ from your PC first."; exit 1; }
  [ -n "${HF_TOKEN:-}" ] || { echo "export HF_TOKEN first"; exit 1; }
  pip install -q -e . 2>&1 | tail -1
  pip install -q pytest onnxruntime-gpu onnx torchaudio sentencepiece faster-whisper ctranslate2 2>&1 | tail -1 || true
  pip install -q cactus-needle 2>&1 | tail -1 || echo "(shruti backend unavailable; skipped)"
  python -m pytest -q tests
  python -m sohrai_asr.tokenizer_study --manifest inputs/manifest_v1.parquet | tee runs_tokenizer_study.txt
  note "download + verify all IndicVoices Santali audio once (~30-45 min, needs ~60 GB disk)"
  python -m sohrai_asr.bench --config configs/bench.yaml --prefetch
}

smoke() {  # ~10-15 min: catches broken backends on 20 clips per set before the full run
  note "smoke test (20 clips per set, every system)"
  python -m sohrai_asr.bench --config configs/bench.yaml --limit 20
  echo "Check runs/sohrai/bench/limit20/errors.json; remove failing systems from configs/bench.yaml if needed."
}

bench() {  # ~2 h on a 4090 (~$0.90 at $0.45/h), budget-guarded by configs/bench.yaml
  note "full benchmark"
  python -m sohrai_asr.bench --config configs/bench.yaml
  for s in test valid_seen; do   # diagnostic analysis of our best model (spelling rules are mined on dev in `lm`)
    f="runs/sohrai/bench/full/predictions/large-v3__${s}.parquet"
    [ -f "$f" ] && python -m sohrai_asr.analysis --pred "$f" --train-text inputs/manifest_v1.parquet || true
  done
  push
}

lm() {  # ~45 min: 5-best from large-v3 on LM_LIMIT clips of dev+test (default 2,000), then CPU rescoring
  note "n-best for LM rescoring"
  M=$(grep -m1 "whisper:large-v3=" configs/bench.yaml | sed 's/.*whisper:large-v3=\([^ #]*\).*/\1/')
  python -m sohrai_asr.lm nbest --config configs/bench.yaml --model "large-v3=$M" --sets dev,test --n 5 --limit "${LM_LIMIT:-2000}"
  python -m sohrai_asr.lm rescore --config configs/bench.yaml --name large-v3
  python - <<'PY'   # beam top-1 on dev -> mine spelling-v2 candidates on dev, apply the analysis to test
import pandas as pd
for s in ("dev", "test"):
    x = pd.read_parquet(f"runs/sohrai/lm/nbest_large-v3_{s}.parquet")
    x[x["rank"] == 0].rename(columns={"text": "prediction"})[["id", "speaker", "reference", "prediction"]] \
        .assign(duration=float("nan")).to_parquet(f"runs/sohrai/lm/beam5_large-v3__{s}.parquet")
PY
  python -m sohrai_asr.analysis --pred runs/sohrai/lm/beam5_large-v3__test.parquet \
      --dev-pred runs/sohrai/lm/beam5_large-v3__dev.parquet --train-text inputs/manifest_v1.parquet || true
  push
}

e8() {  # speed tests first, then two ~2-2.5 h trainings (~$2.2 total at $0.45/h)
  note "E8 speed tests"
  python -m sohrai_asr.train --config configs/e8a_small_native.yaml --speed-test
  python -m sohrai_asr.train --config configs/e8b_small_proxy.yaml --speed-test
  python - <<'PY'
import json
a = json.load(open("runs/e8a/speed_test.json")); b = json.load(open("runs/e8b/speed_test.json"))
print(f"E8a ~{a['train_hours']} h (${a['estimated_cost_usd']}), E8b ~{b['train_hours']} h (${b['estimated_cost_usd']})")
if a["estimated_cost_usd"] + b["estimated_cost_usd"] > 6:
    raise SystemExit("E8 would cost more than $6: lower `epochs` in configs/e8*.yaml and rerun.")
PY
  note "E8a training (native Ol Chiki labels)"
  python -m sohrai_asr.train --config configs/e8a_small_native.yaml
  note "E8b training (Latin-proxy labels)"
  python -m sohrai_asr.train --config configs/e8b_small_proxy.yaml
  push
}

e8eval() {  # ~15 min: score E8a vs E8b on test + valid_seen with the same scorer, paired
  note "E8 evaluation"
  python -m sohrai_asr.bench --config configs/bench.yaml \
    --system "whisper:e8a-native=runs/e8a/best_model" --system "whisper:e8b-proxy=runs/e8b/best_model" \
    --anchor e8a-native
  push
}

pack() {
  note "pack"
  mkdir -p results_new
  cp runs/sohrai/bench/full/summary* runs/sohrai/bench/full/paired_vs_*.csv results_new/ 2>/dev/null || true
  cp runs/sohrai/lm/*_analysis.md runs/sohrai/lm/*_spelling_candidates.csv results_new/ 2>/dev/null || true
  cp runs/sohrai/bench/full/predictions/*.json results_new/ 2>/dev/null || true
  cp runs/sohrai/bench/full/predictions/*_analysis.md runs/sohrai/bench/full/predictions/*_spelling_candidates.csv results_new/ 2>/dev/null || true
  cp runs/sohrai/lm/rescore_*.json runs/e8a/train_log.json runs_tokenizer_study.txt results_new/ 2>/dev/null || true
  cp runs/e8b/train_log.json results_new/e8b_train_log.json 2>/dev/null || true
  tar czf results_new.tgz results_new && echo "Download results_new.tgz (no gated transcripts inside)."
  push
  echo "Total spent this session: $(spent). Stop or destroy the instance on Vast now."
}

case "${1:-all}" in
  setup) setup ;; smoke) smoke ;; bench) bench ;; lm) lm ;; e8) e8 ;; e8eval) e8eval ;; pack) pack ;;
  all) setup; smoke; bench; lm; e8; e8eval; pack ;;
  *) echo "usage: $0 [all|setup|smoke|bench|lm|e8|e8eval|pack]"; exit 1 ;;
esac
