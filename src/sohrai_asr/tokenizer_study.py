"""How much does Whisper's tokenizer cost Santali? CPU only, no audio needed.

    python -m sohrai_asr.tokenizer_study --manifest inputs/manifest_v1.parquet [--compare bn=bengali.txt hi=hindi.txt]

Reports tokens per character and per second of speech for Ol Chiki as written, and for the
reversible Latin proxy (proxy.py), plus how many clips would not fit Whisper's 448-token decoder.
"""
from __future__ import annotations

import argparse
import json

import numpy as np
import pandas as pd

from .proxy import to_proxy


def get_encoder(model: str = "openai/whisper-small"):
    """Whisper's BPE: from transformers if it can reach the Hub, else from the openai-whisper package."""
    try:
        from transformers import WhisperTokenizer

        tok = WhisperTokenizer.from_pretrained(model)
        return lambda t: len(tok(t, add_special_tokens=False).input_ids)
    except Exception:
        import whisper.tokenizer as wt

        enc = wt.get_tokenizer(multilingual=True).encoding
        return lambda t: len(enc.encode(t))


def stats(texts, durations, n_tok) -> dict:
    tok = np.array([n_tok(" " + t) for t in texts])
    chars = np.array([len(t.replace(" ", "")) for t in texts])
    out = {"clips": len(texts), "tokens_per_char": tok.sum() / chars.sum(),
           "median_tokens": float(np.median(tok)), "p99_tokens": float(np.percentile(tok, 99)),
           "over_440_tokens": float((tok > 440).mean())}
    if durations is not None:
        out["tokens_per_second"] = tok.sum() / np.sum(durations)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--sample", type=int, default=20000)
    ap.add_argument("--compare", nargs="*", default=[], help="lang=file.txt (one sentence per line)")
    args = ap.parse_args()

    n_tok = get_encoder()
    man = pd.read_parquet(args.manifest)
    m = man[man.split == "train"].sample(min(args.sample, (man.split == "train").sum()), random_state=0)
    res = {"santali_olchiki": stats(m.text.tolist(), m.duration.to_numpy(), n_tok),
           "santali_latin_proxy": stats([to_proxy(t) for t in m.text], m.duration.to_numpy(), n_tok)}
    for spec in args.compare:
        lang, path = spec.split("=", 1)
        lines = [l.strip() for l in open(path, encoding="utf-8") if l.strip()][:args.sample]
        res[lang] = stats(lines, None, n_tok)
    a, b = res["santali_olchiki"], res["santali_latin_proxy"]
    res["proxy_token_reduction"] = a["tokens_per_char"] / b["tokens_per_char"]
    print(json.dumps(res, indent=2, default=float))
    print(f"\nOl Chiki costs {a['tokens_per_char']:.2f} Whisper tokens per character "
          f"({a.get('tokens_per_second', 0):.1f} per second of speech); the proxy costs "
          f"{b['tokens_per_char']:.2f} ({res['proxy_token_reduction']:.1f}x fewer).")


if __name__ == "__main__":
    main()
