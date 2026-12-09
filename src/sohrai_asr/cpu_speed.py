"""Which model can app.sohr.ai afford on a CPU server? Accuracy vs speed with faster-whisper int8.

    pip install faster-whisper ctranslate2
    ct2-transformers-converter --model <hf_model_or_dir> --output_dir ct2/<name> --quantization int8 \
        --copy_files tokenizer.json preprocessor_config.json
    # proxy-trained models: also copy sohrai_proxy.json into ct2/<name>/
    python -m sohrai_asr.cpu_speed --model small=ct2/small --model large=ct2/large \
        --field field/field_manifest.parquet --limit 200 --threads 8

Run it on the server that will host the app (e.g. the Contabo VPS) for real numbers; it costs nothing.
`--field` takes any manifest with path,text,speaker columns (field set, or your own test clips).
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import pandas as pd

from .bench import sample, waves_of
from .metrics import score_set
from .proxy import PROXY_MARKER, from_proxy


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", action="append", required=True, help="name=ct2_dir")
    ap.add_argument("--field", required=True)
    ap.add_argument("--limit", type=int, default=200)
    ap.add_argument("--threads", type=int, default=8)
    ap.add_argument("--beam", type=int, default=1)
    args = ap.parse_args()
    from faster_whisper import WhisperModel

    d = sample(pd.read_parquet(args.field), args.limit)
    waves = waves_of(d)
    audio_s = sum(len(w) for w in waves) / 16000
    rows = []
    for spec in args.model:
        name, path = spec.split("=", 1)
        proxy = (Path(path) / PROXY_MARKER).exists()
        m = WhisperModel(path, device="cpu", compute_type="int8", cpu_threads=args.threads)
        t0 = time.time()
        hyp = []
        for w in waves:
            segs, _ = m.transcribe(w, language="bn", task="transcribe", beam_size=args.beam,
                                   without_timestamps=True, condition_on_previous_text=False, vad_filter=False)
            t = " ".join(s.text.strip() for s in segs)
            hyp.append(from_proxy(t) if proxy else t)
        secs = time.time() - t0
        sc = [r for r in score_set("cpu", d.text.tolist(), hyp, d.speaker.tolist()) if r["view"] == "norm+spelling-v1"][0]
        rows.append(dict(model=name, clips=len(d), audio_min=round(audio_s / 60, 1), rtf=round(secs / audio_s, 3),
                         sec_per_10s_clip=round(10 * secs / audio_s, 2), WER=round(sc["WER"], 1),
                         CER=round(sc["CER"], 1), threads=args.threads, proxy=proxy))
        print(rows[-1])
    out = pd.DataFrame(rows)
    out.to_csv("cpu_speed.csv", index=False)
    print(out.to_string(index=False))
    print("RTF < 1 means faster than real time on this CPU; for live transcription aim for RTF < 0.5.")


if __name__ == "__main__":
    main()
