# Santali ASR benchmark

WER/CER (%) on the `norm+spelling-v1` view; 95 % speaker-bootstrap interval for WER. `Ol Chiki out` = share of output letters in Ol Chiki (a system writing another script scores badly for that reason alone). RTF = GPU seconds per second of audio (lower is faster).

## `test` (6,460 clips, 30 speakers)

_our held-out speakers, but taken from IndicVoices train: external systems may have trained on them_

| System | WER [95 % CI] | CER | Ol Chiki out | Empty | RTF |
|---|---|---|---|---|---|
| indicconformer-600m-rnnt | 22.8 [21.1, 24.6] | 6.5 | 100 % | 0.0 % | 0.144 |
| sravaani-1.0 | 25.4 [23.0, 27.9] | 7.7 | 97 % | 0.0 % | 0.007 |
| large-v3 | 27.8 [25.2, 30.5] | 8.8 | 100 % | 0.0 % | 0.105 |
| small-v3 | 30.6 [27.6, 33.9] | 10.2 | 100 % | 0.0 % | 0.014 |
| small-v2 | 30.9 [27.9, 34.1] | 10.3 | 100 % | 0.0 % | 0.014 |
| e8b-proxy | 31.8 [28.7, 35.2] | 10.7 | 100 % | 0.0 % | 0.012 |
| e9-freeze2 | 32.3 [29.2, 35.7] | 10.9 | 100 % | 0.0 % | 0.042 |
| e8a-native | 32.4 [29.3, 35.7] | 10.9 | 100 % | 0.0 % | 0.043 |

## `valid_seen` (2,304 clips, 289 speakers)

_official IndicVoices valid: fair for external systems; its speakers are in OUR train_

| System | WER [95 % CI] | CER | Ol Chiki out | Empty | RTF |
|---|---|---|---|---|---|
| indicconformer-600m-rnnt | 28.0 [26.5, 29.5] | 8.6 | 100 % | 0.0 % | 0.151 |
| large-v3 | 29.9 [28.3, 31.6] | 9.8 | 100 % | 0.0 % | 0.107 |
| sravaani-1.0 | 30.3 [28.7, 32.0] | 10.4 | 92 % | 0.0 % | 0.007 |
| small-v3 | 32.8 [30.9, 34.6] | 11.3 | 100 % | 0.0 % | 0.015 |
| small-v2 | 33.2 [31.4, 35.1] | 11.5 | 100 % | 0.0 % | 0.015 |
| e8b-proxy | 34.5 [32.8, 36.3] | 11.8 | 100 % | 0.0 % | 0.011 |
| e8a-native | 34.5 [32.7, 36.3] | 12.0 | 100 % | 0.0 % | 0.043 |
| e9-freeze2 | 34.8 [33.0, 36.6] | 12.1 | 100 % | 0.0 % | 0.041 |

## Paired against `e8a-native` (same clips; negative = better than e8a-native)

| System | Set | Δ WER | 95 % paired interval |
|---|---|---|---|
| e8b-proxy | test | -0.55 | [-0.94, -0.13] |
| e9-freeze2 | test | -0.03 | [-0.21, +0.14] |
| indicconformer-600m-rnnt | test | -9.57 | [-11.60, -7.57] |
| large-v3 | test | -4.56 | [-5.27, -3.91] |
| small-v2 | test | -1.48 | [-1.82, -1.14] |
| small-v3 | test | -1.78 | [-2.07, -1.46] |
| sravaani-1.0 | test | -7.00 | [-8.00, -6.03] |
| e8b-proxy | valid_seen | -0.02 | [-0.68, +0.62] |
| e9-freeze2 | valid_seen | +0.27 | [-0.05, +0.56] |
| indicconformer-600m-rnnt | valid_seen | -6.57 | [-7.43, -5.68] |
| large-v3 | valid_seen | -4.63 | [-5.32, -3.93] |
| small-v2 | valid_seen | -1.34 | [-1.95, -0.71] |
| small-v3 | valid_seen | -1.74 | [-2.36, -1.12] |
| sravaani-1.0 | valid_seen | -4.23 | [-5.06, -3.42] |