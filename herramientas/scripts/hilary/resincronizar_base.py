#!/usr/bin/env python3
"""Rehace la imagen de un limpio cuya voz se fue adelantando (deriva acumulada
al juntar trozos con audio y vídeo por separado).

La voz del limpio se queda tal cual: todos los tiempos (palabras, cartelas,
recursos) siguen valiendo. Para cada trozo se mide dónde está esa voz en el
bruto (correlación de energía) y se corta la imagen del bruto en ese punto,
con el número exacto de fotogramas del trozo.

Uso: resincronizar_base.py bruto.mov limpio.mp4 piezas.json salida.mp4
  piezas.json: [{f0, f1, raw, deriva}, ...] (f0/f1 en fotogramas a 30 fps del
  limpio; raw: segundo del bruto según el corte teórico; deriva: lo que la voz
  va por delante, en s).
"""
import json, os, subprocess, sys

bruto, limpio, piezas, salida = sys.argv[1:5]
P = json.load(open(piezas))
tmp = salida + ".trozos"; os.makedirs(tmp, exist_ok=True)
lista = []
for k, p in enumerate(P):
    n = p["f1"] - p["f0"]
    f = os.path.join(tmp, f"{k:03d}.mp4")
    if not os.path.exists(f):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{p['raw'] + p['deriva']:.3f}", "-i", bruto,
                        "-vf", "fps=30,format=yuv420p", "-frames:v", str(n), "-an",
                        "-c:v", "libx264", "-preset", "fast", "-crf", "18", f + ".part.mp4"], check=True)
        os.rename(f + ".part.mp4", f)
    lista.append(f"file '{os.path.abspath(f)}'")
    print(k, n, flush=True)
open(os.path.join(tmp, "lista.txt"), "w").write("\n".join(lista) + "\n")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", os.path.join(tmp, "lista.txt"),
                "-i", limpio, "-map", "0:v", "-map", "1:a", "-c", "copy", "-movflags", "+faststart", salida], check=True)
print("OK")
