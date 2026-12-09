"""Hugging Face Space: try Santali (Ol Chiki) speech recognition in the browser.

Create a Space (SDK: Gradio, hardware: CPU basic is enough for whisper-small), upload this folder,
set the Space secret HF_TOKEN if the model repo is private, and set MODEL_ID below or as a variable.
"""
import json
import os

import gradio as gr
import numpy as np
import torch
from huggingface_hub import hf_hub_download
from transformers import WhisperForConditionalGeneration, WhisperProcessor

MODEL_ID = os.environ.get("MODEL_ID", "mrsirjon/sohrai-whisper-small-sat-v3")
TOKEN = os.environ.get("HF_TOKEN")

proc = WhisperProcessor.from_pretrained(MODEL_ID, token=TOKEN)
model = WhisperForConditionalGeneration.from_pretrained(MODEL_ID, token=TOKEN).eval()
model.generation_config.language, model.generation_config.task = "bengali", "transcribe"
model.generation_config.forced_decoder_ids = None

try:  # proxy-script models (E8b) output Latin and are mapped back to Ol Chiki
    hf_hub_download(MODEL_ID, "sohrai_proxy.json", token=TOKEN)
    from proxy import from_proxy
except Exception:
    from_proxy = None


def transcribe(audio):
    if audio is None:
        return ""
    sr, wav = audio
    wav = wav.astype(np.float32)
    if wav.ndim > 1:
        wav = wav.mean(axis=1)
    if np.abs(wav).max() > 1:
        wav /= 32768.0
    if sr != 16000:
        import librosa

        wav = librosa.resample(wav, orig_sr=sr, target_sr=16000)
    wav = wav[: 30 * 16000]  # one Whisper window
    feats = proc.feature_extractor(wav, sampling_rate=16000, return_tensors="pt").input_features
    with torch.inference_mode():
        ids = model.generate(feats, max_new_tokens=440)
    text = proc.tokenizer.decode(ids[0], skip_special_tokens=True)
    return from_proxy(text) if from_proxy else text


demo = gr.Interface(
    fn=transcribe,
    inputs=gr.Audio(sources=["microphone", "upload"], label="Santali speech (up to 30 s)"),
    outputs=gr.Textbox(label="Transcript (Ol Chiki)"),
    title="Sohr.ai: Santali speech recognition",
    description=("Whisper fine-tuned on 312 h of IndicVoices Santali. Test WER about 28-31 % on 30 speakers "
                 "never seen in training. Code and evaluation: github.com/mrsirjon/Project-Sohrai"),
    flagging_mode="never",
)
demo.launch()
