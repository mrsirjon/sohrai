# Santali ASR benchmark: full evaluation sets

Run of 9 December 2026 (`python -m sohrai_asr.bench --config configs/bench.yaml`).
WER/CER (%) on the `norm+spelling-v1` view; 95 % speaker-bootstrap interval for WER. `Ol Chiki out` = share of
output letters in Ol Chiki. RTF = GPU seconds per second of audio (lower is faster).

## `test` (6,460 clips, 30 speakers)

_Our held-out speakers, but taken from IndicVoices train: external systems may have trained on them._

| System | WER [95 % CI] | CER | Ol Chiki out | Empty | RTF |
|---|---|---|---|---|---|
| indicconformer-600m-rnnt | 22.8 [21.1, 24.6] | 6.5 | 100 % | 0.0 % | 0.144 |
| sravaani-1.0 | 25.4 [23.0, 27.9] | 7.7 | 97 % | 0.0 % | 0.007 |
| large-v3 (ours, E6) | 27.8 [25.2, 30.5] | 8.8 | 100 % | 0.0 % | 0.105 |
| small-v3 (ours, E7) | 30.6 [27.6, 33.9] | 10.2 | 100 % | 0.0 % | 0.014 |
| small-v2 (ours, E5) | 30.9 [27.9, 34.1] | 10.3 | 100 % | 0.0 % | 0.014 |

## `valid_seen` (2,304 clips, 289 speakers)

_Official IndicVoices valid: fair for external systems; its speakers are in our training data._

| System | WER [95 % CI] | CER | Ol Chiki out | Empty | RTF |
|---|---|---|---|---|---|
| indicconformer-600m-rnnt | 28.0 [26.5, 29.5] | 8.6 | 100 % | 0.0 % | 0.151 |
| large-v3 (ours, E6) | 29.9 [28.3, 31.6] | 9.8 | 100 % | 0.0 % | 0.107 |
| sravaani-1.0 | 30.3 [28.7, 32.0] | 10.4 | 92 % | 0.0 % | 0.007 |
| small-v3 (ours, E7) | 32.8 [30.9, 34.6] | 11.3 | 100 % | 0.0 % | 0.015 |
| small-v2 (ours, E5) | 33.2 [31.4, 35.1] | 11.5 | 100 % | 0.0 % | 0.015 |

## Paired against large-v3 (same clips; negative = better than large-v3)

| System | Set | Δ WER | 95 % paired interval |
|---|---|---|---|
| indicconformer-600m-rnnt | test | -5.01 | [-6.53, -3.41] |
| sravaani-1.0 | test | -2.44 | [-2.91, -1.91] |
| small-v3 | test | +2.79 | [+2.24, +3.35] |
| small-v2 | test | +3.08 | [+2.53, +3.64] |
| indicconformer-600m-rnnt | valid_seen | -1.94 | [-2.59, -1.25] |
| sravaani-1.0 | valid_seen | +0.40 | [-0.27, +1.04] |
| small-v3 | valid_seen | +2.88 | [+2.19, +3.65] |
| small-v2 | valid_seen | +3.29 | [+2.52, +4.05] |

Meta MMS-1B-all scored about 100 % WER in the 20-clip smoke test and was left out of the full run.
