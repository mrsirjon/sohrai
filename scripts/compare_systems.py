"""Where do the other Santali systems beat our model? CPU only, reads saved predictions, safe to run alongside training.

    nice -n 19 python scripts/compare_systems.py            # writes results/compare_systems.md and prints it

For each outside system vs our large-v3, on identical clips (norm+spelling-v1 view):
  - WER by speaking style, clip length, and clips with/without words unseen in our training text
  - recall of unseen vs known reference words (bag-of-words match)
  - clip-level wins / losses / ties, and the oracle WER of picking the better system per clip
  - the words they get right most often where we fail
"""
from __future__ import annotations

import sys
from collections import Counter
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from sohrai_asr.metrics import edit_ops  # noqa: E402
from sohrai_asr.text import norm_spelling  # noqa: E402

OURS = "large-v3"
SOURCES = [  # (folder, outside systems to compare)
    (Path("runs/sohrai/bench/full/predictions"), ["indicconformer-600m-rnnt", "sravaani-1.0"]),
    (Path("runs/sohrai/bench/subset_ext/predictions"), ["bodhan-indic-transcribe-core", "shruti-santali"]),
]
SETS = ["test", "valid_seen"]
MAN = Path("inputs/manifest_v1.parquet")


def errs(ref: str, hyp: str) -> tuple[int, int]:
    r, h = norm_spelling(ref).split(), norm_spelling(hyp or "").split()
    return sum(edit_ops(r, h)), len(r)


def wer(g: pd.DataFrame, col: str) -> float:
    return 100 * g[col].sum() / max(g.n.sum(), 1)


def main():
    man = pd.read_parquet(MAN)
    train_vocab = Counter(w for t in man[man.split == "train"].text for w in norm_spelling(t).split())
    meta = man[["scenario"]].assign(id=man.index.astype(str))
    L = ["# Where other systems beat our large-v3", "",
         "Identical clips, norm+spelling-v1 view. 'Unseen' = word never in our training transcripts. "
         "Negative gap = the other system is better.", ""]
    for folder, others in SOURCES:
        for s in SETS:
            fo = folder / f"{OURS}__{s}.parquet"
            if not fo.exists():
                continue
            ours = pd.read_parquet(fo)
            for sysname in others:
                ft = folder / f"{sysname}__{s}.parquet"
                if not ft.exists():
                    continue
                th = pd.read_parquet(ft)[["id", "prediction"]].rename(columns={"prediction": "theirs"})
                d = ours.merge(th, on="id").merge(meta, on="id", how="left")
                d[["e_ours", "n"]] = [errs(r, h) for r, h in zip(d.reference, d.prediction)]
                d["e_theirs"] = [errs(r, h)[0] for r, h in zip(d.reference, d.theirs)]
                d["has_unseen"] = [any(w not in train_vocab for w in norm_spelling(r).split()) for r in d.reference]
                d["len"] = pd.cut(d.duration, [0, 3, 6, 10, 20, 31],
                                  labels=["<3 s", "3-6 s", "6-10 s", "10-20 s", "20-30 s"])

                def row(name, g):
                    a, b = wer(g, "e_ours"), wer(g, "e_theirs")
                    return f"| {name} | {len(g):,} | {a:.1f} | {b:.1f} | {b - a:+.1f} |"

                L += [f"## {sysname} vs {OURS} on `{s}` ({len(d):,} clips)", "",
                      "| Slice | Clips | Ours | Theirs | Gap |", "|---|---|---|---|---|", row("All", d)]
                for k, g in d.groupby("scenario"):
                    L.append(row(f"Style: {k}", g))
                for k, g in d.groupby("len", observed=True):
                    L.append(row(f"Length: {k}", g))
                L += [row("Clips with unseen words", d[d.has_unseen]), row("Clips without", d[~d.has_unseen]), ""]

                rec = {"ours": Counter(), "theirs": Counter()}
                tot = Counter()
                lost = Counter()
                for r, ho, ht in zip(d.reference, d.prediction, d.theirs):
                    so, st = set(norm_spelling(ho or "").split()), set(norm_spelling(ht or "").split())
                    for w in norm_spelling(r).split():
                        k = "unseen" if w not in train_vocab else "known"
                        tot[k] += 1
                        rec["ours"][k] += w in so
                        rec["theirs"][k] += w in st
                        if w in st and w not in so:
                            lost[w] += 1
                L += ["| Word recall | Ours | Theirs |", "|---|---|---|"]
                for k in ("known", "unseen"):
                    L.append(f"| {k} words ({tot[k]:,}) | {100 * rec['ours'][k] / max(tot[k], 1):.1f} % | "
                             f"{100 * rec['theirs'][k] / max(tot[k], 1):.1f} % |")
                win = (d.e_ours < d.e_theirs).sum()
                loss = (d.e_ours > d.e_theirs).sum()
                oracle = 100 * d[["e_ours", "e_theirs"]].min(axis=1).sum() / d.n.sum()
                L += ["", f"Clips: ours better **{win:,}**, theirs better **{loss:,}**, tied {len(d) - win - loss:,}. "
                          f"Oracle (best of the two per clip): **{oracle:.1f}** WER, so the systems make different "
                          f"mistakes and combining them (ROVER) has room to help.", "",
                      "Words they get right most often where we miss: " +
                      ", ".join(f"{w} ({c})" for w, c in lost.most_common(15)), ""]
                print(f"done: {sysname} / {s}", flush=True)
    Path("results").mkdir(exist_ok=True)
    Path("results/compare_systems.md").write_text("\n".join(L), encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
