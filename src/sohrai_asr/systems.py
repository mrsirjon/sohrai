"""Every Santali ASR system behind one interface, so the benchmark scores them identically.

Each system takes a list of 16 kHz float32 waveforms and returns one transcript per clip.
External systems are loaded the way their model cards document. Their APIs change, so each one
is isolated: if one fails to load or run, the benchmark records the error and moves on.

Gated models (you must click "agree" on their Hugging Face page first, with the same account
as your HF_TOKEN): ai4bharat/indic-conformer-600m-multilingual, ARTPARK-IISc/SraVaani-1.0,
bodhan-ai/indic-transcribe-core.
"""
from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

import numpy as np

from .proxy import PROXY_MARKER, from_proxy

SR = 16000


class System:
    name = "base"
    note = ""            # shown in the results table (training data, caveats)

    def load(self, token: str): ...

    def transcribe(self, waves: list[np.ndarray]) -> list[str]:
        raise NotImplementedError


def _write_wavs(waves, tmp: Path) -> list[str]:
    import soundfile as sf

    paths = []
    for i, w in enumerate(waves):
        p = tmp / f"{i:06d}.wav"
        sf.write(p, w, SR, subtype="PCM_16")
        paths.append(str(p))
    return paths


def _has_proxy_marker(path: str, token: str) -> bool:
    if Path(path).is_dir():
        return (Path(path) / PROXY_MARKER).exists()
    try:
        from huggingface_hub import hf_hub_download

        hf_hub_download(path, PROXY_MARKER, token=token)
        return True
    except Exception:
        return False


# ---------------------------------------------------------------- Whisper (ours and the base model)
class Whisper(System):
    """Hugging Face Whisper checkpoint. Greedy by default; `beams`/`nbest` for LM rescoring."""

    def __init__(self, name, path, language="bengali", batch=int(__import__("os").environ.get("WHISPER_BATCH", 32)), beams=1, note=""):
        self.name, self.path, self.language, self.batch, self.beams, self.note = name, path, language, batch, beams, note

    def load(self, token):
        import torch
        import transformers
        from transformers import WhisperForConditionalGeneration, WhisperProcessor

        kw = "dtype" if int(transformers.__version__.split(".")[0]) >= 5 else "torch_dtype"
        self.proc = WhisperProcessor.from_pretrained(self.path, token=token)
        self.model = WhisperForConditionalGeneration.from_pretrained(
            self.path, token=token, **{kw: torch.float16}).cuda().eval()
        gc = self.model.generation_config
        gc.language, gc.task, gc.forced_decoder_ids = self.language, "transcribe", None
        self.proxy = _has_proxy_marker(self.path, token)  # model trained on the Latin proxy script (E8)
        if self.proxy:
            print(f"{self.name}: proxy-script model, outputs are mapped back to Ol Chiki")

    def _generate(self, waves, nbest=1):
        import os

        import torch

        order = np.argsort([len(w) for w in waves])
        out = [None] * len(waves)
        beams = max(nbest, self.beams)
        if beams > 1:
            # Beam search keeps `beams` copies of the decoder and cross-attention caches per clip and
            # copies them on every reorder; on a 24 GB GPU large-v3 fits about 1 clip x 8 beams.
            bs = int(os.environ.get("WHISPER_BEAM_CLIPS", 1))
        else:
            bs = self.batch
        s = 0
        while s < len(order):
            idx = order[s:s + bs]
            f = self.proc.feature_extractor([waves[i] for i in idx], sampling_rate=SR, return_tensors="pt",
                                            return_attention_mask=True)
            try:
                with torch.inference_mode():
                    g = self.model.generate(
                        f.input_features.cuda().half(), attention_mask=f.attention_mask.cuda(),
                        num_beams=beams, num_return_sequences=nbest, max_new_tokens=444,
                        return_dict_in_generate=True, output_scores=nbest > 1)
            except torch.OutOfMemoryError:
                torch.cuda.empty_cache()
                if bs == 1:
                    raise
                bs = max(1, bs // 2)
                print(f"{self.name}: CUDA OOM, retrying with {bs} clip(s) per batch")
                continue
            s += len(idx)
            texts = self.proc.tokenizer.batch_decode(g.sequences, skip_special_tokens=True)
            if self.proxy:
                texts = [from_proxy(t) for t in texts]
            scores = g.sequences_scores.float().cpu().tolist() if nbest > 1 else [0.0] * len(texts)
            ntok = [int((seq != self.proc.tokenizer.pad_token_id).sum()) for seq in g.sequences]
            for k, i in enumerate(idx):
                part = slice(k * nbest, (k + 1) * nbest)
                out[i] = list(zip(texts[part], scores[part], ntok[part]))
        return out

    def transcribe(self, waves):
        return [h[0][0] for h in self._generate(waves)]

    def nbest(self, waves, n=8):
        """[(text, length-normalised log-prob, n_tokens), ...] per clip, best first."""
        return self._generate(waves, nbest=n)


# ---------------------------------------------------------------- AI4Bharat IndicConformer 600M
class IndicConformer(System):
    def __init__(self, decoding="rnnt"):
        self.decoding = decoding
        self.name = f"indicconformer-600m-{decoding}"
        self.note = "AI4Bharat; training data likely includes IndicVoices (see contamination note)"

    def load(self, token):
        from transformers import AutoModel

        self.model = AutoModel.from_pretrained("ai4bharat/indic-conformer-600m-multilingual",
                                               trust_remote_code=True, token=token)

    def transcribe(self, waves):
        import torch

        out = []
        for w in waves:
            with torch.inference_mode():
                out.append(str(self.model(torch.from_numpy(w).unsqueeze(0), "sat", self.decoding)))
        return out


# ---------------------------------------------------------------- IISc ARTPARK SraVaani-1.0
class SraVaani(System):
    name = "sravaani-1.0"
    note = "IISc SPIRE/ARTPARK; Vaani + open datasets; no language argument"

    def load(self, token):
        import torch
        from transformers import AutoModel

        self.dev = "cuda" if torch.cuda.is_available() else "cpu"
        self.model = AutoModel.from_pretrained("ARTPARK-IISc/SraVaani-1.0", trust_remote_code=True,
                                               token=token).to(self.dev).eval()

    def transcribe(self, waves):
        out = []
        with tempfile.TemporaryDirectory() as d:
            paths = _write_wavs(waves, Path(d))
            for s in range(0, len(paths), 32):
                hyps = self.model.transcribe(paths[s:s + 32], return_hypotheses=True)
                hyps = hyps[0] if isinstance(hyps, tuple) else hyps
                out += [getattr(h, "text", h) for h in hyps]
        return [str(t) for t in out]


# ---------------------------------------------------------------- Bodhan AI / AI4Bharat Indic-Transcribe
class IndicTranscribe(System):
    name = "bodhan-indic-transcribe-core"
    note = "Bodhan AI + AI4Bharat, Canary-1B-v2 base; training data not stated"

    def load(self, token):
        from huggingface_hub import snapshot_download

        repo = snapshot_download("bodhan-ai/indic-transcribe-core", token=token)
        sys.path.insert(0, repo)
        from indic_transcribe import IndicTranscribe as IT  # ships inside the repo

        self.asr = IT.from_pretrained(repo)

    def transcribe(self, waves):
        out = []
        with tempfile.TemporaryDirectory() as d:
            for p in _write_wavs(waves, Path(d)):
                r = self.asr(p, lang="sat")
                out.append(r if isinstance(r, str) else getattr(r, "text", str(r)))
        return out


# ---------------------------------------------------------------- Meta MMS-1B-all
class MMS(System):
    name = "mms-1b-all"
    note = "Meta; Bible-reading data, output script may not be Ol Chiki"

    def load(self, token):
        from transformers import AutoProcessor, Wav2Vec2ForCTC

        self.proc = AutoProcessor.from_pretrained("facebook/mms-1b-all", target_lang="sat")
        self.model = Wav2Vec2ForCTC.from_pretrained("facebook/mms-1b-all", target_lang="sat",
                                                    ignore_mismatched_sizes=True).cuda().eval()

    def transcribe(self, waves):
        import torch

        out = []
        for w in waves:
            x = self.proc(w, sampling_rate=SR, return_tensors="pt").input_values.cuda()
            with torch.inference_mode():
                ids = self.model(x).logits.argmax(-1)[0]
            out.append(self.proc.decode(ids))
        return out


# ---------------------------------------------------------------- Udgam Labs Shruti Santali (29.7 MB)
class Shruti(System):
    name = "shruti-santali"
    note = "Udgam Labs, 56M params, on-device; trained on Santali + English"

    def load(self, token):
        os.environ.setdefault("CACTUS_TELEMETRY", "0")
        from cactus import Whistle  # pip install cactus-compute
        from huggingface_hub import hf_hub_download

        f = hf_hub_download("udgamlabs/shruti-santali", "shruti-santali.cact", token=token)
        hf_hub_download("udgamlabs/shruti-santali", "config.json", token=token)
        self.model = Whistle(f)

    def transcribe(self, waves):
        with tempfile.TemporaryDirectory() as d:
            return [str(self.model.transcribe(p)) for p in _write_wavs(waves, Path(d))]


def build(spec: str) -> System:
    """'whisper:NAME=PATH', 'indicconformer', 'indicconformer-ctc', 'sravaani', 'bodhan', 'mms', 'shruti'."""
    if spec.startswith("whisper:"):
        name, path = spec[len("whisper:"):].split("=", 1)
        return Whisper(name, path)
    table = {"indicconformer": lambda: IndicConformer("rnnt"), "indicconformer-ctc": lambda: IndicConformer("ctc"),
             "sravaani": SraVaani, "bodhan": IndicTranscribe, "mms": MMS, "shruti": Shruti}
    if spec not in table:
        raise ValueError(f"unknown system {spec!r}; choose from whisper:NAME=PATH or {sorted(table)}")
    return table[spec]()
