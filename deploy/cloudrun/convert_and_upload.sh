#!/usr/bin/env bash
# Run once on any machine with Python (your PC, Colab or Vast): converts your Whisper model to
# faster-whisper int8 and uploads it to a NEW private repo. Your original model repo is not touched.
#   bash convert_and_upload.sh mrsirjon/sohrai-whisper-small-sat-v3 mrsirjon/sohrai-whisper-small-sat-ct2
set -euo pipefail
SRC="$1"; DST="$2"
pip install -q "ctranslate2>=4.4" "transformers[torch]>=4.44" huggingface_hub
ct2-transformers-converter --model "$SRC" --output_dir ct2_model --quantization int8 \
  --copy_files tokenizer.json preprocessor_config.json
python - "$SRC" ct2_model <<'PY'   # keep the proxy marker so the server maps E8b output back to Ol Chiki
import sys, shutil
from huggingface_hub import hf_hub_download
try:
    shutil.copy(hf_hub_download(sys.argv[1], "sohrai_proxy.json"), sys.argv[2])
    print("proxy-script model: marker copied")
except Exception:
    pass
PY
huggingface-cli repo create "$DST" --private -y 2>/dev/null || true
huggingface-cli upload "$DST" ct2_model . --private
echo "Uploaded to $DST"
