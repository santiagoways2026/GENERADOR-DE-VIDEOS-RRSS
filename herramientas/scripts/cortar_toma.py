"""Corta una toma hablada a cámara: se queda con los tramos buenos y quita
los silencios entre frases.

Uso: cortar_toma.py bruto.MOV palabras.json tramos.json salida
  palabras.json  [[ini, fin, "palabra"], ...] de faster-whisper sobre el bruto
  tramos.json    [[ini, fin], ...] en segundos del bruto: las frases que valen
Escribe salida.mp4 (1080x1920, con su audio) y salida.json (voz con
palabras en tiempos del vídeo cortado, para los subtítulos).

Dentro de cada tramo, los silencios de más de 0,3 s se quitan: solo queda la voz.
"""
import json, subprocess, sys
import numpy as np

bruto, fpal, ftramos, salida = sys.argv[1:5]
W = json.load(open(fpal))
tramos = json.load(open(ftramos))
SR = 16000
a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", bruto, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                                 capture_output=True, check=True).stdout, np.float32)
env = np.sqrt(np.convolve(a ** 2, np.ones(160) / 160, "same"))
bajo = 0.1 * np.percentile(env, 80)

def arranque(t):
    i = int(t * SR)
    while i > 0 and env[max(0, i - 80):i].max() > bajo:
        i -= 80
    return i / SR

def final(t):
    i = int(t * SR)
    while i < len(env) - 80 and env[i:i + 80].max() > bajo:
        i += 80
    return i / SR

keep, segmentos = [], []
for t0, t1 in tramos:
    ws = [w for w in W if w[1] > t0 + 0.1 and w[1] <= t1 + 0.05]
    if not ws:
        continue
    # Trozos de habla continua dentro del tramo.
    trozos = [[ws[0]]]
    for w in ws[1:]:
        if w[0] - trozos[-1][-1][1] > 0.3:
            trozos.append([w])
        else:
            trozos[-1].append(w)
    pal = []
    for j, tr in enumerate(trozos):
        x = max(arranque(tr[0][0]) - 0.03, keep[-1][1] if keep else 0)
        if j == 0:
            x = max(x, t0)  # el inicio del tramo manda: no entra lo de antes
        y = final(tr[-1][1]) + 0.06
        keep.append([x, y, tr])
    segmentos.append(len(keep))

# Tiempos en el vídeo cortado.
out, acc, k0 = [], 0.0, 0
for fin_seg in segmentos:
    pal = []
    for x, y, tr in keep[k0:fin_seg]:
        for w in tr:
            pal.append({"t": w[2], "ini": round(acc + max(0, w[0] - x), 3), "fin": round(acc + min(y, w[1]) - x, 3)})
        acc += y - x
    out.append({"voz": " ".join(p["t"] for p in pal), "clave": [], "ini": pal[0]["ini"], "fin": pal[-1]["fin"], "palabras": pal})
    k0 = fin_seg

# Corte con fundidos de 15 ms en el audio para que no haya chasquidos.
partes, n = [], len(keep)
for i, (x, y, _) in enumerate(keep):
    partes.append(f"[0:v]trim={x:.3f}:{y:.3f},setpts=PTS-STARTPTS[v{i}];"
                  f"[0:a]atrim={x:.3f}:{y:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.015,afade=t=out:st={y - x - 0.015:.3f}:d=0.015[a{i}];")
fc = "".join(partes) + "".join(f"[v{i}][a{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=1[v][a];" \
     "[v]scale=1080:1920:flags=lanczos,unsharp=5:5:0.6,fps=30,format=yuv420p[vo]"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", bruto, "-filter_complex", fc, "-map", "[vo]", "-map", "[a]",
                "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-c:a", "pcm_s16le", salida + ".mov"], check=True)
dur = round(acc, 3)
json.dump({"duracion": dur, "segmentos": out}, open(salida + ".json", "w"), ensure_ascii=False, indent=1)
print(f"{n} trozos, {dur} s")
