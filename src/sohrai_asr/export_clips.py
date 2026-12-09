"""Write the benchmark's evaluation clips as 16 kHz WAV files, for systems that run in their own environment.

    python -m sohrai_asr.export_clips --config configs/bench.yaml --sets test,valid_seen --limit 500 --out runs/ext/clips

Uses the same deterministic speaker-spread sample as `bench --limit`, so clip ids match the main benchmark.
Writes <out>/<set>/<id>.wav and <out>/<set>/clips.parquet (id, speaker, reference, path, duration).
"""
import argparse
from pathlib import Path

import pandas as pd
import soundfile as sf

from .bench import load_sets, waves_of
from .config import Config, hf_token


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--sets", default="test,valid_seen")
    ap.add_argument("--limit", type=int, default=500)
    ap.add_argument("--out", default="runs/ext/clips")
    a = ap.parse_args()
    cfg = Config.load(a.config)
    for s, d in load_sets(cfg, a.sets.split(","), hf_token(), a.limit).items():
        out = Path(a.out) / s
        out.mkdir(parents=True, exist_ok=True)
        rows = []
        for i, spk, ref, w in zip(d.index.astype(str), d.speaker, d.text, waves_of(d)):
            p = out / f"{i}.wav"
            if not p.exists():
                sf.write(p, w, 16000, subtype="PCM_16")
            rows.append(dict(id=i, speaker=spk, reference=ref, path=str(p.resolve()), duration=len(w) / 16000))
        pd.DataFrame(rows).to_parquet(out / "clips.parquet")
        print(f"{s}: {len(rows)} clips -> {out}")


if __name__ == "__main__":
    main()
