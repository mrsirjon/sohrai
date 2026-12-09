"""Put the external systems and every main-benchmark system on the SAME clip subset, then score them together.

    python scripts/ext/merge_and_score.py
Reads  runs/sohrai/bench/full/predictions (main run) and runs/ext/predictions (Bodhan, Shruti),
writes runs/sohrai/bench/subset_ext/ (summary_vs_large-v3.md, summary.csv, paired_vs_large-v3.csv).
"""
import shutil
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, "src")
from sohrai_asr.bench import score  # noqa: E402

FULL, EXT, OUT = Path("runs/sohrai/bench/full/predictions"), Path("runs/ext/predictions"), Path("runs/sohrai/bench/subset_ext")
(OUT / "predictions").mkdir(parents=True, exist_ok=True)
ids = {}
for f in EXT.glob("*.parquet"):
    s = f.stem.split("__")[1]
    ids[s] = set(pd.read_parquet(f).id.astype(str))
    shutil.copy(f, OUT / "predictions" / f.name)
    shutil.copy(f.with_suffix(".json"), OUT / "predictions" / f.with_suffix(".json").name)
for f in FULL.glob("*.parquet"):
    s = f.stem.split("__")[1]
    if s in ids:
        p = pd.read_parquet(f)
        p[p.id.astype(str).isin(ids[s])].to_parquet(OUT / "predictions" / f.name)
        shutil.copy(f.with_suffix(".json"), OUT / "predictions" / f.with_suffix(".json").name)
score(OUT, "large-v3")
