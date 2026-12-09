---
language: [sat]
license: mit
base_model: openai/whisper-large-v3
tags: [automatic-speech-recognition, whisper, santali, ol-chiki, low-resource]
datasets: [ai4bharat/IndicVoices]
metrics: [wer, cer]
pipeline_tag: automatic-speech-recognition
---

# Sohr.ai Whisper large-v3 for Santali (Ol Chiki)

Whisper large-v3 fully fine-tuned to transcribe **Santali** speech into **Ol Chiki** script. Whisper has no
Santali language token; the model is prompted with the Bengali token.

Code, benchmark and analysis: [github.com/mrsirjon/Project-Sohrai](https://github.com/mrsirjon/Project-Sohrai)

## Results

WER/CER in %, `norm+spelling-v1` text view, 95 % intervals from a speaker-level bootstrap.

| Set | Clips | Speakers | WER [95 % CI] | CER |
|---|---|---|---|---|
| `test` (speakers never seen in training) | 6,460 | 30 | **27.8** [25.2, 30.5] | 8.8 |
| `valid_seen` (official IndicVoices validation) | 2,304 | 289 | 29.9 [28.3, 31.6] | 9.8 |

Compared on identical clips with other Santali systems: IndicConformer 600M 22.8 / 28.0, SraVaani-1.0 25.4 / 30.3
(test / valid_seen WER); statistically tied with Bodhan Indic-Transcribe and clearly ahead of Shruti on a shared
subset. Full tables and the contamination caveat: [results/benchmark](https://github.com/mrsirjon/Project-Sohrai/tree/main/results/benchmark).

## Use

```python
import torch
from transformers import WhisperForConditionalGeneration, WhisperProcessor

repo = "mrsirjon/sohrai-whisper-large-v3-sat-v1"
proc = WhisperProcessor.from_pretrained(repo)
model = WhisperForConditionalGeneration.from_pretrained(repo, torch_dtype=torch.float16).to("cuda")
feats = proc(wav_16k, sampling_rate=16000, return_tensors="pt").input_features.to("cuda", torch.float16)
ids = model.generate(feats, language="bengali", task="transcribe")
print(proc.batch_decode(ids, skip_special_tokens=True)[0])
```

Input: 16 kHz mono audio, up to 30 seconds per segment.

## Training

- Data: IndicVoices Santali (AI4Bharat, CC BY 4.0), 187,817 clips / 311.6 h / 803 speakers after filtering.
  Train, dev and test share no speakers.
- Recipe: full fine-tuning, 3 epochs, AdamW, learning rate 5e-6, 500 warm-up steps, effective batch 64, bf16,
  SpecAugment; best checkpoint by dev WER.

## Limitations

- Weakest on conversational speech (38.0 % WER on test) and on words absent from the training text.
- Our `test` speakers come from IndicVoices train, so other systems trained on IndicVoices may be favoured on it;
  a field test set unseen by every system is in progress.
- Whisper can produce repeated text on silence or very long clips; use voice-activity detection and segment
  long audio.
- Ol Chiki spelling is not fully standardised; scores use documented spelling rules.

## Citation

```bibtex
@misc{murmu2026santaliasr,
  author = {Murmu, Sirjon},
  title  = {Santali Speech Recognition with Whisper: Fine-tuning, Benchmark and Tokenization Study},
  year   = {2026},
  url    = {https://github.com/mrsirjon/Project-Sohrai}
}
```

Please also cite IndicVoices (Javed et al., Findings of ACL 2024) and Whisper (Radford et al., 2023).
