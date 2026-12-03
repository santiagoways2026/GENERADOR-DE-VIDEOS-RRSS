#!/usr/bin/env python3
"""Prepara un short del webinar: transcribe con Whisper (tiempos por palabra)
y detecta los tramos en que sale la diapositiva (mitad derecha casi blanca).

    python3 webinar_prep.py video.mp4 salida.json
"""
import json, subprocess, sys
import numpy as np
from faster_whisper import WhisperModel

src, out = sys.argv[1], sys.argv[2]
pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
                     capture_output=True, check=True).stdout
audio = np.frombuffer(pcm, "<i2").astype(np.float32) / 32768
dur = len(audio) / 16000
segs, _ = WhisperModel("small", device="cpu", compute_type="int8").transcribe(audio, language="en", word_timestamps=True)
words = [{"t": w.word.strip(), "ini": round(w.start, 2), "fin": round(w.end, 2)} for s in segs for w in s.words]
frases, cur = [], []
for w in words:
    cur.append(w)
    if w["t"][-1:] in ".?!":
        frases.append(cur); cur = []
if cur: frases.append(cur)
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-vf", "fps=10,scale=54:96", "-f", "rawvideo", "-pix_fmt", "gray", "-"],
                     capture_output=True, check=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, 96, 54)
slide = [x[20:70, 30:54].mean() > 200 for x in fr] + [False]
tapas, st = [], None
for i, s in enumerate(slide):
    if s and st is None: st = i
    if not s and st is not None:
        if i - st >= 10: tapas.append([round(max(0, st / 10 - 0.2), 2), round(min(dur, i / 10 + 0.2), 2)])
        st = None
json.dump({"duracion": round(dur, 2), "tapas": tapas,
           "voz": {"duracion": round(dur, 2), "segmentos": [{"voz": " ".join(p["t"] for p in f), "clave": [], "ini": f[0]["ini"], "fin": f[-1]["fin"], "palabras": f} for f in frases]}},
          open(out, "w"), ensure_ascii=False)
print(out, round(dur, 1), tapas)
print(" ".join(w["t"] for w in words))
