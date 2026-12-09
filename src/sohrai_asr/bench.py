"""Benchmark every Santali ASR system on the same clips with the same scorer.

    # 1) smoke test: 20 clips per set, catches broken backends for a few cents
    python -m sohrai_asr.bench --config configs/bench.yaml --limit 20
    # 2) full run (resumable: finished system/set pairs are skipped)
    python -m sohrai_asr.bench --config configs/bench.yaml

Outputs in <work_dir>/bench/:
  summary.csv                    one row per system x set x view, with speaker-bootstrap intervals
  summary_vs_<anchor>.md         readable tables + each system paired against the anchor
  paired_vs_<anchor>.csv         each system minus the anchor, paired on identical clips
  predictions/*.parquet      per-clip outputs (contain gated IndicVoices text: keep private)

Contamination: our dev/test speakers were carved out of the official IndicVoices *train* split.
Systems trained on IndicVoices train (very likely AI4Bharat's) may have heard those exact clips,
which favours them on `test`/`dev`. The official valid split (`valid_seen`) is the fairer
IndicVoices comparison for them, and a field set recorded by us (`field`) is clean for everyone.
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import numpy as np
import pandas as pd

from .config import Config, hf_token
from .data import SR, fetch_audio, load_manifest, prepare_rasa, read_clip
from .metrics import paired_bootstrap, score_set
from .systems import build
from .text import norm_spelling, olchiki_share

CAVEATS = {
    "test": "our held-out speakers, but taken from IndicVoices train: external systems may have trained on them",
    "dev": "as test (used by us for checkpoint selection)",
    "valid_seen": "official IndicVoices valid: fair for external systems; its speakers are in OUR train",
    "rasa_test": "AI4Bharat Rasa studio speech, 2 voices; E7 trained on Rasa train",
    "field": "recorded by Sohr.ai, unseen by every system: the clean comparison",
}


def sample(d: pd.DataFrame, n: int | None, seed: int = 0) -> pd.DataFrame:
    """Deterministic subset spread across speakers (for smoke tests and cheap runs)."""
    if not n or len(d) <= n:
        return d
    d = d.sample(frac=1.0, random_state=seed)
    per = int(np.ceil(n / d.speaker.nunique()))
    return d.groupby("speaker", sort=False).head(per).head(n)


def load_sets(cfg: Config, names: list[str], token: str, limit: int | None) -> dict[str, pd.DataFrame]:
    man, rep, _, _ = load_manifest(cfg.manifest, cfg.data_report, cfg.expected_fingerprint_prefix)
    sets = {}
    iv = [s for s in names if s in ("test", "dev", "valid_seen")]
    if iv:
        # fetch whole evaluation splits even for --limit runs: the source files are downloaded either way,
        # and caching complete shards means the later full run downloads nothing again
        need = man[man.split.isin(iv)]
        print(f"Audio for {len(need):,} evaluation clips (cached shards are reused).")
        need = fetch_audio(need, rep, cfg.audio, token, cfg.prep_workers)
        for s in iv:
            sets[s] = sample(need[need.split == s], limit)
    if "rasa_test" in names:
        _, rasa_test, _ = prepare_rasa(man, cfg.audio, token, cfg.rasa_repo, cfg.rasa_dir)
        sets["rasa_test"] = sample(rasa_test, limit)
    for s in names:
        if s.startswith("field"):
            path = s.split(":", 1)[1] if ":" in s else "field/field_manifest.parquet"
            sets["field"] = sample(pd.read_parquet(path), limit)
    return sets


def waves_of(d: pd.DataFrame) -> list[np.ndarray]:
    if "path" in d:  # field set: one wav file per clip
        import soundfile as sf
        import soxr

        out = []
        for p in d.path:
            w, sr = sf.read(p, dtype="float32", always_2d=True)
            w = w.mean(1)
            out.append(soxr.resample(w, sr, SR) if sr != SR else w)
        return out
    return [read_clip(a, b, c) for a, b, c in zip(d.shard, d.offset, d.length)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--system", action="append", help="override the config's systems list")
    ap.add_argument("--sets", default=None, help="comma list; default from config")
    ap.add_argument("--limit", type=int, default=None, help="clips per set (smoke test / cheap run)")
    ap.add_argument("--anchor", default=None, help="system name every other system is paired against")
    ap.add_argument("--score-only", action="store_true", help="re-score saved predictions, no GPU")
    ap.add_argument("--prefetch", action="store_true", help="download + verify ALL manifest audio once, then exit")
    args = ap.parse_args()

    cfg = Config.load(args.config)
    token = hf_token()
    if args.prefetch:  # one download serves training (E8) and every benchmark stage
        man, rep, _, _ = load_manifest(cfg.manifest, cfg.data_report, cfg.expected_fingerprint_prefix)
        fetch_audio(man, rep, cfg.audio, token, cfg.prep_workers)
        print("All audio cached in", cfg.audio)
        return
    specs = args.system or cfg.extra.get("systems", [])
    names = (args.sets or ",".join(cfg.extra.get("sets", ["test", "valid_seen"]))).split(",")
    tag = f"limit{args.limit}" if args.limit else "full"
    out = cfg.work / "bench" / tag
    (out / "predictions").mkdir(parents=True, exist_ok=True)
    budget = float(cfg.extra.get("budget_usd", 0) or 0)
    t_start = time.time()

    sets = {} if args.score_only else load_sets(cfg, names, token, args.limit)
    errors = {}
    for spec in ([] if args.score_only else specs):
        sysm = build(spec)
        todo = [s for s in sets if not (out / "predictions" / f"{sysm.name}__{s}.parquet").exists()]
        if not todo:
            print(f"{sysm.name}: all sets done, skipping")
            continue
        try:
            t0 = time.time()
            sysm.load(token)
            print(f"{sysm.name}: loaded in {time.time() - t0:.0f}s")
        except Exception as exc:  # one broken backend must not stop the others
            errors[sysm.name] = f"load: {exc!r}"[:500]
            print(f"!! {sysm.name} failed to load: {exc!r}"[:500])
            continue
        for s in todo:
            d = sets[s]
            if budget and cfg.price_per_hour:
                spent = (time.time() - t_start) / 3600 * cfg.price_per_hour
                if spent > budget:
                    print(f"Budget guard: ${spent:.2f} spent > ${budget}. Stopping; rerun resumes here.")
                    break
            waves = waves_of(d)
            try:
                t0 = time.time()
                hyp = sysm.transcribe(waves)
                secs = time.time() - t0
            except Exception as exc:
                errors[f"{sysm.name}/{s}"] = f"run: {exc!r}"[:500]
                print(f"!! {sysm.name} on {s} failed: {exc!r}"[:500])
                continue
            audio_s = sum(len(w) for w in waves) / SR
            pd.DataFrame({"id": d.index.astype(str), "speaker": d.speaker.values, "reference": d.text.values,
                          "prediction": hyp, "duration": [len(w) / SR for w in waves]}).to_parquet(
                out / "predictions" / f"{sysm.name}__{s}.parquet")
            meta = {"system": sysm.name, "spec": spec, "set": s, "clips": len(d), "audio_hours": audio_s / 3600,
                    "seconds": secs, "rtf": secs / audio_s, "note": sysm.note}
            (out / "predictions" / f"{sysm.name}__{s}.json").write_text(json.dumps(meta, indent=2))
            print(f"{sysm.name} {s}: {len(d):,} clips, RTF {secs / audio_s:.3f}")
        del sysm
        try:
            import torch

            torch.cuda.empty_cache()
        except Exception:
            pass
    if errors:
        (out / "errors.json").write_text(json.dumps(errors, indent=2))

    score(out, args.anchor or cfg.extra.get("anchor"))


def score(out: Path, anchor: str | None):
    rows, preds = [], {}
    for f in sorted((out / "predictions").glob("*.parquet")):
        name, s = f.stem.split("__")
        p = pd.read_parquet(f)
        meta = json.loads(f.with_suffix(".json").read_text())
        preds[(name, s)] = p
        for r in score_set(s, p.reference.tolist(), p.prediction.fillna("").tolist(), p.speaker.tolist()):
            rows.append(dict(r, system=name, rtf=meta["rtf"],
                             olchiki_output=float(np.mean([olchiki_share(h) for h in p.prediction.fillna("")])),
                             empty_output=float((p.prediction.fillna("").str.strip() == "").mean()),
                             note=meta.get("note", "")))
    if not rows:
        print("No predictions yet.")
        return
    res = pd.DataFrame(rows)
    res.to_csv(out / "summary.csv", index=False)

    paired = []
    if anchor:
        for (name, s), p in preds.items():
            if name == anchor or (anchor, s) not in preds:
                continue
            a = preds[(anchor, s)].set_index("id")
            b = p.set_index("id").reindex(a.index)
            ok = b.prediction.notna()
            paired.append(dict(paired_bootstrap(s, a.reference[ok], a.prediction[ok].fillna(""),
                                                b.prediction[ok].fillna(""), a.speaker[ok]),
                               system=name, anchor=anchor))
        if paired:
            pd.DataFrame(paired).to_csv(out / f"paired_vs_{anchor}.csv", index=False)

    main_view = res[res.view == "norm+spelling-v1"]
    lines = ["# Santali ASR benchmark", "",
             "WER/CER (%) on the `norm+spelling-v1` view; 95 % speaker-bootstrap interval for WER. "
             "`Ol Chiki out` = share of output letters in Ol Chiki (a system writing another script scores badly "
             "for that reason alone). RTF = GPU seconds per second of audio (lower is faster).", ""]
    for s, g in main_view.groupby("set"):
        lines += [f"## `{s}` ({int(g.clips.max()):,} clips, {int(g.speakers.max())} speakers)", "",
                  f"_{CAVEATS.get(s, '')}_", "",
                  "| System | WER [95 % CI] | CER | Ol Chiki out | Empty | RTF |", "|---|---|---|---|---|---|"]
        for r in g.sort_values("WER").itertuples():
            lines.append(f"| {r.system} | {r.WER:.1f} [{r.WER_lo:.1f}, {r.WER_hi:.1f}] | {r.CER:.1f} | "
                         f"{100 * r.olchiki_output:.0f} % | {100 * r.empty_output:.1f} % | {r.rtf:.3f} |")
        lines.append("")
    if paired:
        lines += [f"## Paired against `{anchor}` (same clips; negative = better than {anchor})", "",
                  "| System | Set | Δ WER | 95 % paired interval |", "|---|---|---|---|"]
        for r in sorted(paired, key=lambda r: (r["set"], r["system"])):
            lines.append(f"| {r['system']} | {r['set']} | {r['diff_b_minus_a']:+.2f} | "
                         f"[{r['diff_lo']:+.2f}, {r['diff_hi']:+.2f}] |")
    (out / f"summary_vs_{anchor or 'none'}.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
