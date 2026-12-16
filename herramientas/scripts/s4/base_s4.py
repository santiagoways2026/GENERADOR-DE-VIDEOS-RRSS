#!/usr/bin/env python3
"""Base limpia del guion 4 (Complete guide to the Camino, Hilary).

Seis brutos (c1.mov a c6.mov, 1080p60) con sus transcripciones de Whisper.
Se eligen las tomas buenas en el orden del guion, se cortan en silencios reales
(energía del audio, no los tiempos de Whisper) y se acortan las pausas largas.

Sincronía de labios (CLAUDE.md): imagen y voz se cortan por separado pero con
los MISMOS límites, cuantizados a fotogramas de 30 fps. La imagen de cada trozo
tiene exactamente N fotogramas y su voz exactamente N * 1600 muestras (48 kHz),
así no hay deriva por mucho que se junten trozos.

Uso: base_s4.py            (deja video/public/s4/base.mp4 y trozos.json)
"""
import json
import os
import subprocess
import wave

import numpy as np

D = '/home/user/trabajo/s4/'
OUT = '/home/user/GENERADOR-DE-VIDEOS-RRSS/video/public/s4/'
SEG = D + 'seg/'
SR = 48000
FPS = 30
SIL_DB = -50.0
PAUSA_MAX = 0.8    # s de silencio dentro de una toma a partir de los que se acorta
PAUSA_DEJA = 0.40
ANTES, DESPUES = 0.10, 0.25

# (bruto, primera palabra, última palabra, nota): tiempos de Whisper del bruto
TOMAS = [
    (1, 1.00, 127.74, 'gancho, qué es el Camino, Compostela'),
    (2, 0.00, 34.74, 'muchos Caminos, Francés hasta "less time"'),        # fuera: "but the most popular start in Sarria" (repetido)
    (2, 43.60, 116.18, 'Sarria, Portugués, Costa, Inglés'),
    (2, 138.75, 162.29, 'Norte (segunda toma)'),
    (3, 0.79, 82.24, 'Primitivo, Plata, Finisterre, cuál elegir hasta Tui'),
    (3, 86.12, 99.98, 'cuál elegir desde el segundo "if you love the sea" (sin el tropiezo)'),
    (3, 102.68, 160.22, 'días y estaciones'),
    (4, 0.78, 153.56, 'Año Santo, dormir, equipaje, errores'),
    (4, 154.38, 160.94, 'regla de oro: "never walk in new shoes"'),
    (5, 7.44, 178.90, 'calcetines y mochila, bici, solo o en grupo, precio, preguntas'),
    (6, 0.00, 33.98, 'preguntas (fin)'),
    (6, 37.44, 57.10, 'tu turno'),
]


def cargar(i):
    w = wave.open(f'{D}wav/c{i}.wav')
    a = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, w.getnchannels())
    return a


def energia(a):
    m = a.astype(float).mean(1) / 32768
    k = SR // 100
    n = len(m) // k
    r = 20 * np.log10(np.sqrt((m[:n * k].reshape(n, k) ** 2).mean(1)) + 1e-9)
    # chasquidos y golpes sueltos (menos de 80 ms por encima del umbral) cuentan como silencio
    voz = r >= SIL_DB
    i = 0
    while i < n:
        if voz[i]:
            j = i
            while j < n and voz[j]:
                j += 1
            if j - i < 8:
                r[i:j] = SIL_DB - 30
            i = j
        else:
            i += 1
    return r


def inicio(r, t):
    """Arranque real de la voz antes de la palabra que Whisper pone en t."""
    if t < 0.3:
        v = int(np.argmax(r >= SIL_DB))
        return max(0.0, v / 100 - ANTES)
    i = int(t * 100) - 2
    lim = max(0, i - 50)
    while i > lim:
        if (r[i - 10:i] < SIL_DB).all():
            return max(i / 100 - ANTES, (i - 10) / 100)
        i -= 1
    j = int((t - 0.3) * 100)
    return (j + int(np.argmin(r[j:int(t * 100) + 1]))) / 100


def fin(r, t):
    """Final real de la voz: primer silencio de 0,15 s tras la palabra (Whisper acaba pronto)."""
    i = int(t * 100)
    lim = min(len(r) - 15, i + 80)
    while i < lim:
        if (r[i:i + 15] < SIL_DB).all():
            return min(i / 100 + DESPUES, (i + 15) / 100 + 0.1)
        i += 1
    return (int(t * 100) + int(np.argmin(r[int(t * 100):int(t * 100) + 50]))) / 100


def pausas(r, a, b):
    """Trozos de [a, b] con los silencios largos acortados a PAUSA_DEJA."""
    trozos, ini = [], a
    i, fin_i = int(a * 100) + 20, int(b * 100) - 20
    while i < fin_i:
        if r[i] < SIL_DB:
            j = i
            while j < fin_i and r[j] < SIL_DB:
                j += 1
            if (j - i) / 100 > PAUSA_MAX:
                trozos.append((ini, i / 100 + PAUSA_DEJA / 2))
                ini = j / 100 - PAUSA_DEJA / 2
            i = j
        else:
            i += 1
    trozos.append((ini, b))
    return trozos


PAL = {i: json.load(open(f'{D}c{i}.json')) for i in range(1, 7)}


def q(x):
    return round(x * FPS) / FPS


def main():
    os.makedirs(SEG, exist_ok=True)
    os.makedirs(OUT, exist_ok=True)
    trozos = []
    audios = {}
    for k, (c, a, b, nota) in enumerate(TOMAS):
        if c not in audios:
            audios[c] = cargar(c)
        r = energia(audios[c])
        a2, b2 = inicio(r, a), fin(r, b)
        for x, y in pausas(r, a2, b2):
            x, y = q(x), q(y)
            # un trozo sin ninguna palabra (respiración, ruido entre tomas) fuera
            if y - x >= 2 / FPS and any(x <= w0 < y for w0, _, _ in PAL[c]):
                trozos.append({'c': c, 'a': x, 'b': y, 'n': round((y - x) * FPS), 'toma': k, 'nota': nota})
    # tiempos en la base
    t = 0.0
    for p in trozos:
        p['en'] = round(t, 4)
        t += p['n'] / FPS
    print(len(trozos), 'trozos,', round(t, 2), 's')
    json.dump(trozos, open(D + 'trozos.json', 'w'), indent=1, ensure_ascii=False)

    # voz: muestras exactas por trozo, con fundidos de 5 ms en cada unión
    voz = []
    fd = int(0.005 * SR)
    rampa = np.linspace(0, 1, fd)[:, None]
    for p in trozos:
        a = audios[p['c']]
        s0 = round(p['a'] * SR)
        n = p['n'] * (SR // FPS)
        x = a[s0:s0 + n].astype(float)
        if len(x) < n:
            x = np.vstack([x, np.zeros((n - len(x), x.shape[1]))])
        x[:fd] *= rampa
        x[-fd:] *= rampa[::-1]
        voz.append(x)
    voz = np.vstack(voz).astype(np.int16)
    w = wave.open(D + 'base.wav', 'w')
    w.setnchannels(voz.shape[1]); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes(voz.tobytes()); w.close()

    if os.environ.get('SOLO_VOZ'):
        return
    # imagen: cada trozo con su número exacto de fotogramas, todo en una sola
    # pasada (sin trozos intermedios en disco) y la voz en el mismo archivo
    cmd = ['ffmpeg', '-v', 'error', '-y']
    for p in trozos:
        cmd += ['-threads', '2', '-ss', f"{p['a']:.4f}", '-t', f"{p['n'] / FPS + 0.2:.4f}", '-i', f"{D}c{p['c']}.mov"]
    # voz normalizada a -14 LUFS (loudnorm lineal: misma longitud, sin desplazamiento)
    cmd += ['-i', D + 'base_n.wav']
    fil = ''.join(f"[{k}:v]fps=30,trim=end_frame={p['n']},setpts=PTS-STARTPTS,format=yuv420p[v{k}];" for k, p in enumerate(trozos))
    fil += ''.join(f'[v{k}]' for k in range(len(trozos))) + f'concat=n={len(trozos)}:v=1:a=0[v]'
    cmd += ['-filter_complex', fil, '-map', '[v]', '-map', f'{len(trozos)}:a', '-threads', '4',
            '-c:v', 'libx264', '-preset', 'fast', '-crf', '20', '-g', '30', '-pix_fmt', 'yuv420p',
            '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', OUT + 'base.mp4']
    subprocess.run(cmd, check=True)
    print('BASE_OK')


if __name__ == '__main__':
    main()
