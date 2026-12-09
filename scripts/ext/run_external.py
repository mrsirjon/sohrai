"""Run ONE external Santali ASR system on exported WAV clips, inside that system's own environment.
Needs only pandas, pyarrow, soundfile and the system's own packages (no sohrai_asr import).

    python scripts/ext/run_external.py --system bodhan --clips runs/ext/clips --out runs/ext/predictions
    python scripts/ext/run_external.py --system shruti --clips runs/ext/clips --out runs/ext/predictions

Writes <system>__<set>.parquet (id, speaker, reference, prediction, duration) and a .json with speed,
in the same format as sohrai_asr.bench, so the same scorer is used for everyone.
Outputs are saved exactly as each system returns them: no cleaning that could favour or penalise a system.
"""
import argparse
import json
import os
import sys
import time
from pathlib import Path

import pandas as pd


def load(system):
    token = os.environ.get("HF_TOKEN")
    if system == "bodhan":
        from huggingface_hub import snapshot_download

        repo = snapshot_download("bodhan-ai/indic-transcribe-core", token=token)
        sys.path.insert(0, repo)
        from indic_transcribe import IndicTranscribe

        asr = IndicTranscribe.from_pretrained(repo)

        def run(path):
            r = asr(path, lang="sat")
            if isinstance(r, dict):
                r = r.get("text", r)
            return getattr(r, "text", r)

        note = "Bodhan AI + AI4Bharat Indic-Transcribe core, own env (Python 3.10, transformers<5), lang=sat"
        return run, "bodhan-indic-transcribe-core", note
    if system == "shruti":
        os.environ.setdefault("CACTUS_TELEMETRY", "0")
        from cactus import Whistle
        from huggingface_hub import hf_hub_download

        f = hf_hub_download("udgamlabs/shruti-santali", "shruti-santali.cact", token=token)
        hf_hub_download("udgamlabs/shruti-santali", "config.json", token=token)
        model = Whistle(f)

        def run(path):
            r = model.transcribe(path)
            if isinstance(r, dict):  # cactus returns {'text': ..., 'language': ..., timings}
                r = r.get("text", "")
            return getattr(r, "text", r)

        note = "Udgam Labs Shruti Santali (56M, on-device), cactus-compute, CPU"
        return run, "shruti-santali", note
    raise SystemExit(f"unknown system {system}")


def olchiki_share(t):
    letters = [c for c in str(t) if c.isalpha()]
    return sum("᱐" <= c <= "᱿" for c in letters) / len(letters) if letters else 0.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--system", required=True, choices=["bodhan", "shruti"])
    ap.add_argument("--clips", default="runs/ext/clips")
    ap.add_argument("--out", default="runs/ext/predictions")
    ap.add_argument("--check", type=int, default=0, help="only run this many clips and print them (sanity check)")
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    run, name, note = load(a.system)
    print(f"{name}: loaded in {time.time() - t0:.0f}s", flush=True)
    for clips in sorted(Path(a.clips).glob("*/clips.parquet")):
        s = clips.parent.name
        d = pd.read_parquet(clips)
        if a.check:
            for r in d.head(a.check).itertuples():
                h = str(run(r.path))
                print(f"REF: {r.reference[:100]}\nHYP: {h[:200]}\n", flush=True)
            return
        f = out / f"{name}__{s}.parquet"
        if f.exists():
            print(f"{name} {s}: done already")
            continue
        hyp, t0 = [], time.time()
        for k, r in enumerate(d.itertuples()):
            try:
                hyp.append(str(run(r.path)))
            except Exception as exc:  # one bad clip must not lose the rest
                print(f"clip {r.id} failed: {exc!r}"[:200], flush=True)
                hyp.append("")
            if k == 19:
                share = sum(olchiki_share(h) for h in hyp) / len(hyp)
                print(f"{name} {s}: first 20 outputs {100 * share:.0f} % Ol Chiki | example: {hyp[0][:120]}", flush=True)
        secs = time.time() - t0
        d.assign(prediction=hyp)[["id", "speaker", "reference", "prediction", "duration"]].to_parquet(f)
        rtf = secs / d.duration.sum()
        f.with_suffix(".json").write_text(json.dumps(
            {"system": name, "set": s, "clips": len(d), "seconds": secs, "rtf": rtf, "note": note}, indent=2))
        print(f"{name} {s}: {len(d)} clips, RTF {rtf:.3f}", flush=True)


if __name__ == "__main__":
    main()
