# Santali ASR benchmark: all seven systems on a shared subset

Bodhan (Indic-Transcribe) and Shruti need their own pinned environments (`scripts/extra_baselines.sh`), so all
seven systems are compared on the same random subset: 500 `test` clips and 451 `valid_seen` clips.
WER/CER (%) on the `norm+spelling-v1` view; 95 % speaker-bootstrap interval for WER.

## `test` (500 clips, 30 speakers)

| System | WER [95 % CI] | CER | Ol Chiki out | RTF |
|---|---|---|---|---|
| indicconformer-600m-rnnt | 22.9 [20.8, 25.0] | 5.9 | 100 % | 0.144 |
| sravaani-1.0 | 24.4 [21.7, 27.6] | 6.7 | 96 % | 0.007 |
| bodhan-indic-transcribe-core | 25.5 [23.1, 28.4] | 7.3 | 100 % | 0.093 |
| large-v3 (ours) | 26.4 [23.7, 29.6] | 7.7 | 100 % | 0.105 |
| small-v3 (ours) | 29.4 [26.3, 33.4] | 9.2 | 100 % | 0.014 |
| small-v2 (ours) | 29.7 [26.5, 33.6] | 9.5 | 100 % | 0.014 |
| shruti-santali | 31.2 [28.0, 34.9] | 13.4 | 96 % | 0.015 |

## `valid_seen` (451 clips, 289 speakers)

| System | WER [95 % CI] | CER | Ol Chiki out | RTF |
|---|---|---|---|---|
| indicconformer-600m-rnnt | 25.4 [23.4, 27.6] | 7.0 | 100 % | 0.151 |
| sravaani-1.0 | 26.7 [24.7, 28.9] | 8.4 | 95 % | 0.007 |
| bodhan-indic-transcribe-core | 27.3 [25.3, 29.5] | 7.6 | 100 % | 0.081 |
| large-v3 (ours) | 28.1 [26.0, 30.2] | 7.8 | 100 % | 0.107 |
| small-v3 (ours) | 29.8 [27.7, 31.9] | 8.7 | 100 % | 0.015 |
| small-v2 (ours) | 30.2 [28.0, 32.5] | 9.1 | 100 % | 0.015 |
| shruti-santali | 38.5 [36.3, 41.0] | 17.5 | 94 % | 0.014 |

## Paired against large-v3 (negative = better than large-v3)

| System | Set | Δ WER | 95 % paired interval |
|---|---|---|---|
| indicconformer-600m-rnnt | test | -3.50 | [-5.89, -1.31] |
| sravaani-1.0 | test | -1.97 | [-3.13, -0.84] |
| bodhan-indic-transcribe-core | test | -0.94 | [-2.24, +0.40] |
| small-v3 | test | +2.98 | [+1.76, +4.27] |
| small-v2 | test | +3.26 | [+1.94, +4.65] |
| shruti-santali | test | +4.78 | [+3.19, +6.28] |
| indicconformer-600m-rnnt | valid_seen | -2.63 | [-3.86, -1.45] |
| sravaani-1.0 | valid_seen | -1.33 | [-2.53, -0.10] |
| bodhan-indic-transcribe-core | valid_seen | -0.77 | [-1.99, +0.50] |
| small-v3 | valid_seen | +1.71 | [+0.61, +2.80] |
| small-v2 | valid_seen | +2.14 | [+1.04, +3.25] |
| shruti-santali | valid_seen | +10.46 | [+8.86, +12.05] |

Bodhan's output was correct only in its own pinned environment (Python 3.10, `transformers<5`); in a shared
environment it scored 568 % WER on the smoke test.
