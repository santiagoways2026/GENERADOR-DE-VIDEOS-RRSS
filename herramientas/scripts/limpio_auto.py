#!/usr/bin/env python3
"""Versión limpia de un vídeo a cámara a partir de varios clips brutos: solo
junta y corta (sin cartelas ni recursos). Pensada para revisar rápido.

Uso: limpio_auto.py <carpeta> <salida.mp4> [alto=360]

La carpeta tiene c1.mov, c2.mov... (en orden), su transcripción c1.json,
c2.json... (faster-whisper, [[ini, fin, palabra], ...]) y guion.txt (el guion,
para reconocer lo que no es texto del vídeo).

Reglas:
  - Frases = palabras separadas por pausas de más de 0,5 s.
  - Toma repetida: si una frase empieza igual que otra posterior (3 primeras
    palabras) dentro de los 90 s siguientes, se queda la última.
  - Arranque en falso: si una frase es el principio de la siguiente, fuera.
  - Repetición dentro de una frase (mismas 3 palabras dos veces): se quita
    desde la primera hasta la segunda.
  - Fuera lo que no es guion: frases cortas con pocas palabras del guion
    ("hmm", "okay, again").
  - Pausas largas dentro de lo que queda: a 0,35 s. Los cortes se ajustan a
    la energía real del audio.
  - Cada trozo se corta con imagen y voz juntas y se unen con el filtro
    concat (así la voz no se desincroniza; ver CLAUDE.md).
"""
import json
import os
import re
import subprocess
import sys

import numpy as np

PAUSA_FRASE = 0.5
PAUSA_DEJA = 0.35
UMBRAL = -42.0
VOZ = "highpass=f=100:poles=2,afftdn=nr=12:nf=-40:tn=1,loudnorm=I=-16:TP=-1.5:LRA=9,aresample=48000"


def norm(w):
    return re.sub(r"[^\w']", "", w.lower())


def energia(f):
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(pcm, np.int16).astype(float) / 32768
    n = len(x) // 160
    return 20 * np.log10(np.sqrt((x[: n * 160].reshape(n, 160) ** 2).mean(1)) + 1e-9)


def borde_ini(r, t):
    i = int(t * 100)
    lim = max(0, i - 40)
    while i > lim and not (r[max(0, i - 6):i] < UMBRAL).all():
        i -= 1
    return max(0.0, i / 100 - 0.05)


def borde_fin(r, t, extra):
    j = int(t * 100)
    lim = min(len(r) - 10, j + 60)
    while j < lim and not (r[j:j + 10] < UMBRAL).all():
        j += 1
    return j / 100 + extra


def frases(W):
    out, cur = [], [0]
    for i in range(1, len(W)):
        if W[i][0] - W[i - 1][1] > PAUSA_FRASE:
            out.append(cur)
            cur = [i]
        else:
            cur.append(i)
    if W:
        out.append(cur)
    return out


def limpiar_clip(W, vocab):
    F = frases(W)
    tok = [[norm(W[i][2]) for i in f] for f in F]
    fuera = set()
    for a in range(len(F)):
        ta = [t for t in tok[a] if t]
        if len(ta) < 1:
            fuera.add(a)
            continue
        # fuera lo que no es guion
        en_guion = sum(t in vocab for t in ta) / len(ta)
        if (len(ta) <= 4 and en_guion < 0.75) or en_guion < 0.5:
            fuera.add(a)
            continue
        for b in range(a + 1, len(F)):
            if W[F[b][0]][0] - W[F[a][-1]][1] > 90:
                break
            tb = [t for t in tok[b] if t]
            k = min(3, len(ta), len(tb))
            if k >= 2 and ta[:k] == tb[:k]:
                fuera.add(a)   # toma repetida: se queda la posterior
                break
            if b == a + 1 and len(ta) < len(tb) and tb[:len(ta)] == ta:
                fuera.add(a)   # arranque en falso
                break
    quedan = []
    for a, f in enumerate(F):
        if a in fuera:
            continue
        idx = list(f)
        # repetición dentro de la frase
        t = [norm(W[i][2]) for i in idx]
        hecho = True
        while hecho:
            hecho = False
            for i in range(len(t) - 3):
                for j in range(i + 1, len(t) - 2):
                    if t[i:i + 3] == t[j:j + 3]:
                        idx, t = idx[:i] + idx[j:], t[:i] + t[j:]
                        hecho = True
                        break
                if hecho:
                    break
        quedan.append(idx)
    return quedan


def main():
    carpeta, salida = sys.argv[1], sys.argv[2]
    alto = int(sys.argv[3]) if len(sys.argv) > 3 else 360
    vocab = {norm(w) for w in open(os.path.join(carpeta, "guion.txt")).read().split()}
    clips = sorted([f for f in os.listdir(carpeta) if re.match(r"c\d+\.mov$", f)], key=lambda f: int(f[1:-4]))
    piezas, texto = [], []
    for c in clips:
        f = os.path.join(carpeta, c)
        W = json.load(open(f[:-4] + ".json"))
        r = energia(f)
        for idx in limpiar_clip(W, vocab):
            # trozos dentro de la frase separados por cortes o por pausas largas
            grupos, g = [], [idx[0]]
            for p, i in zip(idx, idx[1:]):
                if i != p + 1 or W[i][0] - W[p][1] > 0.7:
                    grupos.append(g)
                    g = [i]
                else:
                    g.append(i)
            grupos.append(g)
            for k, g in enumerate(grupos):
                a = borde_ini(r, W[g[0]][0])
                b = borde_fin(r, W[g[-1]][1], 0.2 if k == len(grupos) - 1 else PAUSA_DEJA / 2)
                if piezas and piezas[-1][0] == f and a < piezas[-1][2]:
                    a = piezas[-1][2]
                if b - a > 0.15:
                    piezas.append((f, a, b))
            texto.append(" ".join(W[i][2].strip() for i in idx))
    open(salida + ".txt", "w").write("\n".join(texto) + "\n")
    tmp = salida + ".trozos"
    os.makedirs(tmp, exist_ok=True)
    lista = []
    for k, (f, a, b) in enumerate(piezas):
        n = max(1, round((b - a) * 30))
        d = n / 30
        p = os.path.join(tmp, f"{k:04d}.mkv")
        subprocess.run(["nice", "-n", "10", "ffmpeg", "-v", "error", "-y", "-ss", f"{a:.3f}", "-t", f"{d + 0.2:.3f}", "-i", f,
                        "-vf", f"fps=30,scale=-2:{alto},format=yuv420p", "-frames:v", str(n),
                        "-af", f"aresample=48000,apad,atrim=0:{d:.4f},afade=t=in:d=0.012,afade=t=out:st={max(0, d - 0.02):.4f}:d=0.02",
                        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-c:a", "pcm_s16le", p], check=True)
        lista.append(p)
    # Unión con el filtro concat (alinea imagen y voz trozo a trozo).
    with open(os.path.join(tmp, "entradas.txt"), "w") as fh:
        for p in lista:
            fh.write(f"file '{p}'\n")
    n = len(lista)
    fc = "".join(f"[{i}:v][{i}:a]" for i in range(n)) + f"concat=n={n}:v=1:a=1[v][ac];[ac]{VOZ}[a]"
    args = []
    for p in lista:
        args += ["-i", p]
    subprocess.run(["nice", "-n", "10", "ffmpeg", "-v", "error", "-y", *args, "-filter_complex", fc, "-map", "[v]", "-map", "[a]",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "30", "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart", salida], check=True)
    for p in lista:
        os.remove(p)
    os.remove(os.path.join(tmp, "entradas.txt"))
    os.rmdir(tmp)
    print(f"{salida}: {len(piezas)} trozos")


if __name__ == "__main__":
    main()
