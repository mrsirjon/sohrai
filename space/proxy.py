"""Reversible Ol Chiki <-> Latin proxy script for Whisper's tokenizer.

Whisper's byte-level BPE has no merges for Ol Chiki, so every Ol Chiki character costs 3 tokens
(its 3 UTF-8 bytes). A 30-second clip can exceed Whisper's 448-token decoder limit, which is why
15,176 IndicVoices clips were dropped from our manifest. Mapping each Ol Chiki character 1:1 to an
ASCII character lets the existing BPE merges apply, so the same sentence needs far fewer tokens.

The map is a bijection on the characters we use, and any ASCII letter already present in a
transcript is escaped, so `from_proxy(to_proxy(t)) == t` for every input (tested in tests/).
Training on proxy text and mapping outputs back gives Ol Chiki at evaluation time: scoring is
unchanged and always done on Ol Chiki.
"""
from __future__ import annotations

# letters U+1C5A..U+1C77 in Unicode order; mostly the usual Santali romanisation, one ASCII char each
_LETTERS = {
    "ᱚ": "o", "ᱛ": "t", "ᱜ": "g", "ᱝ": "G", "ᱞ": "l", "ᱟ": "a", "ᱠ": "k", "ᱡ": "j", "ᱢ": "m", "ᱣ": "w",
    "ᱤ": "i", "ᱥ": "s", "ᱦ": "h", "ᱧ": "Y", "ᱨ": "r", "ᱩ": "u", "ᱪ": "c", "ᱫ": "d", "ᱬ": "N", "ᱭ": "y",
    "ᱮ": "e", "ᱯ": "p", "ᱰ": "D", "ᱱ": "n", "ᱲ": "R", "ᱳ": "O", "ᱴ": "T", "ᱵ": "b", "ᱶ": "v", "ᱷ": "H",
}
_MARKS = {"ᱸ": "z", "ᱹ": "q", "ᱺ": "x", "ᱻ": "L", "ᱼ": "f", "ᱽ": "A"}
_DIGITS = {chr(0x1C50 + i): str(i) for i in range(10)}
_PUNCT = {"᱾": "|", "᱿": "||"}

TO = {**_LETTERS, **_MARKS, **_DIGITS}
FROM = {v: k for k, v in TO.items()}
ESC = "#"
PROXY_MARKER = "sohrai_proxy.json"   # saved next to a proxy-trained model so every tool decodes it back
assert len(FROM) == len(TO), "proxy map must be one-to-one"


def to_proxy(t: str) -> str:
    out = []
    for c in t:
        if c in TO:
            out.append(TO[c])
        elif c in _PUNCT:
            out.append(_PUNCT[c])
        elif c.isascii() and (c.isalnum() or c in (ESC, "|")):
            out.append(ESC + c)          # escape original ASCII so decoding stays unambiguous
        else:
            out.append(c)
    return "".join(out)


def from_proxy(t: str) -> str:
    out, i = [], 0
    while i < len(t):
        c = t[i]
        if c == ESC and i + 1 < len(t):
            out.append(t[i + 1])
            i += 2
            continue
        if c == "|":
            if t[i:i + 2] == "||":
                out.append("᱿")
                i += 2
            else:
                out.append("᱾")
                i += 1
            continue
        out.append(FROM.get(c, c))
        i += 1
    return "".join(out)
