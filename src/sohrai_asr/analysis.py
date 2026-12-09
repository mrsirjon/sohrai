"""Where do the errors come from? CPU only, runs on saved predictions.

    python -m sohrai_asr.analysis --pred runs/sohrai/bench/full/predictions/large-v3__test.parquet \
        --train-text inputs/manifest_v1.parquet --dev-pred runs/sohrai/bench/full/predictions/large-v3__dev.parquet

Writes <pred>_analysis.md plus CSVs next to it. Sections:
  1. error types (S/D/I), hallucination loops, empty outputs
  2. word-boundary errors: clips whose only mistake is where spaces go
  3. spelling-variant confusions (words that differ only by ᱹ ᱸ marks) -> candidate spelling-v2 rules,
     mined on DEV only so the test score is not tuned on itself
  4. out-of-vocabulary words (never seen in training transcripts) vs known words
  5. error rate by clip length, by speaker, and by any speaker metadata columns present
  6. most frequent substitutions
"""
from __future__ import annotations

import argparse
import unicodedata
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd

from .text import OL_CHIKI, norm_spelling

AUTO_META = ["gender", "age_group", "scenario", "district", "state", "qualification"]
MARKS = {"ᱹ", "ᱸ", "ᱺ", "ᱻ", "ᱼ", "ᱽ"}  # ᱹ ᱸ ᱺ ᱻ ᱼ ᱽ (Ol Chiki modifiers)


def strip_marks(w: str) -> str:
    return "".join(c for c in w if c not in MARKS)


def is_olchiki_word(w: str) -> bool:
    return any(OL_CHIKI[0] <= c <= OL_CHIKI[1] for c in w)


def align(ref: str, hyp: str):
    """Yield (op, ref_words, hyp_words) chunks: op in equal/substitute/delete/insert."""
    import jiwer

    r, h = ref.split(), hyp.split()
    if not r:
        return []
    out = jiwer.process_words(ref, hyp or "")
    chunks = []
    for a in out.alignments[0]:
        chunks.append((a.type, r[a.ref_start_idx:a.ref_end_idx], h[a.hyp_start_idx:a.hyp_end_idx]))
    return chunks


def repeated_loop(h: str, n: int = 4) -> bool:
    w = h.split()
    run = 1
    for a, b in zip(w, w[1:]):
        run = run + 1 if a == b else 1
        if run >= n:
            return True
    # repeated bigram loops
    bi = list(zip(w, w[1:]))
    return any(c >= n for c in Counter(bi).values()) and len(w) > 3 * n


def analyse(p: pd.DataFrame, train_vocab: set[str] | None):
    clip_rows, subs = [], Counter()
    oov = Counter()
    for r in p.itertuples():
        ref, hyp = norm_spelling(r.reference), norm_spelling(r.prediction or "")
        if not ref:
            continue
        S = D = I = 0
        for op, rw, hw in align(ref, hyp):
            if op == "substitute":
                S += len(rw)
                for a, b in zip(rw, hw):
                    subs[(a, b)] += 1
            elif op == "delete":
                D += len(rw)
            elif op == "insert":
                I += len(hw)
            if train_vocab is not None and op != "insert":
                for w in rw:
                    key = "oov" if w not in train_vocab else "known"
                    oov[(key, "words")] += 1
                    oov[(key, "errors")] += op != "equal"
        n = len(ref.split())
        clip_rows.append(dict(id=r.id, speaker=r.speaker, duration=getattr(r, "duration", np.nan), words=n,
                              S=S, D=D, I=I, errors=S + D + I,
                              spacing_only=(S + D + I) > 0 and ref.replace(" ", "") == hyp.replace(" ", ""),
                              empty_out=not hyp.strip(), loop=repeated_loop(hyp),
                              non_olchiki_ref_words=sum(not is_olchiki_word(w) for w in ref.split())))
    return pd.DataFrame(clip_rows), subs, oov


def wer(df):
    return 100 * df.errors.sum() / max(df.words.sum(), 1)


def spelling_candidates(subs: Counter, train_counts: Counter | None, min_count: int = 5) -> pd.DataFrame:
    rows = []
    seen = set()
    for (a, b), c in subs.most_common():
        if a == b or strip_marks(a) != strip_marks(b) or c < min_count:
            continue
        key = tuple(sorted((a, b)))
        if key in seen:
            continue
        seen.add(key)
        back = subs.get((b, a), 0)
        ta, tb = (train_counts or {}).get(a, 0), (train_counts or {}).get(b, 0)
        canonical = a if ta >= tb else b
        rows.append(dict(ref_form=a, hyp_form=b, ref_to_hyp=c, hyp_to_ref=back, train_count_ref=ta,
                         train_count_hyp=tb, suggested_canonical=canonical))
    return pd.DataFrame(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pred", required=True, help="predictions parquet from sohrai_asr.bench")
    ap.add_argument("--train-text", default=None, help="manifest parquet: train transcripts give the vocabulary")
    ap.add_argument("--dev-pred", default=None, help="DEV predictions to mine spelling-v2 candidates from")
    ap.add_argument("--meta", default=None, help="optional parquet: speaker + metadata columns (gender, district...)")
    args = ap.parse_args()

    pred = Path(args.pred)
    p = pd.read_parquet(pred)
    vocab, tcounts, man = None, None, None
    if args.train_text:
        man = pd.read_parquet(args.train_text)
        tcounts = Counter(w for t in man.loc[man.split == "train", "text"] for w in norm_spelling(t).split())
        vocab = set(tcounts)
    clips, subs, oov = analyse(p, vocab)
    base = pred.with_suffix("")
    clips.to_csv(f"{base}_clips.csv", index=False)

    L = [f"# Error analysis: `{pred.stem}`", "",
         f"{len(clips):,} clips, {clips.words.sum():,} reference words, WER {wer(clips):.2f} % (norm+spelling-v1).", ""]
    tot = clips[["S", "D", "I"]].sum()
    L += ["## 1. Error types", "",
          f"| Substitutions | Deletions | Insertions |", "|---|---|---|",
          f"| {tot.S:,} ({100 * tot.S / tot.sum():.0f} %) | {tot.D:,} ({100 * tot.D / tot.sum():.0f} %) | "
          f"{tot.I:,} ({100 * tot.I / tot.sum():.0f} %) |", "",
          f"- Empty outputs: {clips.empty_out.sum():,} clips ({100 * clips.empty_out.mean():.2f} %)",
          f"- Repetition loops (hallucination): {clips.loop.sum():,} clips, carrying "
          f"{100 * clips.loc[clips.loop, 'errors'].sum() / max(clips.errors.sum(), 1):.1f} % of all errors", ""]

    sp = clips.spacing_only
    L += ["## 2. Word-boundary errors", "",
          f"{sp.sum():,} clips ({100 * sp.mean():.1f} %) are wrong **only** in where spaces go; they hold "
          f"{100 * clips.loc[sp, 'errors'].sum() / max(clips.errors.sum(), 1):.1f} % of all word errors. "
          "If this is large, report a space-insensitive CER and consider word-segmentation normalisation.", ""]

    mine_from = subs
    src = "this set (diagnostic only: do not tune test rules on test)"
    if args.dev_pred:
        _, mine_from, _ = analyse(pd.read_parquet(args.dev_pred), None)
        src = "DEV predictions (safe to apply to test)"
    cand = spelling_candidates(mine_from, tcounts)
    cand.to_csv(f"{base}_spelling_candidates.csv", index=False)
    mark_errs = sum(c for (a, b), c in subs.items() if a != b and strip_marks(a) == strip_marks(b))
    L += ["## 3. Spelling-variant confusions (ᱹ ᱸ marks)", "",
          f"{mark_errs:,} substitutions ({100 * mark_errs / max(tot.S, 1):.1f} % of substitutions) differ only by "
          f"Ol Chiki modifier marks. Candidate spelling-v2 rules mined from {src}; "
          "**check each with a native speaker before adopting**:", ""]
    if len(cand):
        L += ["| Reference | Output | ref→out | out→ref | train freq (ref / out) | Suggested standard |",
              "|---|---|---|---|---|---|"]
        for r in cand.head(25).itertuples():
            L.append(f"| {r.ref_form} | {r.hyp_form} | {r.ref_to_hyp} | {r.hyp_to_ref} | "
                     f"{r.train_count_ref} / {r.train_count_hyp} | {r.suggested_canonical} |")
    L.append("")

    if vocab is not None:
        ko, kk = oov[("oov", "words")], oov[("known", "words")]
        L += ["## 4. Unseen words", "",
              f"- {ko:,} of {ko + kk:,} reference words ({100 * ko / max(ko + kk, 1):.1f} %) never occur in the "
              f"training transcripts. Error rate on them: **{100 * oov[('oov', 'errors')] / max(ko, 1):.1f} %**, "
              f"against {100 * oov[('known', 'errors')] / max(kk, 1):.1f} % on known words.",
              "- A large gap means more text (a language model, more vocabulary) helps more than more audio.", ""]

    clips["len_bucket"] = pd.cut(clips.duration, [0, 3, 6, 10, 20, 31], labels=["<3 s", "3-6 s", "6-10 s", "10-20 s", "20-30 s"])
    by_len = clips.groupby("len_bucket", observed=True).apply(lambda g: pd.Series(
        {"clips": len(g), "WER": wer(g)}), include_groups=False)
    L += ["## 5. By clip length and speaker", "", "| Length | Clips | WER |", "|---|---|---|"]
    L += [f"| {k} | {int(v.clips):,} | {v.WER:.1f} |" for k, v in by_len.iterrows()]
    spk = clips.groupby("speaker").apply(lambda g: pd.Series({"clips": len(g), "WER": wer(g)}),
                                         include_groups=False).sort_values("WER")
    spk.to_csv(f"{base}_speakers.csv")
    L += ["", f"Per-speaker WER: median {spk.WER.median():.1f}, best {spk.WER.min():.1f}, worst {spk.WER.max():.1f} "
              f"(spread {spk.WER.max() - spk.WER.min():.1f} points across {len(spk)} speakers).", ""]
    meta_cols = [c for c in AUTO_META if man is not None and c in man.columns]
    if meta_cols:  # IndicVoices speaker metadata, joined per clip by manifest row id
        mm = man[meta_cols].assign(id=man.index.astype(str))
        m = clips.merge(mm, on="id", how="left")
        for col in meta_cols:
            g = m.groupby(col).apply(lambda g: pd.Series({"speakers": g.speaker.nunique(), "clips": len(g),
                                                          "WER": wer(g)}), include_groups=False)
            g = g[g.speakers >= 2].sort_values("WER")
            if len(g) > 1:
                g.to_csv(f"{base}_by_{col}.csv")
                L += [f"**By {col}** (groups with 2+ speakers): " + "; ".join(
                    f"{k} {v.WER:.1f} ({int(v.speakers)} spk)" for k, v in g.iterrows()), ""]
    if args.meta:
        meta = pd.read_parquet(args.meta)
        m = clips.merge(meta, on="speaker", how="left")
        for col in [c for c in meta.columns if c != "speaker"]:
            g = m.groupby(col).apply(lambda g: pd.Series({"speakers": g.speaker.nunique(), "WER": wer(g)}),
                                     include_groups=False)
            L += [f"**By {col}:** " + "; ".join(f"{k}: {v.WER:.1f} ({int(v.speakers)} spk)" for k, v in g.iterrows()), ""]

    L += ["## 6. Most frequent substitutions", "", "| Reference | Output | Count | Marks only? |", "|---|---|---|---|"]
    for (a, b), c in subs.most_common(30):
        L.append(f"| {a} | {b} | {c} | {'yes' if strip_marks(a) == strip_marks(b) else ''} |")
    Path(f"{base}_analysis.md").write_text("\n".join(L), encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
