# Error analysis: `large-v3__valid_seen`

2,304 clips, 22,950 reference words, WER 29.93 % (norm+spelling-v1).

## 1. Error types

| Substitutions | Deletions | Insertions |
|---|---|---|
| 4,863 (71 %) | 766 (11 %) | 1,240 (18 %) |

- Empty outputs: 0 clips (0.00 %)
- Repetition loops (hallucination): 9 clips, carrying 0.4 % of all errors

## 2. Word-boundary errors

116 clips (5.0 %) are wrong **only** in where spaces go; they hold 3.8 % of all word errors. If this is large, report a space-insensitive CER and consider word-segmentation normalisation.

## 3. Spelling-variant confusions (ᱹ ᱸ marks)

408 substitutions (8.4 % of substitutions) differ only by Ol Chiki modifier marks. Candidate spelling-v2 rules mined from this set (diagnostic only: do not tune test rules on test); **check each with a native speaker before adopting**:

| Reference | Output | ref→out | out→ref | train freq (ref / out) | Suggested standard |
|---|---|---|---|---|---|
| ᱛᱟᱦᱮᱸᱱᱟ | ᱛᱟᱦᱮᱱᱟ | 11 | 0 | 573 / 5273 | ᱛᱟᱦᱮᱱᱟ |
| ᱥᱟᱨᱤ | ᱥᱟᱹᱨᱤ | 11 | 0 | 15 / 316 | ᱥᱟᱹᱨᱤ |
| ᱟᱵᱤᱱ | ᱟᱹᱵᱤᱱ | 10 | 0 | 205 / 931 | ᱟᱹᱵᱤᱱ |
| ᱱᱚᱸᱰᱮ | ᱱᱚᱰᱮ | 8 | 3 | 988 / 1455 | ᱱᱚᱰᱮ |
| ᱚ | ᱚᱻ | 8 | 3 | 1892 / 962 | ᱚ |
| ᱢᱚᱸᱡᱽ | ᱢᱚᱡᱽ | 7 | 0 | 526 / 2825 | ᱢᱚᱡᱽ |
| ᱥᱩᱡᱳᱜ | ᱥᱩᱡᱳᱜᱽ | 6 | 0 | 53 / 217 | ᱥᱩᱡᱳᱜᱽ |
| ᱥᱟᱹᱦᱤᱡ | ᱥᱟᱺᱦᱤᱡ | 6 | 0 | 101 / 283 | ᱥᱟᱺᱦᱤᱡ |
| ᱤᱧᱟᱜ | ᱤᱧᱟᱹᱜ | 6 | 0 | 338 / 5939 | ᱤᱧᱟᱹᱜ |
| ᱦᱟᱠᱩ | ᱦᱟᱹᱠᱩ | 6 | 1 | 101 / 1208 | ᱦᱟᱹᱠᱩ |
| ᱵᱟᱱᱩᱜ | ᱵᱟᱹᱱᱩᱜ | 5 | 0 | 61 / 913 | ᱵᱟᱹᱱᱩᱜ |
| ᱦᱚ | ᱦᱚᱸ | 5 | 0 | 223 / 18377 | ᱦᱚᱸ |
| ᱥᱚᱢᱟᱡ | ᱥᱚᱢᱟᱡᱽ | 5 | 0 | 164 / 956 | ᱥᱚᱢᱟᱡᱽ |
| ᱵᱷᱟᱜᱤ | ᱵᱷᱟᱹᱜᱤ | 5 | 0 | 191 / 1266 | ᱵᱷᱟᱹᱜᱤ |

## 4. Unseen words

- 529 of 22,950 reference words (2.3 %) never occur in the training transcripts. Error rate on them: **86.6 %**, against 23.1 % on known words.
- A large gap means more text (a language model, more vocabulary) helps more than more audio.

## 5. By clip length and speaker

| Length | Clips | WER |
|---|---|---|
| <3 s | 825 | 32.4 |
| 3-6 s | 603 | 32.7 |
| 6-10 s | 519 | 29.9 |
| 10-20 s | 328 | 27.7 |
| 20-30 s | 29 | 28.0 |

Per-speaker WER: median 23.5, best 0.0, worst 200.0 (spread 200.0 points across 289 speakers).

**By gender** (groups with 2+ speakers): Male 29.6 (160 spk); Female 30.5 (129 spk)

**By age_group** (groups with 2+ speakers): 18-30 27.7 (141 spk); 60+ 30.0 (11 spk); 45-60 30.9 (41 spk); 30-45 32.0 (96 spk)

**By scenario** (groups with 2+ speakers): Read 22.4 (137 spk); Extempore 26.7 (123 spk); Conversation 35.5 (56 spk)

**By district** (groups with 2+ speakers): Dakshin Dinajpur 20.4 (7 spk); Pakur 21.4 (9 spk); Seraikela Kharsawan 26.0 (30 spk); Purba Bardhaman 26.1 (22 spk); Jhargram 26.6 (19 spk); Bokaro 27.9 (6 spk); Malda 28.0 (13 spk); Purulia 29.2 (15 spk); Paschim Bardhaman 29.3 (16 spk); Bankura 29.6 (42 spk); East Singhbhum 29.6 (37 spk); Mayurbhanj 29.8 (12 spk); Uttar Dinajpur 32.2 (14 spk); Birbhum 36.2 (47 spk)

**By state** (groups with 2+ speakers): Jharkhand 27.4 (82 spk); Odisha 29.8 (12 spk); West Bengal 30.9 (195 spk)

**By qualification** (groups with 2+ speakers): No Schooling 26.4 (46 spk); Upto 12th 29.1 (165 spk); Undergrad and Grad. 32.7 (51 spk); Post Grad + PhD 35.7 (27 spk)

## 6. Most frequent substitutions

| Reference | Output | Count | Marks only? |
|---|---|---|---|
| ᱠᱟᱛᱮ | ᱠᱟᱛᱮᱫ | 38 |  |
| ᱦᱩᱸ | ᱦᱮᱸ | 35 |  |
| ᱛᱳ | ᱛᱚ | 23 |  |
| ᱴᱷᱤᱠᱜᱮᱭᱟ | ᱜᱮᱭᱟ | 21 |  |
| ᱱᱚᱶᱟ | ᱱᱚᱣᱟ | 17 |  |
| ᱦᱮᱸ | ᱦᱚᱸ | 16 |  |
| ᱥᱩᱵᱤᱫᱟ | ᱥᱩᱵᱤᱫᱷᱟ | 14 |  |
| ᱛᱟᱦᱮᱸᱱᱟ | ᱛᱟᱦᱮᱱᱟ | 11 | yes |
| ᱥᱟᱨᱤ | ᱥᱟᱹᱨᱤ | 11 | yes |
| ᱟᱵᱤᱱ | ᱟᱹᱵᱤᱱ | 10 | yes |
| ᱤᱧᱫᱚ | ᱫᱚ | 10 |  |
| ᱢᱮᱱᱟᱜ | ᱢᱮᱱᱟᱜᱼᱟ | 10 |  |
| ᱱᱤᱛᱳᱜ | ᱱᱤᱛᱚᱜ | 10 |  |
| ᱪᱮᱫᱞᱮᱠᱟ | ᱞᱮᱠᱟ | 9 |  |
| ᱚᱱᱟᱫᱚ | ᱫᱚ | 9 |  |
| ᱛᱳᱣᱟ | ᱛᱚᱣᱟ | 9 |  |
| ᱱᱚᱸᱰᱮ | ᱱᱚᱰᱮ | 8 | yes |
| ᱦᱮᱸ | ᱚ | 8 |  |
| ᱛᱟᱦᱞᱮ | ᱛᱟᱦᱚᱞᱮ | 8 |  |
| ᱟᱠᱟᱫᱟ | ᱠᱟᱫᱟ | 8 |  |
| ᱠᱚᱨᱮᱫ | ᱠᱚᱨᱮ | 8 |  |
| ᱥᱠᱩᱞ | ᱤᱥᱠᱩᱞ | 8 |  |
| ᱚ | ᱚᱻ | 8 | yes |
| ᱚᱱᱟᱠᱚ | ᱠᱚ | 8 |  |
| ᱵᱮᱱ | ᱵᱤᱱ | 8 |  |
| ᱟᱹᱛᱩ | ᱟᱛᱳ | 8 |  |
| ᱠᱟᱛᱮᱜ | ᱠᱟᱛᱮᱫ | 8 |  |
| ᱢᱚᱵᱟᱭᱤᱞ | ᱢᱳᱵᱟᱭᱤᱞ | 8 |  |
| ᱡᱚᱸᱰᱨᱟ | ᱡᱚᱱᱰᱨᱟ | 7 |  |
| ᱟᱢᱫᱚ | ᱫᱚ | 7 |  |