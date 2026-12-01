#!/usr/bin/env python3
"""Monta la versión limpia de un bruto a cámara: tomas buenas en el orden del
guion, cortes en silencios reales y pausas largas acortadas.

Uso: limpiar_bruto.py bruto.mov tomas.json salida.mp4

tomas.json es una lista de [inicio, fin, "nota"] en segundos del bruto, con los
tiempos aproximados de la primera y la última palabra de cada toma (Whisper).
Un cuarto campo opcional fija el corte a mano cuando no hay silencio entre una
toma y su repetición: "a" (entrada exacta), "b" (salida exacta) o "ab".
El script los ajusta al audio: el corte de entrada cae en el silencio anterior
y el de salida en el primer silencio real después de la última palabra, porque
Whisper da los finales de palabra demasiado pronto (CLAUDE.md, regla 6).
"""
import json
import os
import subprocess
import sys

import numpy as np

UMBRAL = -55.0      # dB: por debajo, silencio
MIN_SIL = 0.15      # s de silencio seguido para dar por terminada una palabra
PAUSA_MAX = 0.9     # s: las pausas más largas dentro de una toma se acortan
PAUSA_DEJA = 0.40   # s que se dejan de esas pausas
MARGEN_IN = 0.08
MARGEN_OUT = 0.15


def rms_10ms(bruto):
    pcm = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", bruto, "-map", "0:a:0", "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
        capture_output=True, check=True).stdout
    a = np.frombuffer(pcm, np.int16).astype(float) / 32768
    k = 160
    n = len(a) // k
    return 20 * np.log10(np.sqrt((a[: n * k].reshape(n, k) ** 2).mean(1)) + 1e-9)


def silencio(r, i, n):
    return i >= 0 and i + n <= len(r) and (r[i:i + n] < UMBRAL).all()


def ajustar(r, a, b):
    n = int(MIN_SIL * 100)
    i = int(a * 100)
    while i > int((a - 0.6) * 100) and not silencio(r, i - n, n):
        i -= 1
    ini = max(0.0, i / 100 - MARGEN_IN)
    j = int(b * 100)
    while j < int((b + 1.2) * 100) and not silencio(r, j, n):
        j += 1
    fin = j / 100 + MARGEN_OUT
    return ini, fin


def trocear(r, ini, fin):
    """Parte la toma por sus pausas largas y deja de cada una PAUSA_DEJA."""
    trozos, cur = [], ini
    i, top = int(ini * 100) + 20, int(fin * 100) - 20
    while i < top:
        if r[i] < UMBRAL:
            j = i
            while j < top and r[j] < UMBRAL:
                j += 1
            if (j - i) / 100 > PAUSA_MAX:
                corte_a = i / 100 + PAUSA_DEJA / 2
                corte_b = j / 100 - PAUSA_DEJA / 2
                trozos.append((cur, corte_a))
                cur = corte_b
            i = j
        else:
            i += 1
    trozos.append((cur, fin))
    return trozos


def main():
    bruto, tomas_json, salida = sys.argv[1:4]
    tomas = json.load(open(tomas_json))
    r = rms_10ms(bruto)
    clips = []
    for t in tomas:
        a, b = t[0], t[1]
        fijo = t[3] if len(t) > 3 else ""
        ini, fin = ajustar(r, a, b)
        if "a" in fijo:
            ini = a
        if "b" in fijo:
            fin = b
        clips += trocear(r, ini, fin)
    json.dump(clips, open(salida + ".cortes.json", "w"), indent=1)
    # Cada trozo se codifica aparte (cabe en memoria) con audio PCM, que no
    # mete silencio de arranque como el AAC; así el concat no se desincroniza.
    tmp = salida + ".trozos"
    os.makedirs(tmp, exist_ok=True)
    lista = []
    for k, (a, b) in enumerate(clips):
        n = max(1, round((b - a) * 30))
        d = n / 30
        f = os.path.join(tmp, f"{k:03d}.mov")
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-ss", f"{a:.3f}", "-i", bruto, "-t", f"{d:.4f}",
             "-vf", "fps=30,format=yuv420p", "-frames:v", str(n),
             "-af", f"aresample=48000,apad,atrim=0:{d:.4f},afade=t=in:d=0.015,afade=t=out:st={max(0, d - 0.02):.4f}:d=0.02",
             "-c:v", "libx264", "-preset", "fast", "-crf", os.environ.get("CRF", "17"), "-c:a", "pcm_s16le", f], check=True)
        lista.append(f"file '{os.path.abspath(f)}'")
    open(os.path.join(tmp, "lista.txt"), "w").write("\n".join(lista) + "\n")
    # Con poco disco: el bruto ya no hace falta (está en Drive) y se borra
    # antes de juntar los trozos.
    if os.environ.get("BORRAR_BRUTO") == "1":
        os.remove(bruto)
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", os.path.join(tmp, "lista.txt"),
         "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", salida], check=True)
    total = sum(b - a for a, b in clips)
    print(f"{len(clips)} cortes, {total:.1f} s")


if __name__ == "__main__":
    main()
