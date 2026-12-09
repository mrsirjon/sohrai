# Error analysis: `large-v3__test`

6,460 clips, 72,375 reference words, WER 27.82 % (norm+spelling-v1).

## 1. Error types

| Substitutions | Deletions | Insertions |
|---|---|---|
| 14,682 (73 %) | 2,149 (11 %) | 3,305 (16 %) |

- Empty outputs: 0 clips (0.00 %)
- Repetition loops (hallucination): 25 clips, carrying 1.1 % of all errors

## 2. Word-boundary errors

267 clips (4.1 %) are wrong **only** in where spaces go; they hold 3.4 % of all word errors. If this is large, report a space-insensitive CER and consider word-segmentation normalisation.

## 3. Spelling-variant confusions (ᱹ ᱸ marks)

1,007 substitutions (6.9 % of substitutions) differ only by Ol Chiki modifier marks. Candidate spelling-v2 rules mined from DEV predictions (safe to apply to test); **check each with a native speaker before adopting**:

| Reference | Output | ref→out | out→ref | train freq (ref / out) | Suggested standard |
|---|---|---|---|---|---|
| ᱛᱟᱦᱮᱸᱱᱟ | ᱛᱟᱦᱮᱱᱟ | 32 | 0 | 573 / 5273 | ᱛᱟᱦᱮᱱᱟ |
| ᱰᱷᱮᱹᱨ | ᱰᱷᱮᱨ | 22 | 0 | 222 / 1096 | ᱰᱷᱮᱨ |
| ᱯᱮᱹᱱᱴᱤᱝ | ᱯᱮᱱᱴᱤᱝ | 22 | 0 | 0 / 252 | ᱯᱮᱱᱴᱤᱝ |
| ᱛᱤᱧᱟ | ᱛᱤᱧᱟᱹ | 21 | 0 | 348 / 1022 | ᱛᱤᱧᱟᱹ |
| ᱚᱻ | ᱚ | 19 | 11 | 962 / 1892 | ᱚ |
| ᱜᱮᱹᱢ | ᱜᱮᱢ | 17 | 0 | 31 / 800 | ᱜᱮᱢ |
| ᱚᱸᱻ | ᱚᱻ | 17 | 2 | 515 / 962 | ᱚᱻ |
| ᱱᱚᱸᱰᱮ | ᱱᱚᱰᱮ | 17 | 2 | 988 / 1455 | ᱱᱚᱰᱮ |
| ᱟᱠᱷᱨᱤᱧ | ᱟᱹᱠᱷᱨᱤᱧ | 16 | 0 | 230 / 545 | ᱟᱹᱠᱷᱨᱤᱧ |
| ᱢᱚᱸᱡᱽ | ᱢᱚᱡᱽ | 15 | 1 | 526 / 2825 | ᱢᱚᱡᱽ |
| ᱡᱟᱦᱟᱭ | ᱡᱟᱦᱟᱸᱭ | 14 | 0 | 286 / 2536 | ᱡᱟᱦᱟᱸᱭ |
| ᱦᱟᱜ | ᱦᱟᱸᱜ | 14 | 1 | 452 / 2471 | ᱦᱟᱸᱜ |
| ᱦᱤᱥᱟᱹᱵ | ᱦᱤᱥᱟᱹᱵᱽ | 13 | 7 | 472 / 289 | ᱦᱤᱥᱟᱹᱵ |
| ᱤᱧᱟᱜ | ᱤᱧᱟᱹᱜ | 13 | 0 | 338 / 5939 | ᱤᱧᱟᱹᱜ |
| ᱠᱷᱮᱹᱞ | ᱠᱷᱮᱞ | 11 | 0 | 206 / 1215 | ᱠᱷᱮᱞ |
| ᱱᱚᱜᱼᱚᱸᱭ | ᱱᱚᱜᱼᱚᱭ | 11 | 1 | 426 / 1463 | ᱱᱚᱜᱼᱚᱭ |
| ᱡᱟᱦᱟᱸᱱᱟᱜ | ᱡᱟᱦᱟᱱᱟᱜ | 11 | 0 | 285 / 2194 | ᱡᱟᱦᱟᱱᱟᱜ |
| ᱥᱟᱵᱽ | ᱥᱟᱵ | 11 | 1 | 57 / 1348 | ᱥᱟᱵ |
| ᱵᱟᱝᱼᱟ | ᱵᱟᱝᱟ | 11 | 0 | 214 / 500 | ᱵᱟᱝᱟ |
| ᱢᱟᱺᱡᱷᱤ | ᱢᱟᱹᱡᱷᱤ | 10 | 2 | 368 / 434 | ᱢᱟᱹᱡᱷᱤ |
| ᱛᱟᱨᱤᱠᱷ | ᱛᱟᱹᱨᱤᱠᱷ | 9 | 0 | 59 / 192 | ᱛᱟᱹᱨᱤᱠᱷ |
| ᱯᱚᱨᱚᱵ | ᱯᱚᱨᱚᱵᱽ | 8 | 0 | 192 / 1692 | ᱯᱚᱨᱚᱵᱽ |
| ᱥᱚᱵᱡᱤ | ᱥᱚᱵᱽᱡᱤ | 7 | 0 | 263 / 306 | ᱥᱚᱵᱽᱡᱤ |
| ᱚᱸᱻ | ᱚ | 7 | 1 | 515 / 1892 | ᱚ |
| ᱫᱷᱩᱞᱟ | ᱫᱷᱩᱞᱟᱹ | 7 | 0 | 16 / 1 | ᱫᱷᱩᱞᱟ |

## 4. Unseen words

- 1,861 of 72,375 reference words (2.6 %) never occur in the training transcripts. Error rate on them: **81.8 %**, against 21.7 % on known words.
- A large gap means more text (a language model, more vocabulary) helps more than more audio.

## 5. By clip length and speaker

| Length | Clips | WER |
|---|---|---|
| <3 s | 1,926 | 30.2 |
| 3-6 s | 1,697 | 28.8 |
| 6-10 s | 1,641 | 28.1 |
| 10-20 s | 1,142 | 27.0 |
| 20-30 s | 54 | 21.2 |

Per-speaker WER: median 26.6, best 15.5, worst 42.7 (spread 27.2 points across 30 speakers).

**By gender** (groups with 2+ speakers): Female 23.5 (13 spk); Male 30.1 (17 spk)

**By age_group** (groups with 2+ speakers): 18-30 27.4 (16 spk); 30-45 28.0 (8 spk); 45-60 29.4 (5 spk)

**By scenario** (groups with 2+ speakers): Read 21.7 (19 spk); Extempore 26.3 (27 spk); Conversation 38.0 (22 spk)

**By district** (groups with 2+ speakers): Bokaro 21.6 (8 spk); Pakur 22.4 (2 spk); Malda 23.8 (3 spk); East Singhbhum 27.0 (3 spk); Bankura 28.3 (5 spk); Purulia 34.9 (2 spk); Uttar Dinajpur 36.1 (3 spk)

**By state** (groups with 2+ speakers): Jharkhand 23.3 (13 spk); West Bengal 30.7 (17 spk)

**By qualification** (groups with 2+ speakers): Undergrad and Grad. 26.4 (6 spk); Upto 12th 27.2 (16 spk); No Schooling 29.9 (7 spk)

## 6. Most frequent substitutions

| Reference | Output | Count | Marks only? |
|---|---|---|---|
| ᱠᱟᱛᱮ | ᱠᱟᱛᱮᱫ | 270 |  |
| ᱦᱩᱸ | ᱦᱮᱸ | 50 |  |
| ᱱᱤᱛᱳᱜ | ᱱᱤᱛᱚᱜ | 49 |  |
| ᱛᱳ | ᱛᱚ | 46 |  |
| ᱠᱟᱛᱮᱜ | ᱠᱟᱛᱮᱫ | 44 |  |
| ᱵᱚᱱ | ᱵᱚ | 33 |  |
| ᱨᱮᱱᱟᱜ | ᱨᱮᱭᱟᱜ | 32 |  |
| ᱤᱧᱫᱚ | ᱫᱚ | 30 |  |
| ᱠᱷᱚᱡ | ᱠᱷᱚᱱ | 30 |  |
| ᱚᱱᱟᱫᱚ | ᱫᱚ | 30 |  |
| ᱤᱧ | ᱤᱧᱫᱚ | 29 |  |
| ᱟᱠᱟᱱᱟ | ᱠᱟᱱᱟ | 28 |  |
| ᱴᱷᱤᱠᱜᱮᱭᱟ | ᱜᱮᱭᱟ | 25 |  |
| ᱱᱚᱸᱰᱮ | ᱱᱚᱰᱮ | 25 | yes |
| ᱟᱞᱮᱫᱚ | ᱫᱚ | 25 |  |
| ᱱᱚᱶᱟ | ᱱᱚᱣᱟ | 24 |  |
| ᱠᱩ | ᱠᱚ | 24 |  |
| ᱠᱷᱟᱡ | ᱠᱷᱟᱱ | 22 |  |
| ᱞᱮᱱ | ᱞᱮᱱᱠᱷᱟᱱ | 20 |  |
| ᱚᱱᱠᱟ | ᱚᱱᱠᱟᱜᱮ | 20 |  |
| ᱚᱱᱟᱠᱚ | ᱠᱚ | 19 |  |
| ᱟᱛᱳ | ᱟᱹᱛᱩ | 18 |  |
| ᱠᱷᱚᱱ | ᱠᱷᱚᱡ | 18 |  |
| ᱟᱹᱰᱤ | ᱟᱹᱰᱤᱜᱟᱱ | 18 |  |
| ᱠᱷᱟᱱ | ᱠᱷᱟᱡ | 17 |  |
| ᱠᱚ | ᱠᱚᱠᱚ | 17 |  |
| ᱡᱷᱚᱛᱚ | ᱡᱚᱛᱚ | 17 |  |
| ᱦᱟᱜ | ᱦᱟᱸᱜ | 17 | yes |
| ᱥᱳᱢᱚᱭ | ᱥᱚᱢᱚᱭ | 16 |  |
| ᱠᱟᱫᱟ | ᱟᱠᱟᱫᱟ | 16 |  |