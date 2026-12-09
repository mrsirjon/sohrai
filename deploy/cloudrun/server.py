"""Sohr.ai speech-to-text API for Google Cloud Run (CPU, scales to zero).

POST /transcribe   multipart file=<audio>, header X-API-Key: <key>  ->  {"text": "...", "seconds": ...}
GET  /health

The model is a CTranslate2 (faster-whisper) int8 conversion of your Whisper checkpoint, stored in a
private Hugging Face repo (MODEL_REPO) and downloaded once when an instance starts.
"""
import os
import tempfile
import time

import numpy as np
from fastapi import FastAPI, File, Header, HTTPException, UploadFile
from faster_whisper import WhisperModel
from huggingface_hub import hf_hub_download, snapshot_download

from proxy import PROXY_MARKER, from_proxy

MODEL_REPO = os.environ["MODEL_REPO"]                 # e.g. mrsirjon/sohrai-whisper-small-sat-ct2
API_KEYS = {k.strip() for k in os.environ.get("API_KEYS", "").split(",") if k.strip()}  # invite-only access
MAX_SECONDS = int(os.environ.get("MAX_SECONDS", "300"))

path = snapshot_download(MODEL_REPO, token=os.environ.get("HF_TOKEN"))
PROXY = os.path.exists(os.path.join(path, PROXY_MARKER))
model = WhisperModel(path, device="cpu", compute_type="int8", cpu_threads=int(os.environ.get("THREADS", "2")))
app = FastAPI(title="Sohr.ai STT")


@app.get("/health")
def health():
    return {"ok": True, "model": MODEL_REPO, "proxy_script": PROXY}


@app.post("/transcribe")
async def transcribe(file: UploadFile = File(...), x_api_key: str = Header(default="")):
    if API_KEYS and x_api_key not in API_KEYS:
        raise HTTPException(401, "invalid API key")
    from faster_whisper.audio import decode_audio

    with tempfile.NamedTemporaryFile(suffix=os.path.splitext(file.filename or "")[1] or ".wav") as f:
        f.write(await file.read())
        f.flush()
        wav = decode_audio(f.name, sampling_rate=16000)
    if len(wav) / 16000 > MAX_SECONDS:
        raise HTTPException(413, f"audio longer than {MAX_SECONDS} s")
    t0 = time.time()
    # VAD splits long audio at pauses, so each piece fits Whisper's 30 s window
    segs, _ = model.transcribe(wav, language="bn", task="transcribe", beam_size=1, vad_filter=True,
                               condition_on_previous_text=False, without_timestamps=True)
    text = " ".join(s.text.strip() for s in segs)
    if PROXY:
        text = from_proxy(text)
    return {"text": text, "audio_seconds": round(len(wav) / 16000, 2), "seconds": round(time.time() - t0, 2)}
