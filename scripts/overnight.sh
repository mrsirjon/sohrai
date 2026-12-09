#!/usr/bin/env bash
# Everything in one go, most important results first. Each stage is resumable and failures do not stop the next stage.
#   setsid nohup bash scripts/overnight.sh > overnight.log 2>&1 < /dev/null &
# (setsid detaches it from Jupyter, so a kernel crash cannot kill the run.)
# Optional phone notifications: export NTFY=<your-private-ntfy-topic> to get a message after each stage.
set -uo pipefail
cd "$(dirname "$0")/.."
# Some Vast images ship python3 without a `python` command: add a shim so every script finds it.
mkdir -p .bin; command -v python >/dev/null 2>&1 || ln -sf "$(command -v python3)" .bin/python; export PATH="$PWD/.bin:$PATH"
# large-v3 at batch 32 runs out of memory on long clips on a 24 GB GPU; 8 fits with room to spare.
export WHISPER_BATCH="${WHISPER_BATCH:-8}" PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
TOPIC="${NTFY:-}"
note() { [ -n "$TOPIC" ] && { curl -s -d "$1" "ntfy.sh/$TOPIC" >/dev/null || true; }; echo "[$(date +%H:%M)] $1"; }

bash scripts/vast_run.sh setup || { note "Setup FAILED - check overnight.log"; exit 1; }
note "1/6 Setup done, benchmark starting"
bash scripts/vast_run.sh bench; note "2/6 Benchmark done (exit $?)"
{ bash scripts/extra_baselines.sh export && bash scripts/extra_baselines.sh shruti; bash scripts/extra_baselines.sh bodhan; bash scripts/extra_baselines.sh score; }
note "3/6 Bodhan + Shruti 7-system table done (exit $?)"
bash scripts/vast_run.sh lm; note "4/6 LM rescoring done (exit $?)"
{ bash scripts/vast_run.sh e8 && bash scripts/vast_run.sh e8eval; }; note "5/6 E8 tokenizer experiment done (exit $?)"
bash scripts/extra_experiments.sh e9; note "6/6 E9 frozen layers done (exit $?)"
bash scripts/vast_run.sh pack
note "ALL DONE - results in ${RESULTS_REPO:-your results repo}. The guard stops the instance in ~10 min."
