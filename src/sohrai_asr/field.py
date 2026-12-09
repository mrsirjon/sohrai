"""Build the Sohr.ai field test set: real phone recordings, unseen by every ASR system.

Folder layout (from the Workroom / review panel export):
    field/clips/*.wav            any sample rate, mono or stereo
    field/transcripts.csv        file,text,speaker[,gender,age_group,district,device,environment]

    python -m sohrai_asr.field --dir field --manifest inputs/manifest_v1.parquet

Writes field/field_manifest.parquet (used by `bench --sets field`) and field/field_report.json.
Every clip must have a native-verified transcript; see docs/FIELD_RECORDING_PROTOCOL.md.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import pandas as pd

from .text import norm_spelling, olchiki_share

META = ["gender", "age_group", "district", "device", "environment"]


def build(folder: Path, manifest: str | None = None) -> tuple[pd.DataFrame, dict]:
    import soundfile as sf

    t = pd.read_csv(folder / "transcripts.csv", dtype=str).fillna("")
    problems, rows = [], []
    known = set()
    if manifest:
        man = pd.read_parquet(manifest)
        known = {norm_spelling(x) for x in man.text}
    for r in t.itertuples():
        p = folder / "clips" / r.file
        if not p.exists():
            problems.append((r.file, "missing audio"))
            continue
        info = sf.info(p)
        dur = info.frames / info.samplerate
        text = " ".join(str(r.text).split())
        why = None
        if not 0.5 <= dur <= 30:
            why = f"duration {dur:.1f}s (keep 0.5-30 s clips; split longer recordings)"
        elif olchiki_share(text) < 0.95:
            why = "transcript is not Ol Chiki"
        elif not str(r.speaker).strip():
            why = "no speaker id"
        if why:
            problems.append((r.file, why))
            continue
        rows.append(dict(path=str(p), text=text, duration=round(dur, 3),
                         speaker="field_" + hashlib.sha256(str(r.speaker).encode()).hexdigest()[:12],
                         sentence_in_indicvoices=norm_spelling(text) in known,
                         **{m: getattr(r, m, "") for m in META}))
    d = pd.DataFrame(rows)
    rep = {"clips": len(d), "speakers": int(d.speaker.nunique()) if len(d) else 0,
           "hours": round(d.duration.sum() / 3600, 2) if len(d) else 0,
           "rejected": len(problems), "rejected_examples": problems[:20],
           "sentences_also_in_indicvoices": int(d.sentence_in_indicvoices.sum()) if len(d) else 0}
    for m in META:
        if len(d) and d[m].astype(bool).any():
            rep[f"by_{m}"] = d.groupby(m).speaker.nunique().to_dict()
    return d, rep


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default="field")
    ap.add_argument("--manifest", default=None, help="IndicVoices manifest, to flag reused sentences")
    args = ap.parse_args()
    folder = Path(args.dir)
    d, rep = build(folder, args.manifest)
    d.to_parquet(folder / "field_manifest.parquet")
    (folder / "field_report.json").write_text(json.dumps(rep, ensure_ascii=False, indent=2))
    print(json.dumps(rep, ensure_ascii=False, indent=2))
    if rep["speakers"] < 10 or rep["hours"] < 1:
        print("Note: aim for at least 10 speakers and 1 hour before reporting field WER in a paper.")


if __name__ == "__main__":
    main()
