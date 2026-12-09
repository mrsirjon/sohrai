---
language: [sat]
license: mit
base_model: openai/whisper-small
tags: [automatic-speech-recognition, whisper, santali, ol-chiki, low-resource]
datasets: [ai4bharat/IndicVoices]
metrics: [wer, cer]
pipeline_tag: automatic-speech-recognition
---

# Sohr.ai Whisper small for Santali (Ol Chiki), v3

Whisper small (244M parameters) fine-tuned to transcribe **Santali** speech into **Ol Chiki** script. About seven
times faster than the large-v3 model, and small enough to run on a CPU server with faster-whisper int8.
Prompted with the Bengali language token.

Code, benchmark and analysis: [github.com/mrsirjon/Project-Sohrai](https://github.com/mrsirjon/Project-Sohrai)

## Results

WER/CER in %, `norm+spelling-v1` text view, 95 % intervals from a speaker-level bootstrap.

| Set | WER [95 % CI] | CER |
|---|---|---|
| `test` (6,460 clips, 30 speakers never seen in training) | **30.6** [27.6, 33.9] | 10.2 |
| `valid_seen` (official IndicVoices validation, 2,304 clips) | 32.8 [30.9, 34.6] | 11.3 |
| `rasa_test` (studio speech) | 29.0 | |

For the best accuracy use [sohrai-whisper-large-v3-sat-v1](https://huggingface.co/mrsirjon/sohrai-whisper-large-v3-sat-v1)
(27.8 % test WER).

## Use

```python
from transformers import pipeline
asr = pipeline("automatic-speech-recognition", model="mrsirjon/sohrai-whisper-small-sat-v3")
print(asr("clip.wav", generate_kwargs={"language": "bengali", "task": "transcribe"})["text"])
```

## Training

- Data: IndicVoices Santali (312 h) + IndicTTS Santali (16 h) + Rasa Santali studio speech (44 h); AI4Bharat
  datasets used under their licences. Train, dev and test share no speakers.
- Recipe: continued from v2 for 1 epoch with Rasa added; AdamW, learning rate 5e-6 (half of v2's), effective batch 64,
  SpecAugment; best checkpoint by dev WER.

## Limitations

- Weakest on conversational speech and on words absent from the training text.
- The `rasa_test` score is in-domain (the same studio voices are in training), not evidence of generalisation.
- Whisper can produce repeated text on silence or long clips; use voice-activity detection and segment long audio.

## Citation

```bibtex
@misc{murmu2026santaliasr,
  author = {Murmu, Sirjon},
  title  = {Santali Speech Recognition with Whisper: Fine-tuning, Benchmark and Tokenization Study},
  year   = {2026},
  url    = {https://github.com/mrsirjon/Project-Sohrai}
}
```

Please also cite IndicVoices and Rasa (AI4Bharat) and Whisper (Radford et al., 2023).
