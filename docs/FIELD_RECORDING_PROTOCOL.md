# Field test set: recording protocol

Goal: a small Santali test set that **no ASR system has ever seen**, recorded the way app users will speak.
It is the only fully fair way to compare our models with IndicConformer, SraVaani or Indic-Transcribe,
because those may have trained on IndicVoices.

## Size

- At least **10 speakers, 1 hour total** to report a number; 20+ speakers and 2-3 hours for the paper.
- Balance: women and men; at least two age groups; several districts (e.g. Bankura, Purulia, Jhargram,
  Mayurbhanj, Dumka). Write these down per speaker; never record names in the dataset.

## What to record

- **Spontaneous speech first** (describe your village, a festival, a recipe, a market day): 70 % of clips.
- Read sentences for the rest, written fresh. Do **not** read IndicVoices sentences (the builder flags reuse).
- Phone microphones, normal rooms and some outdoor noise. Note `device` and `environment` per clip.
- Clips of 3-20 s. Split longer recordings at pauses.

## Transcription

1. Transcriber writes Ol Chiki exactly as spoken (no correcting grammar; code-switched words in Ol Chiki).
2. A second native speaker checks every clip by listening (the review panel). Disagreements: discuss, then decide.
3. Use the project's standard spellings (spelling-v1 rules).

## Consent

Each speaker agrees in writing (or recorded verbal consent) that the audio may be used for research and
released for evaluation. Pay contributors as in the Workroom. Keep the consent records offline.

## Export

```
field/clips/<file>.wav
field/transcripts.csv   file,text,speaker,gender,age_group,district,device,environment
```
Then: `python -m sohrai_asr.field --dir field --manifest inputs/manifest_v1.parquet`
and `python -m sohrai_asr.bench --config configs/bench.yaml --sets field:field/field_manifest.parquet`.
