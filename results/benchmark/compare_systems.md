# Where other systems beat our large-v3

Identical clips, norm+spelling-v1 view. 'Unseen' = word never in our training transcripts. Negative gap = the other system is better.

## indicconformer-600m-rnnt vs large-v3 on `test` (6,460 clips)

| Slice | Clips | Ours | Theirs | Gap |
|---|---|---|---|---|
| All | 6,460 | 27.8 | 22.8 | -5.0 |
| Style: Conversation | 1,334 | 37.9 | 29.7 | -8.2 |
| Style: Extempore | 4,678 | 26.3 | 21.8 | -4.5 |
| Style: Read | 448 | 21.7 | 18.4 | -3.4 |
| Length: <3 s | 1,926 | 30.2 | 24.4 | -5.8 |
| Length: 3-6 s | 1,697 | 28.7 | 22.9 | -5.8 |
| Length: 6-10 s | 1,641 | 28.1 | 23.0 | -5.0 |
| Length: 10-20 s | 1,142 | 27.0 | 22.5 | -4.5 |
| Length: 20-30 s | 54 | 20.9 | 16.1 | -4.8 |
| Clips with unseen words | 1,363 | 33.6 | 28.2 | -5.4 |
| Clips without | 5,097 | 25.1 | 20.3 | -4.9 |

| Word recall | Ours | Theirs |
|---|---|---|
| known words (70,514) | 79.6 % | 84.0 % |
| unseen words (1,861) | 18.3 % | 30.1 % |

Clips: ours better **1,047**, theirs better **2,515**, tied 2,898. Oracle (best of the two per clip): **20.3** WER, so the systems make different mistakes and combining them (ROVER) has room to help.

Words they get right most often where we miss: ᱠᱟᱛᱮ (150), ᱫᱚ (68), ᱜᱮ (63), ᱨᱮ (47), ᱤᱧ (47), ᱛᱮ (45), ᱞᱮ (43), ᱠᱚ (38), ᱦᱩᱸ (36), ᱠᱷᱟᱡ (30), ᱚᱱᱟ (29), ᱮᱫᱟ (27), ᱠᱷᱟᱱ (26), ᱠᱷᱚᱡ (26), ᱦᱮᱸ (26)

## sravaani-1.0 vs large-v3 on `test` (6,460 clips)

| Slice | Clips | Ours | Theirs | Gap |
|---|---|---|---|---|
| All | 6,460 | 27.8 | 25.4 | -2.4 |
| Style: Conversation | 1,334 | 37.9 | 36.4 | -1.5 |
| Style: Extempore | 4,678 | 26.3 | 23.7 | -2.6 |
| Style: Read | 448 | 21.7 | 18.9 | -2.8 |
| Length: <3 s | 1,926 | 30.2 | 30.6 | +0.4 |
| Length: 3-6 s | 1,697 | 28.7 | 25.3 | -3.4 |
| Length: 6-10 s | 1,641 | 28.1 | 25.9 | -2.2 |
| Length: 10-20 s | 1,142 | 27.0 | 24.3 | -2.7 |
| Length: 20-30 s | 54 | 20.9 | 17.9 | -3.0 |
| Clips with unseen words | 1,363 | 33.6 | 31.2 | -2.4 |
| Clips without | 5,097 | 25.1 | 22.7 | -2.5 |

| Word recall | Ours | Theirs |
|---|---|---|
| known words (70,514) | 79.6 % | 82.6 % |
| unseen words (1,861) | 18.3 % | 21.8 % |

Clips: ours better **1,328**, theirs better **2,022**, tied 3,110. Oracle (best of the two per clip): **22.5** WER, so the systems make different mistakes and combining them (ROVER) has room to help.

Words they get right most often where we miss: ᱫᱚ (69), ᱜᱮ (67), ᱨᱮ (61), ᱞᱮ (57), ᱛᱮ (51), ᱠᱟᱛᱮ (49), ᱤᱧ (49), ᱵᱚᱱ (43), ᱠᱚ (36), ᱱᱤᱛᱳᱜ (34), ᱠᱷᱟᱡ (31), ᱦᱩᱸ (30), ᱚᱱᱟ (27), ᱛᱟᱦᱚᱞᱮ (27), ᱦᱚᱸ (24)

## indicconformer-600m-rnnt vs large-v3 on `valid_seen` (2,304 clips)

| Slice | Clips | Ours | Theirs | Gap |
|---|---|---|---|---|
| All | 2,304 | 29.9 | 28.0 | -1.9 |
| Style: Conversation | 1,131 | 35.5 | 32.4 | -3.1 |
| Style: Extempore | 1,028 | 26.7 | 25.5 | -1.2 |
| Style: Read | 145 | 22.4 | 21.4 | -1.0 |
| Length: <3 s | 825 | 32.4 | 30.4 | -2.1 |
| Length: 3-6 s | 603 | 32.7 | 29.5 | -3.2 |
| Length: 6-10 s | 519 | 29.8 | 28.2 | -1.6 |
| Length: 10-20 s | 328 | 27.8 | 26.2 | -1.5 |
| Length: 20-30 s | 29 | 28.0 | 26.6 | -1.3 |
| Clips with unseen words | 399 | 36.5 | 33.8 | -2.6 |
| Clips without | 1,905 | 27.1 | 25.5 | -1.6 |

| Word recall | Ours | Theirs |
|---|---|---|
| known words (22,421) | 78.5 % | 80.3 % |
| unseen words (529) | 13.4 % | 13.8 % |

Clips: ours better **468**, theirs better **671**, tied 1,165. Oracle (best of the two per clip): **24.5** WER, so the systems make different mistakes and combining them (ROVER) has room to help.

Words they get right most often where we miss: ᱜᱮ (22), ᱫᱚ (19), ᱠᱟᱛᱮ (17), ᱦᱩᱸ (13), ᱦᱮᱸ (11), ᱚ (11), ᱠᱚ (11), ᱛᱮ (11), ᱥᱮ (10), ᱤᱧ (9), ᱮᱫᱟ (9), ᱱᱚᱸᱰᱮ (7), ᱟᱠᱚ (7), ᱢᱟ (7), ᱦᱚᱸ (7)

## sravaani-1.0 vs large-v3 on `valid_seen` (2,304 clips)

| Slice | Clips | Ours | Theirs | Gap |
|---|---|---|---|---|
| All | 2,304 | 29.9 | 30.3 | +0.4 |
| Style: Conversation | 1,131 | 35.5 | 36.6 | +1.1 |
| Style: Extempore | 1,028 | 26.7 | 26.8 | +0.2 |
| Style: Read | 145 | 22.4 | 20.8 | -1.6 |
| Length: <3 s | 825 | 32.4 | 39.2 | +6.8 |
| Length: 3-6 s | 603 | 32.7 | 32.6 | -0.1 |
| Length: 6-10 s | 519 | 29.8 | 29.5 | -0.3 |
| Length: 10-20 s | 328 | 27.8 | 27.2 | -0.6 |
| Length: 20-30 s | 29 | 28.0 | 28.3 | +0.3 |
| Clips with unseen words | 399 | 36.5 | 36.2 | -0.3 |
| Clips without | 1,905 | 27.1 | 27.8 | +0.7 |

| Word recall | Ours | Theirs |
|---|---|---|
| known words (22,421) | 78.5 % | 78.9 % |
| unseen words (529) | 13.4 % | 14.0 % |

Clips: ours better **632**, theirs better **568**, tied 1,104. Oracle (best of the two per clip): **25.8** WER, so the systems make different mistakes and combining them (ROVER) has room to help.

Words they get right most often where we miss: ᱜᱮ (29), ᱦᱮᱸ (22), ᱫᱚ (20), ᱠᱚ (13), ᱚ (12), ᱤᱧ (11), ᱛᱮ (11), ᱥᱮ (8), ᱮᱢ (8), ᱦᱩᱸ (8), ᱟᱢ (8), ᱠᱚᱨᱮ (7), ᱞᱟᱹᱭ (7), ᱱᱚᱸᱰᱮ (7), ᱯᱮ (7)

## bodhan-indic-transcribe-core vs large-v3 on `test` (500 clips)

| Slice | Clips | Ours | Theirs | Gap |
|---|---|---|---|---|
| All | 500 | 26.4 | 25.5 | -0.9 |
| Style: Conversation | 128 | 40.3 | 38.9 | -1.4 |
| Style: Extempore | 336 | 24.4 | 23.6 | -0.8 |
| Style: Read | 36 | 18.5 | 17.4 | -1.1 |
| Length: <3 s | 148 | 32.4 | 30.2 | -2.2 |
| Length: 3-6 s | 125 | 27.3 | 26.2 | -1.1 |
| Length: 6-10 s | 126 | 24.7 | 24.9 | +0.2 |
| Length: 10-20 s | 98 | 26.9 | 25.2 | -1.7 |
| Length: 20-30 s | 3 | 12.2 | 13.5 | +1.4 |
| Clips with unseen words | 93 | 31.6 | 31.2 | -0.5 |
| Clips without | 407 | 24.2 | 23.0 | -1.1 |

| Word recall | Ours | Theirs |
|---|---|---|
| known words (5,700) | 80.5 % | 81.4 % |
| unseen words (136) | 16.2 % | 19.9 % |

Clips: ours better **112**, theirs better **148**, tied 240. Oracle (best of the two per clip): **21.9** WER, so the systems make different mistakes and combining them (ROVER) has room to help.

Words they get right most often where we miss: ᱜᱮ (5), ᱦᱩᱸ (5), ᱛᱮ (4), ᱠᱟᱛᱮ (4), ᱠᱮᱣ (4), ᱮᱫᱟ (4), ᱢᱮᱱᱟᱜ (3), ᱠᱟᱫᱟ (3), ᱨᱮᱱᱟᱜ (3), ᱠᱚ (3), ᱯᱚᱨᱚᱵᱽ (3), ᱟᱪᱪᱷᱟ (3), ᱠᱷᱚᱱ (2), ᱡᱚᱸᱰᱨᱟ (2), ᱞᱮ (2)

## shruti-santali vs large-v3 on `test` (500 clips)

| Slice | Clips | Ours | Theirs | Gap |
|---|---|---|---|---|
| All | 500 | 26.4 | 31.2 | +4.8 |
| Style: Conversation | 128 | 40.3 | 46.8 | +6.4 |
| Style: Extempore | 336 | 24.4 | 28.0 | +3.5 |
| Style: Read | 36 | 18.5 | 32.2 | +13.7 |
| Length: <3 s | 148 | 32.4 | 36.3 | +3.9 |
| Length: 3-6 s | 125 | 27.3 | 30.9 | +3.7 |
| Length: 6-10 s | 126 | 24.7 | 29.9 | +5.1 |
| Length: 10-20 s | 98 | 26.9 | 31.3 | +4.4 |
| Length: 20-30 s | 3 | 12.2 | 39.2 | +27.0 |
| Clips with unseen words | 93 | 31.6 | 37.2 | +5.5 |
| Clips without | 407 | 24.2 | 28.6 | +4.5 |

| Word recall | Ours | Theirs |
|---|---|---|
| known words (5,700) | 80.5 % | 76.2 % |
| unseen words (136) | 16.2 % | 15.4 % |

Clips: ours better **190**, theirs better **111**, tied 199. Oracle (best of the two per clip): **23.0** WER, so the systems make different mistakes and combining them (ROVER) has room to help.

Words they get right most often where we miss: ᱠᱚ (9), ᱮᱫᱟ (7), ᱦᱩᱸ (7), ᱜᱮ (5), ᱦᱚᱸ (4), ᱠᱮᱣ (4), ᱯᱮ (4), ᱢᱟᱜ (3), ᱢᱮᱱᱟᱜ (3), ᱥᱮ (3), ᱛᱮ (3), ᱠᱟᱛᱮᱫ (3), ᱛᱟᱦᱚᱞᱮ (3), ᱨᱮᱭᱟᱝ (3), ᱞᱟᱭ (3)

## bodhan-indic-transcribe-core vs large-v3 on `valid_seen` (451 clips)

| Slice | Clips | Ours | Theirs | Gap |
|---|---|---|---|---|
| All | 451 | 28.1 | 27.3 | -0.8 |
| Style: Conversation | 105 | 40.8 | 38.5 | -2.3 |
| Style: Extempore | 215 | 26.9 | 26.9 | +0.0 |
| Style: Read | 131 | 22.6 | 21.4 | -1.3 |
| Length: <3 s | 138 | 31.0 | 34.6 | +3.6 |
| Length: 3-6 s | 95 | 32.1 | 28.4 | -3.7 |
| Length: 6-10 s | 111 | 29.0 | 27.5 | -1.4 |
| Length: 10-20 s | 88 | 26.2 | 25.6 | -0.6 |
| Length: 20-30 s | 19 | 25.1 | 27.0 | +1.9 |
| Clips with unseen words | 105 | 36.2 | 35.4 | -0.8 |
| Clips without | 346 | 23.8 | 23.1 | -0.7 |

| Word recall | Ours | Theirs |
|---|---|---|
| known words (4,943) | 79.9 % | 80.7 % |
| unseen words (154) | 17.5 % | 18.2 % |

Clips: ours better **98**, theirs better **121**, tied 232. Oracle (best of the two per clip): **23.6** WER, so the systems make different mistakes and combining them (ROVER) has room to help.

Words they get right most often where we miss: ᱫᱚ (5), ᱨᱮ (5), ᱦᱩᱲᱩ (3), ᱜᱮ (3), ᱴᱷᱤᱠᱜᱮᱭᱟ (3), ᱨᱮᱱᱟᱜ (3), ᱛᱮ (3), ᱟᱹᱰᱤ (2), ᱱᱚᱸᱰᱮ (2), ᱯᱷᱟᱭᱤᱵᱷ (2), ᱵᱟᱝᱼᱟ (2), ᱩᱱᱠᱩ (2), ᱠᱷᱚᱱ (2), ᱛᱚ (2), ᱟᱢᱫᱚ (2)

## shruti-santali vs large-v3 on `valid_seen` (451 clips)

| Slice | Clips | Ours | Theirs | Gap |
|---|---|---|---|---|
| All | 451 | 28.1 | 38.5 | +10.5 |
| Style: Conversation | 105 | 40.8 | 50.5 | +9.7 |
| Style: Extempore | 215 | 26.9 | 34.3 | +7.4 |
| Style: Read | 131 | 22.6 | 38.9 | +16.3 |
| Length: <3 s | 138 | 31.0 | 41.6 | +10.5 |
| Length: 3-6 s | 95 | 32.1 | 39.0 | +6.9 |
| Length: 6-10 s | 111 | 29.0 | 38.6 | +9.6 |
| Length: 10-20 s | 88 | 26.2 | 36.5 | +10.2 |
| Length: 20-30 s | 19 | 25.1 | 43.3 | +18.2 |
| Clips with unseen words | 105 | 36.2 | 47.7 | +11.5 |
| Clips without | 346 | 23.8 | 33.7 | +9.9 |

| Word recall | Ours | Theirs |
|---|---|---|
| known words (4,943) | 79.9 % | 71.1 % |
| unseen words (154) | 17.5 % | 5.8 % |

Clips: ours better **226**, theirs better **54**, tied 171. Oracle (best of the two per clip): **26.5** WER, so the systems make different mistakes and combining them (ROVER) has room to help.

Words they get right most often where we miss: ᱫᱚ (4), ᱛᱮ (4), ᱨᱮ (4), ᱦᱩᱲᱩ (3), ᱤᱧᱫᱚ (3), ᱟᱨ (2), ᱯᱷᱟᱭᱤᱵᱷ (2), ᱠᱷᱚᱱ (2), ᱵᱟᱝ (2), ᱥᱩᱭᱟᱹ (2), ᱟᱠᱟᱱᱟ (2), ᱠᱷᱟᱱ (2), ᱱᱟᱥᱮᱭᱟᱜ (2), ᱥᱮ (2), ᱞᱟᱹᱭ (2)