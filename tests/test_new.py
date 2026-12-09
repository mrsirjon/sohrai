import json
import math

import numpy as np
import pandas as pd
import pytest

from sohrai_asr.analysis import analyse, spelling_candidates, strip_marks
from sohrai_asr.lm import KneserNey, choose
from sohrai_asr.proxy import from_proxy, to_proxy

OL = "ᱟᱹᱰᱤ ᱡᱟᱦᱟᱸ ᱥᱮᱨᱮᱧ ᱵᱷᱟᱜᱮ ᱐᱑᱒᱙ ᱾ ᱿"


@pytest.mark.parametrize("t", [OL, "", "ᱟ abc ᱵ # | || 12 #a", "ᱟᱹ##ᱵ", "x|y", "ᱮᱱᱮᱡ, ᱥᱮᱨᱮᱧ!", "ᱟ‌ᱵ"])
def test_proxy_roundtrip(t):
    assert from_proxy(to_proxy(t)) == t


def test_proxy_every_olchiki_char():
    for c in map(chr, range(0x1C50, 0x1C80)):
        assert from_proxy(to_proxy(c)) == c


def test_proxy_is_ascii_for_olchiki():
    assert to_proxy("ᱟᱹᱰᱤ ᱡᱟᱦᱟᱸ").isascii()


def test_kneser_ney_normalises():
    sents = ["ᱟ ᱵ ᱪ", "ᱟ ᱵ ᱫ", "ᱟ ᱮ ᱪ", "ᱮ ᱵ ᱪ"] * 3
    lm = KneserNey(3).fit(sents)
    ctx = ("ᱟ", "ᱵ")
    total = sum(lm._p(3, ctx + (w,)) for w in lm.vocab | {"</s>"} if w != "<s>")
    assert 0.9 < total <= 1.05
    assert lm.logprob("ᱟ ᱵ ᱪ") > lm.logprob("ᱪ ᱵ ᱟ")
    assert math.isfinite(lm.logprob("ᱡᱡᱡ unseen"))


def test_choose_prefers_lm_when_weighted():
    lm = KneserNey(3).fit(["ᱟ ᱵ ᱪ"] * 10)
    nb = pd.DataFrame({"id": ["1", "1"], "rank": [0, 1], "text": ["ᱟ ᱵ ᱫ", "ᱟ ᱵ ᱪ"], "am": [-0.10, -0.12],
                       "ntok": [10, 10]})
    nb["lm"] = [lm.logprob(t) for t in nb.text]
    nb["nwords"] = 3
    assert choose(nb, lm, 0.0, 0.0)["1"] == "ᱟ ᱵ ᱫ"
    assert choose(nb, lm, 1.0, 0.0)["1"] == "ᱟ ᱵ ᱪ"


def test_analysis_finds_mark_variants_and_spacing():
    p = pd.DataFrame({"id": ["a", "b", "c"], "speaker": ["s1", "s1", "s2"],
                      "reference": ["ᱟᱹᱰᱤ ᱵᱷᱟᱜᱮ", "ᱟᱹᱰᱤ ᱥᱮᱨᱮᱧ", "ᱮᱱᱮᱡ ᱥᱮᱨᱮᱧ"],
                      "prediction": ["ᱟᱰᱤᱹ ᱵᱷᱟᱜᱮ", "ᱟᱰᱤᱹ ᱥᱮᱨᱮᱧ", "ᱮᱱᱮᱡᱥᱮᱨᱮᱧ"], "duration": [2.0, 4.0, 7.0]})
    clips, subs, oov = analyse(p, {"ᱟᱹᱰᱤ", "ᱥᱮᱨᱮᱧ"})
    assert clips.loc[clips.id == "c", "spacing_only"].item()
    cand = spelling_candidates(subs, None, min_count=2)
    assert len(cand) == 1 and strip_marks(cand.ref_form[0]) == strip_marks(cand.hyp_form[0])
    assert oov[("oov", "words")] > 0


def test_bench_score_only(tmp_path):
    from sohrai_asr.bench import score

    pred = tmp_path / "predictions"
    pred.mkdir()
    ref = ["ᱟᱹᱰᱤ ᱵᱷᱟᱜᱮ ᱥᱮᱨᱮᱧ"] * 6
    for name, hyp in [("a", ref), ("b", ["ᱟᱹᱰᱤ ᱥᱮᱨᱮᱧ"] * 6)]:
        pd.DataFrame({"id": list("123456"), "speaker": ["x", "x", "y", "y", "z", "z"], "reference": ref,
                      "prediction": hyp, "duration": 1.0}).to_parquet(pred / f"{name}__test.parquet")
        (pred / f"{name}__test.json").write_text(json.dumps({"rtf": 0.1, "note": ""}))
    score(tmp_path, "a")
    s = pd.read_csv(tmp_path / "summary.csv")
    v = s[s.view == "norm+spelling-v1"].set_index("system").WER
    assert v["a"] == 0 and v["b"] > 30
    p = pd.read_csv(tmp_path / "paired_vs_a.csv")
    assert p.diff_b_minus_a.item() > 0
    assert (tmp_path / "summary_vs_a.md").read_text(encoding="utf-8").count("| b |") == 2


def test_field_builder(tmp_path):
    import soundfile as sf

    from sohrai_asr.field import build

    (tmp_path / "clips").mkdir()
    sf.write(tmp_path / "clips" / "ok.wav", np.zeros(16000 * 3, dtype=np.float32), 16000)
    sf.write(tmp_path / "clips" / "long.wav", np.zeros(8000 * 40, dtype=np.float32), 8000)
    pd.DataFrame({"file": ["ok.wav", "long.wav", "gone.wav"], "text": ["ᱟᱹᱰᱤ ᱵᱷᱟᱜᱮ"] * 3,
                  "speaker": ["p1", "p2", "p3"], "gender": ["f", "m", "f"]}).to_csv(tmp_path / "transcripts.csv", index=False)
    d, rep = build(tmp_path)
    assert rep["clips"] == 1 and rep["rejected"] == 2 and d.speaker.str.startswith("field_").all()
