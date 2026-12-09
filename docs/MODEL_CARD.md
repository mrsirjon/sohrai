---
language: [sat]
license: mit
base_model: openai/whisper-large-v3
tags: [automatic-speech-recognition, whisper, santali, ol-chiki, low-resource]
datasets: [ai4bharat/IndicVoices]
metrics: [wer, cer]
---

# Sohr.ai Whisper large-v3 for Santali (Ol Chiki)

<!-- Copy this file as README.md into your model repo and replace the bracketed parts. -->

Whisper large-v3 fine-tuned to transcribe **Santali** speech into **Ol Chiki** script. Whisper has no Santali
language token; the model is prompted with the Bengali token, which worked best in our baseline.

## Results

Test set: 6,460 clips, 11.0 h, **30 speakers never seen in training**. WER/CER in %, `norm+spelling-v1` view,
95 % intervals from a speaker-level bootstrap.

| Model | Test WER | Test CER |
|---|---|---|
| **This model (E6)** | **27.8 [25.2, 30.5]** | **8.8** |
| Whisper small, v2 (E5) | 30.9 [27.9, 34.1] | 10.3 |
| Whisper small, v3 (E7) | 30.6 [27.6, 33.9] | 10.2 |

Comparison with other Santali systems (IndicConformer, SraVaani, Indic-Transcribe, MMS, Shruti) on the same clips:
[results/benchmark](https://github.com/mrsirjon/Project-Sohrai/tree/main/results). [fill in after the benchmark run]

## Use

```python
from transformers import WhisperForConditionalGeneration, WhisperProcessor
proc = WhisperProcessor.from_pretrained("[your-repo]")
model = WhisperForConditionalGeneration.from_pretrained("[your-repo]")
feats = proc(wav_16k, sampling_rate=16000, return_tensors="pt").input_features
ids = model.generate(feats, language="bengali", task="transcribe")
print(proc.batch_decode(ids, skip_special_tokens=True)[0])
```

## Training

IndicVoices Santali (pinned revision `c96f9088`), 187,817 clips / 311.6 h / 803 speakers after filtering.
3 epochs, learning rate 5e-6, effective batch 64, bf16, H100 80 GB, about 9 h. Train, dev and test share no
speakers, and no evaluation sentence is repeated by the same speaker in training.

## Limitations

- Trained on IndicVoices conversational and read speech; accuracy on other dialects, noisy phone audio and
  children's speech is not yet measured (a field test set is in progress).
- Clips are limited to 30 s; longer audio must be segmented.
- Spelling of Ol Chiki is not fully standardised; scores use 12 documented spelling rules.

## Citation

[Murmu, S. and Dasgupta, K. Santali speech recognition with Whisper. In preparation, 2027.]
