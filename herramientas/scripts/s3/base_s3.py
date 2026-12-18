#!/usr/bin/env python3
"""Base limpia del guion 3 (Camino Inglés: Ferrol or A Coruña, Hilary).

Cuatro brutos (c1.mov a c4.mov, 1080p60) con sus transcripciones de Whisper.
Se eligen las tomas buenas en el orden del guion, se cortan en silencios reales
(energía del audio, no los tiempos de Whisper) y se acortan las pausas largas.

Sincronía de labios (CLAUDE.md): imagen y voz se cortan por separado pero con
los MISMOS límites, cuantizados a fotogramas de 30 fps. La imagen de cada trozo
tiene exactamente N fotogramas y su voz exactamente N * 1600 muestras (48 kHz),
así no hay deriva por mucho que se junten trozos.

Uso: base_s3.py            (deja video/public/s3/base.mp4 y trozos.json)
"""
import json
import os
import subprocess
import wave

import numpy as np

D = '/home/user/trabajo/s3/'
OUT = '/home/user/GENERADOR-DE-VIDEOS-RRSS/video/public/s3/'
SEG = D + 'seg/'
SR = 48000
FPS = 30
SIL_DB = -50.0
PAUSA_MAX = 0.8    # s de silencio dentro de una toma a partir de los que se acorta
PAUSA_DEJA = 0.40
ANTES, DESPUES = 0.10, 0.25

# (bruto, primera palabra, última palabra, nota[, (inicio, fin) fijos]): tiempos de Whisper del bruto.
# Los fijos (medidos en la energía del audio) mandan sobre inicio()/fin() cuando dos frases van pegadas.
TOMAS = [
    (1, 0.90, 61.40, 'gancho + Ferrol o A Coruña'),
    (1, 63.76, 79.60, 'por qué inglés (hasta "walking on to Santiago")', (None, 80.25)),
    (1, 82.14, 83.26, '"That\'s how it got its name": la segunda vez, que cierra la frase; la primera va pegada', (82.11, 83.45)),
    (1, 92.56, 98.88, 'UK o Irlanda (tercera toma)'),
    (1, 101.24, 115.42, 'nuevo en el Camino'),
    (1, 116.66, 163.16, 'etapas 1 a 3'),
    (2, 0.96, 13.02, 'etapa 4 (segunda toma)'),
    (2, 23.24, 39.48, 'etapa 5 hasta la catedral (segunda toma)'),
    (2, 50.08, 61.14, 'botafumeiro'),
    (2, 77.48, 97.10, 'tres razones (segunda toma)'),
    (2, 99.20, 108.52, 'dónde dormir'),
    (2, 117.22, 155.96, 'primero en llegar... cómo ayudamos'),
    (3, 1.16, 27.10, 'parte honesta (segunda toma)'),
    (3, 31.00, 51.80, 'cuántos días (acaba en "A Coruña")'),
    (3, 53.58, 73.62, 'desde "about 45 minutes" (sin el A Coruña repetido)... traslado'),
    (3, 75.60, 95.32, 'forma física'),
    (3, 97.28, 130.58, 'cuándo ir y comida'),
    (3, 132.26, 149.64, 'para quién es'),
    (3, 151.74, 167.78, 'antes de ir'),
    (4, 2.68, 6.94, '¿en una semana?'),
    (4, 7.20, 62.12, 'preguntas y tu turno'),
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


PAL = {i: json.load(open(f'{D}c{i}.json')) for i in range(1, 5)}


def q(x):
    return round(x * FPS) / FPS


def main():
    os.makedirs(SEG, exist_ok=True)
    os.makedirs(OUT, exist_ok=True)
    trozos = []
    audios = {}
    for k, (c, a, b, nota, *fijo) in enumerate(TOMAS):
        if c not in audios:
            audios[c] = cargar(c)
        r = energia(audios[c])
        a2, b2 = inicio(r, a), fin(r, b)
        if fijo:
            a2 = fijo[0][0] if fijo[0][0] is not None else a2
            b2 = fijo[0][1] if fijo[0][1] is not None else b2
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
