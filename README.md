# Santali speech recognition with Whisper

Fine-tuning OpenAI Whisper to transcribe **Santali** (ISO 639-3 `sat`) in **Ol Chiki** script, with a reproducible
benchmark of every public Santali speech recognition system.

[![Models on Hugging Face](https://img.shields.io/badge/%F0%9F%A4%97%20models-sohrai--whisper-blue)](https://huggingface.co/mrsirjon)
![Language: Santali](https://img.shields.io/badge/language-Santali%20(sat)-informational)
![Script: Ol Chiki](https://img.shields.io/badge/script-Ol%20Chiki-informational)
![Licence: MIT](https://img.shields.io/badge/code-MIT-green)
![Tests](https://img.shields.io/badge/tests-22%20passing-brightgreen)

**Models:** [sohrai-whisper-large-v3-sat-v1](https://huggingface.co/mrsirjon/sohrai-whisper-large-v3-sat-v1) (best, 27.8 % WER) ·
[sohrai-whisper-small-sat-v3](https://huggingface.co/mrsirjon/sohrai-whisper-small-sat-v3) (fast, 30.6 % WER)

Santali has about 7 million speakers across India, Bangladesh and Nepal, but very little speech technology.
Whisper has no Santali language token and its tokenizer has never seen Ol Chiki, so the model has to learn the
script and the language through fine-tuning. This repo holds the training and evaluation code behind the
speech-recognition part of [Sohr.ai](https://sohr.ai), an open Santali language-technology project. Most of the
effort went into **the evaluation**: frozen, fingerprinted data splits; verification that train and test share no
speakers or sentences; confidence intervals that resample speakers rather than clips; and paired comparisons with
other systems on identical clips.

## At a glance

![Santali ASR benchmark: WER with 95 % intervals for five systems on the test and valid_seen sets](docs/figures/benchmark_full.png)

- **Best model:** Whisper large-v3, **27.8 % WER** on 30 speakers never seen in training.
- **Against six other systems:** statistically tied with Bodhan Indic-Transcribe, clearly ahead of Shruti, and
  2–5 WER behind IndicConformer and SraVaani, whose lead is largest on conversational speech.
- **Tokenizer finding:** Whisper spends about 3 tokens on every Ol Chiki character. A reversible Latin proxy cuts
  that 5.7 times, and in a controlled experiment (E8) the proxy model is significantly better on unseen speakers (test WER 31.8 % vs 32.4 %) while training about 18 % faster per step.

## Project status

> **Update, Dec 2026:** the large-model, CTC and conversational-speech experiments are complete. Their results will be released with the paper, which is in preparation.

| Stage | Status |
|---|---|
| Data pipeline, frozen splits, leakage checks | ✅ done |
| Whisper small (v2, v3) and large-v3 fine-tuning | ✅ done |
| 7-system benchmark with speaker-bootstrap intervals | ✅ done (Dec 2026) |
| Error analysis and clip-level comparison with other systems | ✅ done |
| E8: Latin-proxy labels vs native Ol Chiki | ✅ proxy better on unseen speakers: test WER 31.8 vs 32.4 (paired Δ −0.55, 95 % CI [−0.94, −0.13]) |
| E9: freezing the lowest encoder layers | ✅ no effect: test Δ −0.03 [−0.21, +0.14] vs full fine-tuning |
| Beam search + n-gram LM rescoring | ✅ no gain: tuning on dev set the LM weight to 0 (test 26.6 → 26.6 on 2,000 clips) |
| Character-level CTC model (w2v-BERT 2.0) | ✅ done, results with the paper |
| Large-v3 with proxy labels | ✅ done, results with the paper |
| Conversational-speech evaluation (out-of-domain benchmark) | ✅ done, results with the paper |
| Field test set recorded by native speakers, unseen by every system | ⏳ in preparation |
| Paper | ⏳ in preparation (2027) |

## How it works

```mermaid
flowchart LR
    A[IndicVoices Santali<br/>312 h, 803 speakers] --> B[Clean and normalise Ol Chiki<br/>frozen manifest, speaker-disjoint splits]
    B --> C{Label script}
    C -->|native| D[Ol Chiki labels]
    C -->|E8| E[Reversible Latin proxy<br/>5.7x fewer tokens]
    D --> F[Fine-tune Whisper<br/>small / large-v3]
    E --> F
    F --> G[Decode<br/>proxy mapped back to Ol Chiki]
    G --> H[Score: WER / CER<br/>speaker bootstrap, paired tests]
    I[IndicConformer, SraVaani,<br/>Bodhan, Shruti, MMS] --> H
    H --> J[Error analysis<br/>style, region, unseen words]
```

## Results

Word error rate (WER, %) on the `norm+spelling-v1` view, with 95 % speaker-bootstrap intervals.
**`test` is the main result: 6,460 clips from 30 speakers who never appear in training.**

| Model | Training data | `test` WER | `test` CER | `dev` WER | `rasa_test` WER |
|---|---|---|---|---|---|
| Whisper small (E5, "v2") | IndicVoices 312 h + IndicTTS 16 h | 30.9 [27.9, 34.1] | 10.3 | 31.4 | 38.2 |
| Whisper small (E7, "v3") | v2 + Rasa 44 h, 1 epoch | 30.6 [27.6, 33.9] | 10.2 | 31.2 | 29.0 |
| **Whisper large-v3 (E6)** | IndicVoices 312 h | **27.8 [25.2, 30.5]** | **8.8** | **28.6** | — |

**Does adding studio speech help? (E7 vs E5, paired on the same clips)**

| Set | WER v2 | WER v3 | v3 − v2 | 95 % paired interval |
|---|---|---|---|---|
| `test` (unseen speakers) | 30.89 | 30.59 | −0.30 | [−0.49, −0.12] |
| `dev` | 31.38 | 31.22 | −0.16 | [−0.34, +0.03] |
| `valid_seen` | 33.20 | 32.80 | −0.40 | [−0.72, −0.09] |
| `rasa_test` | 38.16 | 28.96 | −9.20 | [−10.62, −7.73] |

What this shows:
- Adding 44 h of clean studio speech from 2 voices gives a **small but reliable** gain on unseen conversational
  speakers (−0.3 WER; the whole interval is below zero). The large `rasa_test` gain is in-domain: those two voices
  were in v3's training data, so it is not evidence of generalisation.
- Model size helps more than this extra data: large-v3 is about 3 WER points better than small on the same data.
  It costs about 9 GPU-hours on an H100, against 1.5 h on an RTX 4090 for E7.
- Earlier, on a 46-clip pilot set (`E0_test`), the first Santali Whisper model scored 73.8 % WER. The v2 recipe
  brought that to 34.4 % on the same clips (`results/e5_small_v2/final_results.csv`).

All result files are in [`results/`](results/). Per-clip predictions are not included because they contain
IndicVoices transcripts, which are released under gated terms.

## Data and leakage control

| Split | Clips | Speakers | Hours | Role |
|---|---|---|---|---|
| train | 187,817 | 803 | 311.6 | training |
| dev | 6,399 | 30 | 10.9 | checkpoint selection |
| test | 6,460 | 30 | 11.0 | **held-out speakers, reported** |
| valid_seen | 2,304 | 289 | 3.6 | official IndicVoices valid set (speakers also in train) |

- **Source:** [`ai4bharat/IndicVoices`](https://huggingface.co/datasets/ai4bharat/IndicVoices) (Santali config),
  pinned to revision `c96f9088`. The manifest is frozen, and every run re-checks its SHA-256 fingerprint
  (`7d897a1d…`) before training.
- **Filters:** 0.5–30 s clips, at least 95 % Ol Chiki characters in the transcript, at most 440 label tokens,
  annotation tags removed, exact in-split duplicates dropped ([`results/data_report.json`](results/data_report.json)).
- **Leak checks, all zero:** no speaker is shared between train, dev and test, and no dev/test/valid_seen utterance
  is repeated by the same speaker in train. For Rasa, any sentence that equals or shares a **6-word sequence** with
  an evaluation sentence is dropped. Rasa's own test split is never used for training.
- **Audio verification:** every clip fetched from the Hub must match the manifest's hashed speaker ID, and its
  duration must agree to within 0.1 s. A mismatch stops the run instead of training on misaligned audio.

## Scoring

Three views, so that a formatting difference is never counted as a recognition error:
`raw` (Unicode NFC, collapsed spaces), `norm` (no punctuation or zero-width characters), and `norm+spelling-v1`
(12 word-level rules for common Ol Chiki spelling variants, e.g. ᱟᱰᱤ → ᱟᱹᱰᱤ). WER is pooled over the corpus.
Intervals come from 2,000 bootstrap resamples of **speakers**, because clips from one speaker are correlated.
Model comparisons use a paired bootstrap on identical clips (`src/sohrai_asr/metrics.py`).

## Training recipe (E7)

Continue from v2 with a learning rate of 5e-6 (half the original), 300 warmup steps, effective batch 64 (16 × 4
accumulation), 1 epoch, bf16, and SpecAugment time masking at 5 %. Dev WER is checked every 1,000 steps on a fixed
1,000-clip subset, and the best checkpoint is kept. Audio is stored as 16-bit shards that are memory-mapped, and
log-mel features are computed in the data-loader workers. RAM use stays flat for about 360 h of speech, and an
RTX 4090 sustains about 50 clips/s.

## Benchmark and new experiments (December 2026)

### Finding: Whisper's tokenizer has no Ol Chiki at all

![Whisper tokens per character: English 0.2, Hindi 1.4, Bengali 2.3, Ol Chiki 2.99, Ol Chiki via Latin proxy 0.52](docs/figures/tokens_per_char.png)

Whisper's byte-level BPE contains **no merges for Ol Chiki**: every character costs exactly 3 tokens (its 3 UTF-8
bytes), against about 2.3 for Bengali, 1.4 for Hindi and 0.2 for English on sample sentences. Consequences:
- 15,176 IndicVoices clips (6.7 % of the rows read) had transcripts longer than the 440-token label limit
  and had to be dropped (`results/data_report.json`, `too_many_label_tokens`).
- Every output word takes many decoding steps, which slows inference and gives more chances to go wrong.

**E8** tests a fix that needs no tokenizer surgery: a reversible one-to-one map from Ol Chiki to ASCII
([`proxy.py`](src/sohrai_asr/proxy.py)), so Whisper's existing merges apply. On the 24 words of the spelling rules
it needs 5.1x fewer tokens (352 → 69); on 20,000 real training transcripts, **5.7x fewer** (2.99 → 0.52 tokens per character; median 114 → 20 tokens per clip, [`results/tokenizer_study.json`](results/tokenizer_study.json)). `from_proxy(to_proxy(t)) == t` holds for every input (tested).
Models are trained on proxy text and their outputs are mapped back, so all scoring stays on Ol Chiki.
E8a (native labels) and E8b (proxy labels) use the same source data, seed and recipe; only the label script differs. The 15,176 long clips were already removed when the manifest was built, so both runs train on almost the same clips (E8a drops 484 more at the 440-token limit, E8b none). In training, the proxy cut label tokens 5.0x on 2,000 clips (349,771 → 69,740) and made each step about 18 % faster. Recovering the long clips (filtering the manifest by proxy length) is a separate experiment.

**E8 result (dev set, Whisper small, training finished):** the proxy run was ahead at 4 of 5 checkpoints and reached a best dev WER of **32.9 %** (step 5,000) against **33.6 %** for native labels (best at the final step, 5,856), with each training step about 18 % faster. The native run was still improving at the end, so part of the 0.7-point gap may be speed rather than a better final model. 

**E8 test result (6,460 clips, 30 unseen speakers):** proxy **31.8 %** WER vs native **32.4 %**; the paired difference is −0.55 points with a 95 % interval of [−0.94, −0.13], so the gain is small but real on new speakers. On `valid_seen` (speakers seen in training) the two are tied (−0.02, [−0.68, +0.62]). One seed; a second seed and a longer native run would make this firmer.

**E9 (freeze the 2 lowest encoder layers, otherwise the E8a recipe):** no measurable effect: test 32.3 % vs 32.4 % (Δ −0.03, [−0.21, +0.14]), `valid_seen` +0.27 [−0.05, +0.56]. Full fine-tuning is not overfitting in a way that freezing fixes. Full table: [`results/benchmark/benchmark_e8_e9.md`](results/benchmark/benchmark_e8_e9.md).

**LM rescoring (large-v3, 8-best, Kneser-Ney word trigram on 187,817 sentences):** no improvement. Tuning the LM weight on 2,000 dev clips picked weight 0, so the rescored output equals the beam top-1 (dev 28.8 %, test 26.6 % on 2,000 clips; also 26.7 % on test sentences absent from the LM text). Whisper's 8-best lists differ very little and its decoder is already a strong language model, so a small word trigram adds nothing. LM fusion is more promising with a CTC model, which has no internal language model.


![E8 dev WER during training: native Ol Chiki vs Latin proxy](docs/figures/e8_dev_curve.png)
`python -m sohrai_asr.tokenizer_study --manifest inputs/manifest_v1.parquet` measures this on the full corpus.

### Where the large-v3 model fails (E6, from saved predictions)

[`results/analysis_e6_large_v3/`](results/analysis_e6_large_v3/). WER on the `norm+spelling-v1` view:

| | Read | Extempore | Conversation |
|---|---|---|---|
| test (30 speakers) | 21.7 | 26.3 | 38.0 |
| valid_seen (289 speakers) | 22.4 | 26.7 | 35.5 |

- **Conversational speech is the main weakness** in both sets (about 14-16 points worse than read speech).
- **West Bengal speakers are recognised worse than Jharkhand speakers** in both sets (30.7 vs 23.3 on test,
  30.9 vs 27.4 on valid_seen).
- The gender gap on test (female 23.5, male 30.1) **disappears on valid_seen** (30.5 vs 29.6, 289 speakers), so it
  reflects which 30 speakers are in test rather than a model bias. Small-sample subgroup results need this check.
- Words never seen in training transcripts are 2.6 % of test words but are wrong 81.8 % of the time (21.7 % for
  known words): more Santali text (an LM, a lexicon) should help.
- 6.9 % of substitutions differ only by ᱹ/ᱸ marks, plus frequent ᱳ/ᱚ variants: candidates for spelling-v2,
  to be confirmed by native speakers. Hallucination loops are rare (25 clips, 1.1 % of errors).

### Benchmark against other Santali systems

[`bench.py`](src/sohrai_asr/bench.py) runs our models and every public system with a Santali mode through one
scorer: AI4Bharat IndicConformer 600M, IISc SraVaani-1.0, Bodhan AI / AI4Bharat Indic-Transcribe, Meta MMS-1B-all
and Udgam Labs Shruti Santali. It reports WER/CER with speaker-bootstrap intervals, paired differences against our
best model, real-time factor, and how much of each system's output is actually in Ol Chiki.

**Full sets** (chart at the top; [`results/benchmark/benchmark_full.md`](results/benchmark/benchmark_full.md)):

| System | `test` WER [95 % CI] | `valid_seen` WER [95 % CI] | RTF |
|---|---|---|---|
| IndicConformer 600M (RNNT) | **22.8** [21.1, 24.6] | **28.0** [26.5, 29.5] | 0.144 |
| SraVaani-1.0 | 25.4 [23.0, 27.9] | 30.3 [28.7, 32.0] | 0.007 |
| **Whisper large-v3 (ours, E6)** | 27.8 [25.2, 30.5] | 29.9 [28.3, 31.6] | 0.105 |
| Whisper small v3 (ours, E7) | 30.6 [27.6, 33.9] | 32.8 [30.9, 34.6] | 0.014 |
| Whisper small v2 (ours, E5) | 30.9 [27.9, 34.1] | 33.2 [31.4, 35.1] | 0.015 |

![All seven Santali ASR systems on a shared subset](docs/figures/benchmark_7systems.png)

**All seven systems on a shared subset** (500 `test` / 451 `valid_seen` clips;
[`results/benchmark/benchmark_7systems.md`](results/benchmark/benchmark_7systems.md)). Δ = paired difference
against our large-v3; * = the 95 % paired interval excludes zero.

| System | `test` WER | `valid_seen` WER | Δ test / valid |
|---|---|---|---|
| IndicConformer 600M | 22.9 | 25.4 | −3.5* / −2.6* |
| SraVaani-1.0 | 24.4 | 26.7 | −2.0* / −1.3* |
| Bodhan Indic-Transcribe | 25.5 | 27.3 | −0.9 / −0.8 (tied) |
| Whisper large-v3 (ours) | 26.4 | 28.1 | — |
| Whisper small v3 (ours) | 29.4 | 29.8 | +3.0* / +1.7* |
| Whisper small v2 (ours) | 29.7 | 30.2 | +3.3* / +2.1* |
| Shruti | 31.2 | 38.5 | +4.8* / +10.5* |

**Contamination, stated up front:** our dev/test speakers were carved out of the official IndicVoices *train*
split. Systems trained on IndicVoices may have heard those clips, which favours them on `test`. The official valid
split (`valid_seen`) is fairer for them (its speakers are in our training data instead), and the **field set**
([protocol](docs/FIELD_RECORDING_PROTOCOL.md)) is unseen by every system.

![WER by speaking style: the gap to IndicConformer grows on conversational speech](docs/figures/wer_by_style.png)

**Where the other systems win, and why** ([`scripts/compare_systems.py`](scripts/compare_systems.py),
[`results/benchmark/compare_systems.md`](results/benchmark/compare_systems.md)):
- The gap to IndicConformer grows from 3.4 WER on read speech to **8.2 on conversational speech**.
- Most words they get right and we miss are short particles and backchannel fillers; Whisper was pre-trained to
  omit fillers, while IndicVoices transcribes them.
- IndicConformer recalls 30.1 % of words unseen in our training text on `test` (ours: 18.3 %), but only 13.8 % on
  `valid_seen` (ours: 13.4 %): consistent with it having trained on our test speakers.
- We are better on very short clips (< 3 s on `valid_seen`: −6.8 WER vs SraVaani, −3.6 vs Bodhan).
- Picking the better of ours and IndicConformer per clip would give 20.3 WER on `test`: the systems make
  different errors, so system combination has room to help.

### Other tools

| Module | What it answers |
|---|---|
| `analysis.py` | Where errors come from: S/D/I, hallucination loops, word-boundary-only errors, ᱹ/ᱸ mark confusions (mined on dev as spelling-v2 candidates), unseen words, length, speaker spread |
| `lm.py` | Does a Kneser-Ney word trigram LM help? N-best rescoring tuned on dev, reported on test and on test sentences absent from the LM text |
| `cpu_speed.py` | Which model can a CPU server run in real time (faster-whisper int8)? |
| `field.py` | Builds and validates the field test set from Workroom recordings |
| `space/` | Hugging Face Space demo (Gradio) |

### Running it on Vast.ai

`scripts/overnight.sh` runs everything on one RTX 4090, most important first: setup and tests, the full benchmark,
the Bodhan/Shruti subset, LM rescoring, E8 and E9, then packs the results. Every stage is resumable and pushes its
results to a private Hugging Face dataset repo; `scripts/guard.sh` stops the instance when the run ends.

```bash
export HF_TOKEN=... PRICE=0.47            # optional: NTFY=<private topic> for phone notifications
setsid nohup bash scripts/overnight.sh > overnight.log 2>&1 < /dev/null &
setsid nohup bash scripts/guard.sh    > guard.log    2>&1 < /dev/null &   # needs `vastai set api-key`
```

Lessons from the first run, now built in: some images have no `python` command (a shim is added); large-v3 needs
`WHISPER_BATCH=8` on a 24 GB GPU; `setsid` keeps the run alive if the Jupyter kernel dies; LM n-best decoding is
limited to `LM_LIMIT=2000` clips per set.

## Usage

```bash
pip install -e ".[test]"
export HF_TOKEN=...            # read access; accept the IndicVoices and Rasa terms on huggingface.co first
# inputs/manifest_v1.parquet + inputs/data_report.json: the frozen manifest from the preprocessing step

python -m sohrai_asr.train --config configs/e7_small_v3_rasa.yaml --speed-test   # ~10 min: time and cost estimate
python -m sohrai_asr.train --config configs/e7_small_v3_rasa.yaml                # full run, resumable
python -m sohrai_asr.evaluate --config configs/e7_small_v3_rasa.yaml \
    --model v2=<v2 checkpoint> --model v3=runs/sohrai/best_model
pytest                                                                           # text and metric unit tests
```

Fetching the IndicVoices audio takes about 36 GB of disk and roughly an hour. The original experiment notebook
(Kaggle/Vast.ai) is in [`notebooks/`](notebooks/) with its outputs cleared.

## Repository layout

```
src/sohrai_asr/
  text.py       Ol Chiki normalisation, spelling-v1 rules, script detection
  metrics.py    WER/CER, S/D/I alignment, speaker bootstrap, paired bootstrap
  data.py       manifest checks, verified audio fetch, Rasa prep + leak filter, dataset/collator
  train.py      fine-tuning (speed test, resumable training, private Hub push)
  evaluate.py   multi-model evaluation on every set
  proxy.py      reversible Ol Chiki <-> ASCII proxy script (E8)
  systems.py    one interface for our Whisper models and every external Santali ASR system
  bench.py      benchmark runner: resumable, budget-guarded, paired comparisons
  analysis.py   error analysis       lm.py  n-gram LM + N-best rescoring
  tokenizer_study.py  field.py  cpu_speed.py
configs/        E5-E8 recipes, bench.yaml
scripts/        vast_run.sh (one-command cloud run)
space/          Hugging Face Space demo
deploy/cloudrun/  speech-to-text API for Google Cloud Run (scales to zero)
docs/           model card template, field recording protocol
results/        metrics, paired comparisons, training logs, data report
tests/          unit tests (CPU, no data needed)
```

## Citation and licences

Code: MIT, © 2026 Sirjon Murmu. Data: IndicVoices (CC BY 4.0) and Rasa (CC BY 4.0) from AI4Bharat; please get the
data from AI4Bharat under their terms. This repo contains no audio or transcripts. Base models: OpenAI Whisper (MIT).

```bibtex
@misc{murmu2026santaliasr,
  author = {Murmu, Sirjon},
  title  = {Santali Speech Recognition with Whisper: Fine-tuning, Benchmark and Tokenization Study},
  year   = {2026},
  url    = {https://github.com/mrsirjon/sohrai}
}
```

Please also cite IndicVoices: Javed et al., *IndicVoices: Towards building an Inclusive Multilingual Speech Dataset
for Indian Languages*, Findings of ACL 2024.
