"""Word n-gram language model + N-best rescoring for Whisper.

Step 1 (GPU): keep the 8 best beam hypotheses per clip.
    python -m sohrai_asr.lm nbest --config configs/bench.yaml --model large-v3=mrsirjon/... --sets dev,test
Step 2 (CPU, seconds): train the LM on training transcripts only, tune weights on dev, apply to test.
    python -m sohrai_asr.lm rescore --config configs/bench.yaml --name large-v3 [--extra-text santali_wiki.txt]

Leakage: the LM sees only train transcripts (+ optional outside text). IndicVoices reuses prompts
across speakers, so some test sentences also occur in train text, which flatters any LM. We report
how many, and give the result separately on test clips whose sentence never occurs in the LM text.
"""
from __future__ import annotations

import argparse
import itertools
import json
import math
from collections import Counter, defaultdict

import numpy as np
import pandas as pd

from .text import norm_spelling

BOS, EOS = "<s>", "</s>"


class KneserNey:
    """Interpolated Kneser-Ney word n-gram model (order 3 by default), pure Python."""

    def __init__(self, order: int = 3, d: float = 0.75):
        self.n, self.d = order, d

    def fit(self, sentences):
        n = self.n
        self.counts = [Counter() for _ in range(n + 1)]   # counts[k][ngram of length k]
        for s in sentences:
            w = [BOS] * (n - 1) + s.split() + [EOS]
            for k in range(1, n + 1):
                for i in range(len(w) - k + 1):
                    self.counts[k][tuple(w[i:i + k])] += 1
        # continuation counts for lower orders
        self.cont = [Counter() for _ in range(n + 1)]
        for k in range(2, n + 1):
            for g in self.counts[k]:
                self.cont[k - 1][g[1:]] += 1
        self.ctx_total = [Counter() for _ in range(n + 1)]
        self.ctx_types = [Counter() for _ in range(n + 1)]
        for k in range(1, n + 1):
            src = self.counts[k] if k == n else self.cont[k]
            for g, c in src.items():
                self.ctx_total[k][g[:-1]] += c
                self.ctx_types[k][g[:-1]] += 1
        self.vocab = {g[0] for g in self.counts[1]}
        self.n_bigram_types = max(1, len(self.counts[2])) if n >= 2 else 1
        return self

    def _p(self, k, g):
        if k == 1:
            uni = self.cont[1][g] if self.n > 1 else self.counts[1][g]
            total = self.n_bigram_types if self.n > 1 else sum(self.counts[1].values())
            return (uni + 0.5) / (total + 0.5 * (len(self.vocab) + 1))  # small floor for unseen words
        src = self.counts[k] if k == self.n else self.cont[k]
        ctx = g[:-1]
        tot = self.ctx_total[k][ctx]
        lower = self._p(k - 1, g[1:])
        if tot == 0:
            return lower
        return max(src[g] - self.d, 0) / tot + self.d * self.ctx_types[k][ctx] / tot * lower

    def logprob(self, sentence: str) -> float:
        w = [BOS] * (self.n - 1) + sentence.split() + [EOS]
        return sum(math.log(self._p(self.n, tuple(w[i - self.n + 1:i + 1]))) for i in range(self.n - 1, len(w)))


def wer_counts(ref, hyp):
    import jiwer

    r = norm_spelling(ref)
    if not r:
        return 0, 0
    o = jiwer.process_words(r, norm_spelling(hyp) or "")
    return o.substitutions + o.deletions + o.insertions, len(r.split())


def choose(nb: pd.DataFrame, lm: KneserNey, alpha: float, beta: float) -> pd.Series:
    """nb rows: id, rank, text, am (length-normalised log-prob), ntok. Returns the chosen text per id."""
    s = nb.am * nb.ntok + alpha * nb.lm + beta * nb.nwords
    return nb.assign(score=s).sort_values(["id", "score"], ascending=[True, False]).groupby("id").text.first()


def cmd_nbest(args):
    from .bench import load_sets, waves_of
    from .config import Config, hf_token
    from .systems import Whisper

    cfg = Config.load(args.config)
    token = hf_token()
    name, path = args.model.split("=", 1)
    sets = load_sets(cfg, args.sets.split(","), token, args.limit)
    m = Whisper(name, path, beams=args.n)
    m.load(token)
    out = cfg.work / "lm"
    out.mkdir(parents=True, exist_ok=True)
    for s, d in sets.items():
        f = out / f"nbest_{name}_{s}.parquet"
        if f.exists():
            continue
        hyps = m.nbest(waves_of(d), n=args.n)
        rows = [dict(id=str(i), speaker=spk, reference=ref, rank=k, text=t, am=a, ntok=n)
                for i, spk, ref, hs in zip(d.index, d.speaker, d.text, hyps) for k, (t, a, n) in enumerate(hs)]
        pd.DataFrame(rows).to_parquet(f)
        print(f"{s}: saved {len(rows):,} hypotheses")


def cmd_rescore(args):
    from .config import Config
    from .metrics import paired_bootstrap

    cfg = Config.load(args.config)
    man = pd.read_parquet(cfg.manifest)
    text = [norm_spelling(t) for t in man.loc[man.split == "train", "text"]]
    if args.extra_text:
        text += [norm_spelling(l) for l in open(args.extra_text, encoding="utf-8") if l.strip()]
    lm = KneserNey(args.order).fit(text)
    lm_sents = set(text)
    d = cfg.work / "lm"
    nb = {s: pd.read_parquet(d / f"nbest_{args.name}_{s}.parquet") for s in ("dev", "test")}
    for s, x in nb.items():
        x["text"] = x.text.fillna("")
        x["lm"] = [lm.logprob(norm_spelling(t)) for t in x.text]
        x["nwords"] = x.text.str.split().str.len().fillna(0)
        x["err"], x["nref"] = zip(*[wer_counts(r, h) for r, h in zip(x.reference, x.text)])  # once per hypothesis

    def corpus(x, chosen):
        pick = x.set_index(["id", "text"])[["err", "nref"]]
        pick = pick[~pick.index.duplicated()].loc[list(chosen.items())]
        return 100 * pick.err.sum() / pick.nref.sum()

    grid = []
    for a, b in itertools.product(np.arange(0, 1.01, 0.1), np.arange(-1, 3.01, 0.5)):
        grid.append((corpus(nb["dev"], choose(nb["dev"], lm, a, b)), a, b))
    best_dev, alpha, beta = min(grid)
    base_dev = corpus(nb["dev"], choose(nb["dev"], lm, 0, 0))

    t = nb["test"]
    refs = t.groupby("id").reference.first()
    spk = t.groupby("id").speaker.first()
    greedy = t[t["rank"] == 0].set_index("id").text.reindex(refs.index)
    resc = choose(t, lm, alpha, beta).reindex(refs.index)
    pb = paired_bootstrap("test", refs, greedy, resc, spk)
    seen = refs.map(lambda r: norm_spelling(r) in lm_sents)
    pb_unseen = paired_bootstrap("test_unseen_sentences", refs[~seen], greedy[~seen], resc[~seen], spk[~seen])
    res = {"name": args.name, "order": args.order, "lm_sentences": len(text), "alpha": alpha, "beta": beta,
           "dev_wer_top1": base_dev, "dev_wer_rescored": best_dev,
           "test_sentences_also_in_lm_text": float(seen.mean()),
           "test": pb, "test_unseen_sentences": pb_unseen}
    (d / f"rescore_{args.name}.json").write_text(json.dumps(res, indent=2, default=float))
    print(json.dumps(res, indent=2, default=float))


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(required=True)
    a = sub.add_parser("nbest")
    a.add_argument("--config", required=True)
    a.add_argument("--model", required=True, help="name=path")
    a.add_argument("--sets", default="dev,test")
    a.add_argument("--n", type=int, default=8)
    a.add_argument("--limit", type=int, default=None)
    a.set_defaults(fn=cmd_nbest)
    b = sub.add_parser("rescore")
    b.add_argument("--config", required=True)
    b.add_argument("--name", required=True)
    b.add_argument("--order", type=int, default=3)
    b.add_argument("--extra-text", default=None, help="extra Santali text, one sentence per line")
    b.set_defaults(fn=cmd_rescore)
    args = ap.parse_args()
    args.fn(args)


if __name__ == "__main__":
    main()
