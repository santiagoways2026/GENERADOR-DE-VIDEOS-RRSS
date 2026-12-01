#!/usr/bin/env python3
"""Aprieta los cortes de una versión limpia: cada trozo empieza justo antes de
la primera palabra y acaba justo después de la última.

Así no se cuela el silencio del principio y del final de cada toma, que es
donde la persona va a la cámara a darle a grabar o a parar (el brazo entra en
plano). La voz se mide en la pista ya limpia (sin viento), donde el silencio
es silencio de verdad.

Uso: recortar_silencios.py limpio.mp4 voz_limpia.wav salida.mp4 [720|1080] [quitar] [palabras.json]
  quitar: tramos extra a eliminar, en tiempo del limpio, "a-b,a-b".
  palabras.json: [[inicio, fin, palabra], ...] en tiempo del limpio (Whisper).
  Con ellas el trozo no empieza antes de la primera palabra: una risa o un
  ruido al volver de la cámara no cuentan como voz.
Necesita limpio.mp4.cortes.json (lo deja limpiar_bruto.py).
"""
import json
import os
import subprocess
import sys

import numpy as np

VOZ_DB = -35.0      # por encima: voz
ANTES = 0.10        # s que se dejan antes de la primera palabra
DESPUES = 0.25      # s que se dejan después de la última (CLAUDE.md: 0,25 s)
SILENCIO_DB = -45.0 # por debajo: silencio de verdad (para las pausas internas)
PAUSA_MAX = 0.7     # s: una pausa más larga dentro de un trozo se acorta
PAUSA_DEJA = 0.35   # s que se dejan de esa pausa


def energia(wav):
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", wav, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    a = np.frombuffer(pcm, np.int16).astype(float) / 32768
    k = 160
    n = len(a) // k
    return 20 * np.log10(np.sqrt((a[: n * k].reshape(n, k) ** 2).mean(1)) + 1e-9)


def main():
    limpio, voz, salida = sys.argv[1:4]
    alto = int(sys.argv[4]) if len(sys.argv) > 4 else 1080
    quitar = []
    if len(sys.argv) > 5 and sys.argv[5]:
        quitar = [tuple(map(float, q.split("-"))) for q in sys.argv[5].split(",")]
    palabras = json.load(open(sys.argv[6])) if len(sys.argv) > 6 else []
    r = energia(voz)
    habla = r > VOZ_DB
    calla = r < SILENCIO_DB
    # voz sostenida: tres tramos de 10 ms seguidos
    sost = habla & np.r_[habla[1:], False] & np.r_[habla[2:], False, False]
    cortes = json.load(open(limpio + ".cortes.json"))
    tramos, off = [], 0.0
    for a, b in cortes:
        d = max(1, round((b - a) * 30)) / 30
        i0, i1 = int(off * 100), int((off + d) * 100)
        idx = np.where(sost[i0:i1])[0]
        if len(idx):
            ini = max(off, off + idx[0] / 100 - ANTES)
            dentro = [w[0] for w in palabras if off <= w[0] < off + d]
            # si antes de la primera palabra hay más de 1 s de voz, Whisper se
            # ha saltado algo: manda la voz
            if dentro and sost[i0:int((min(dentro) - 0.12) * 100)].sum() > 100:
                dentro = []
            if dentro:
                # manda la primera palabra: ni antes (risa, ruido al volver
                # de la cámara) ni después (una palabra dicha flojito)
                ini = max(off, min(dentro) - 0.12)
                # Whisper a veces da la palabra tarde: se retrocede mientras
                # siga habiendo voz pegada, hasta el silencio de antes
                k = int(ini * 100)
                while k > int(off * 100) and k > int((ini - 0.8) * 100) and not calla[k - 1]:
                    k -= 1
                ini = max(off, k / 100 - 0.05)
            fin = min(off + d, off + (idx[-1] + 3) / 100 + DESPUES)
            tramos.append([ini, fin])
        off += d
    # tramos extra a quitar
    for qa, qb in quitar:
        nuevos = []
        for a, b in tramos:
            if qb <= a or qa >= b:
                nuevos.append([a, b])
                continue
            if qa > a:
                nuevos.append([a, qa])
            if qb < b:
                nuevos.append([qb, b])
        tramos = nuevos
    # pausas largas dentro de un trozo (se queda pensando): se dejan en PAUSA_DEJA
    nuevos = []
    for a, b in tramos:
        i, top, cur = int(a * 100), int(b * 100), a
        while i < top:
            if calla[i]:
                j = i
                while j < top and calla[j]:
                    j += 1
                # Solo se corta entre frases: la palabra de antes acaba en
                # puntuación. Una pausa a media frase se deja, para no
                # partirle la frase.
                antes = [w for w in palabras if w[1] <= i / 100 + 0.3 and w[0] < i / 100]
                fin_frase = (not palabras) or (antes and antes[-1][2].strip()[-1:] in ".?!,:;")
                if (j - i) / 100 > PAUSA_MAX and j < top and fin_frase:
                    nuevos.append([cur, i / 100 + PAUSA_DEJA / 2])
                    cur = j / 100 - PAUSA_DEJA / 2
                i = j
            else:
                i += 1
        nuevos.append([cur, b])
    tramos = nuevos
    json.dump(tramos, open(salida + ".tramos.json", "w"), indent=1)
    if os.environ.get("SOLO_TRAMOS") == "1":
        return
    tmp = salida + ".trozos"
    os.makedirs(tmp, exist_ok=True)
    lista = []
    escala = f"scale=-2:{alto}," if alto != 1080 else ""
    crf = "24" if alto < 1080 else "20"
    tope = ["-maxrate", "3M", "-bufsize", "6M"] if alto < 1080 else ["-maxrate", "10M", "-bufsize", "20M"]
    for k, (a, b) in enumerate(tramos):
        n = max(1, round((b - a) * 30))
        d = n / 30
        f = os.path.join(tmp, f"{k:03d}.mov")
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-ss", f"{a:.3f}", "-i", limpio, "-ss", f"{a:.3f}", "-i", voz, "-t", f"{d:.4f}",
             "-map", "0:v", "-map", "1:a", "-vf", f"{escala}fps=30,format=yuv420p", "-frames:v", str(n),
             "-af", f"aresample=48000,apad,atrim=0:{d:.4f},afade=t=in:d=0.015,afade=t=out:st={max(0, d - 0.03):.4f}:d=0.03",
             "-c:v", "libx264", "-preset", "fast", "-crf", crf, *tope, "-c:a", "pcm_s16le", f], check=True)
        lista.append(f"file '{os.path.abspath(f)}'")
    open(os.path.join(tmp, "lista.txt"), "w").write("\n".join(lista) + "\n")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", os.path.join(tmp, "lista.txt"),
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", salida], check=True)
    for f in os.listdir(tmp):
        os.remove(os.path.join(tmp, f))
    os.rmdir(tmp)
    print(f"{len(tramos)} tramos, {sum(b - a for a, b in tramos):.1f} s (antes {off:.1f} s)")


if __name__ == "__main__":
    main()
