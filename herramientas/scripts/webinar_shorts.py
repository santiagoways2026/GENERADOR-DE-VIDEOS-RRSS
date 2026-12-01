#!/usr/bin/env python3
"""Prepara los shorts verticales del webinar Holy Year 2027.

Uso: webinar_shorts.py <id> [<id> ...]   (o "todos")

Para cada short de SHORTS:
  1. Ajusta la entrada y la salida de cada tramo al audio (silencio real; el
     final, 0,25 s después de la última palabra medida en la energía).
  2. Corta el tramo del vídeo del webinar a vertical, centrado en Nahema, con
     su propia voz, en video/public/wshorts/.
  3. Transcribe el tramo con faster-whisper medium.en para los subtítulos.
  4. Cubre con recursos del Camino los momentos en que el webinar muestra una
     diapositiva a pantalla completa (Nahema no está en plano).
  5. Escribe la entrada en video/src/paula/webinar_shorts.json, que reutiliza
     la composición de los shorts de Paula (ShortPaula).

Los tiempos son del vídeo entregado (webinar-holy-year-2027-youtube.mp4).
"""
import json
import os
import re
import subprocess
import sys

import numpy as np

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
FUENTE = os.path.join(RAIZ, "video/out/entrega/webinar-holy-year-2027-youtube.mp4")
PUBLIC = os.path.join(RAIZ, "video/public")
SALIDA_JSON = os.path.join(RAIZ, "video/src/paula/webinar_shorts.json")
CAMARA = "/home/user/trabajo/wshorts/camara.json"  # detección de plano / diapositiva
FPS = 30
# Recorte vertical: Nahema está hacia x = 790 en el plano 1920x1080.
RECORTE = "crop=608:1080:486:0,scale=1080:1920:flags=lanczos,setsar=1"

CATEDRAL = ["dji/IMG_5543.mp4@1", "dji/IMG_5542.mp4@0", "cesar/v24.mp4@0", "dji/IMG_5543.mp4@9", "cesar/v122.mp4@0", "dji/IMG_5543.mp4@16"]
CAMINO = ["cesar/v115.mp4@0", "cesar/v182.mp4@0", "cesar/v69.mp4@0", "cesar/v113.mp4@0", "cesar/v192.mp4@0", "cesar/v58.mp4@0", "cesar/v81.mp4@0", "cesar/v116.mp4@0"]
PUEBLOS = ["cesar/v09.mp4@0", "cesar/v57.mp4@0", "cesar/v05.mp4@0", "cesar/v189.mp4@0", "dji/IMG_5440.mp4@0", "cesar/v77.mp4@0"]
GENTE = ["cesar/v198.mp4@0", "cesar/v69.mp4@0", "cesar/v107.mp4@0", "cesar/v106.mp4@0", "cesar/v196.mp4@0"]

# Sin cierre añadido (decisión de Paula): cada short acaba en la frase de
# remate de su propio tramo, 0,25 s después de la última palabra.
CIERRES = {}
CIERRE = []

SHORTS = {
    "w01-puerta-santa": {
        "tramos": [[171.5, 177.4], [189.5, 215.2]],
        "titulo": ["A door that only", "[opens] in a", "Holy Year"],
        "pool": CATEDRAL,
        "cartelas": [["centuries", 4.5, "Sealed with a stone wall", "The Holy Door"], ["silver", 4.5, "Three strikes", "With a silver hammer"]],
    },
    "w02-por-que-2027": {
        "tramos": [[216.4, 235.3], [248.4, 273.3]],
        "titulo": ["Why 2027 is a", "[Holy Year]"],
        "pool": CATEDRAL,
        "cartelas": [["July", 4.5, "St James' Day", "25 July on a Sunday"], ["calendar", 6.0, "Next Holy Years", "2032 · 2038 · 2049"]],
    },
    "w03-botafumeiro": {
        "tramos": [[284.5, 315.9]],
        "titulo": ["The [Botafumeiro],", "explained"],
        "pool": CATEDRAL,
        "cartelas": [["weighing", 4.5, "Silver incense burner", "Over 50 kg"]],
    },
    "w04-holy-year-2010": {
        "tramos": [[342.2, 394.6]],
        "titulo": ["What happened in", "the last [Holy Year]"],
        "pool": GENTE + CAMINO,
        "cartelas": [["twice", 4.5, "2010 vs 2009", "Almost twice the pilgrims"], ["sports", 4.5, "Sarria, July 2010", "Two sports halls opened"]],
    },
    "w05-pueblos-pequenos": {
        "tramos": [[404.1, 458.5]],
        "titulo": ["Why rooms [run out]", "on the Camino"],
        "pool": PUEBLOS,
        "cartelas": [["seven", 4.5, "Family-run guesthouses", "6 or 7 rooms"], ["private", 4.5, "Every stage", "Private room and bathroom"]],
    },
    "w06-ambiente-o-tranquilidad": {
        "tramos": [[497.4, 500.7], [507.6, 533.2], [538.2, 559.3]],
        "titulo": ["Lively or quiet?", "[Pick your Camino]"],
        "pool": CAMINO + GENTE,
        "cartelas": [["French", 5.0, "Lively", "French and Portuguese Ways"], ["English", 5.0, "Quiet", "English, Primitivo, Northern"]],
    },
    "w07-cuatro-estaciones": {
        "tramos": [[596.6, 640.8]],
        "titulo": ["The Camino in", "[four seasons]"],
        "pool": ["brutos/campo-flores.mp4@0", "cesar/v115.mp4@0", "cesar/v99.mp4@0", "cesar/v118.mp4@0", "cesar/v182.mp4@0"],
        "cartelas": [["spring", 3.5, "Spring", "Green fields, gentle temperatures"], ["Summer", 3.5, "Summer", "Long days, local fiestas"], ["Autumn", 3.5, "Autumn", "Golden light, grape harvest"], ["Winter", 3.5, "Winter", "Quiet paths, a fireplace"]],
    },
    "w08-conciertos": {
        "tramos": [[682.0, 693.1], [710.7, 745.5]],
        "titulo": ["They all played", "[the Holy Year]"],
        "pool": ["xacobeo/stock/multitud-calle.mp4@0", "dji/IMG_5543.mp4@3", "xacobeo/stock/catedral-siluetas.mp4@0", "cesar/v198.mp4@0", "xacobeo/stock/brindis.mp4@0"],
        "cartelas": [["Rolling", 5.5, "Previous Holy Years", "Stones · Springsteen · Dylan"], ["Imagine", 5.0, "And more", "Imagine Dragons · Muse"]],
    },
    "w09-conciertos-2027": {
        "tramos": [[746.8, 789.5]],
        "titulo": ["Holy Year 2027:", "[who's confirmed]"],
        "pool": CATEDRAL,
        "cartelas": [["Rufus", 5.0, "12 March 2027", "Rufus Wainwright"], ["Camilo", 4.0, "16 April 2027", "Michel Camilo"], ["organ", 5.0, "Inside the cathedral", "Bach Compostela"]],
    },
    "w10-llegar-a-santiago": {
        "tramos": [[923.0, 954.3]],
        "titulo": ["Arriving in", "[Santiago]"],
        "pool": CATEDRAL,
        "cartelas": [],
    },
    "w11-epoca-tranquila": {
        "tramos": [[1147.8, 1181.12]],
        "titulo": ["The quietest time", "to walk [in 2027]"],
        "pool": CAMINO,
        "cartelas": [["winter", 4.0, "Quietest", "Winter"], ["route", 4.5, "Or a quieter route", "English or Primitivo Way"]],
    },
    "w12-mes-mas-gente": {
        "tramos": [[1215.2, 1244.5]],
        "titulo": ["The [busiest month]", "on the Camino"],
        "pool": GENTE,
        "cartelas": [["September", 4.0, "Busiest month", "September"], ["July", 4.0, "Holy Year 2027", "Around 25 July"]],
    },
    "w13-entrenar": {
        "tramos": [[1407.2, 1441.3]],
        "titulo": ["Do you need to", "[train] for the Camino?"],
        "pool": CAMINO,
        "cartelas": [["shoes", 4.5, "Train with", "Your shoes and backpack"]],
    },
    "w14-efectivo-propinas": {
        "tramos": [[1620.0, 1650.6]],
        "titulo": ["Cash or card", "[on the Camino?]"],
        "pool": PUEBLOS,
        "cartelas": [["euros", 4.0, "Tip", "Carry some euros"], ["gratuities", 3.5, "In Spain", "No tipping culture"]],
    },
    "w15-perderse": {
        "tramos": [[1304.6, 1330.6]],
        "titulo": ["Do you need", "a [guide]?"],
        "pool": ["dji/DJI_20260929090406_0053_D.mp4@1", "cesar/v113.mp4@0", "cesar/v117.mp4@0"],
        "cartelas": [["self", 4.5, "Our Caminos", "Self-guided"], ["app", 4.5, "Included", "App with real-time map"]],
    },
}


def sh(*a, **k):
    return subprocess.run(["nice", "-n", "19", *a], check=True, **k)


def rms(a, d):
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{a:.3f}", "-t", f"{d:.3f}", "-i", FUENTE, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(pcm, np.int16).astype(float) / 32768
    k = 160
    n = len(x) // k
    return 20 * np.log10(np.sqrt((x[: n * k].reshape(n, k) ** 2).mean(1)) + 1e-9)


_PAL = None


def fin_de_palabra(b):
    """Los tramos se anotan con el inicio de su última palabra; devuelve su final
    según Whisper (que lo da pronto, por eso luego se busca el silencio real).
    Sin esto, el corte caía en una pausa dentro de la palabra ("20 | 27")."""
    global _PAL
    if _PAL is None:
        d = json.load(open("/home/user/trabajo/yt/tr.json"))
        _PAL = [w for seg in d["segs"] for w in seg["w"]]
    cerca = [w for w in _PAL if abs(w[0] - b) < 0.12]
    return max(cerca[0][1], b + 0.2) if cerca else b + 0.3


def ajustar(a, b, ultimo):
    """Entrada en el silencio previo; salida en el primer silencio real después
    del final de la última palabra."""
    b = fin_de_palabra(b)
    r = rms(a - 1.0, b - a + 3.0)
    t = lambda i: a - 1.0 + i / 100
    um = -50.0
    i = 100
    while i > 40 and not (r[i - 12:i] < um).all():
        i -= 1
    ini = t(i) - 0.06
    j = int((b - a + 1.0) * 100)
    while j < len(r) - 15 and not (r[j:j + 15] < um).all():
        j += 1
    fin = t(j) + (0.25 if ultimo else 0.12)
    return ini, fin


_modelo = None


def palabras(f, desfase):
    global _modelo
    from faster_whisper import WhisperModel
    if _modelo is None:
        _modelo = WhisperModel("medium.en", device="cpu", compute_type="int8", cpu_threads=2)
    # Temperatura fija: con las reintentos a más temperatura se quedaba colgado en algún tramo.
    segs, _ = _modelo.transcribe(f, word_timestamps=True, condition_on_previous_text=False, temperature=0.0, beam_size=5)
    out = []
    for s in segs:
        for w in s.words:
            out.append({"t": w.word.strip(), "en": round(w.start + desfase, 2), "fin": round(w.end + desfase, 2)})
    return out


ARREGLOS = {r"\bNaema\b": "Nahema", r"\bSaria\b": "Sarria", r"\bnaff\b": "nave", r"\brobe\b": "rope", r"\bholy\b": "Holy",
            r"\bcamino\b": "Camino", r"\bJacoveo\b": "Xacobeo", r"\bObradorio\b": "Obradoiro", r"\bMichael\b": "Michel", r"\bMaikel\b": "Michel", r"\bCamillo\b": "Camilo", r"\bFilharmonica\b": "Filharmonía",
            r"^muses,$": "Muse,", r"\bBack\b": "Bach", r"\bChetnas\b": "chestnuts", r"\bfaquette\b": "façade"}


def arreglar(t):
    for a, b in ARREGLOS.items():
        t = re.sub(a, b, t)
    return t


def camara():
    c = json.load(open(CAMARA))
    return c["t0"], c["fps"], c["on"]


def fuera_de_plano(a, b):
    """Intervalos (en tiempo de la fuente) sin Nahema en plano dentro de [a, b]."""
    t0, cf, on = camara()
    out, ini = [], None
    k0, k1 = int((a - t0) * cf), int((b - t0) * cf) + 1
    for k in range(max(0, k0), min(len(on), k1)):
        t = t0 + k / cf
        if not on[k] and ini is None:
            ini = t
        if on[k] and ini is not None:
            out.append((ini, t))
            ini = None
    if ini is not None:
        out.append((ini, b))
    return [(max(a, x), min(b, y)) for x, y in out if min(b, y) - max(a, x) > 0.3]


def duracion(src):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", os.path.join(PUBLIC, src)], capture_output=True, text=True).stdout)


def construir(sid):
    s = SHORTS[sid]
    os.makedirs(os.path.join(PUBLIC, "wshorts"), exist_ok=True)
    planos, recursos, pal, en = [], [], [], 0.0
    pool = list(s["pool"])
    usados = 0
    tramos = [list(t) for t in s["tramos"]] + [CIERRES[c] for c in CIERRE]
    for k, t in enumerate(tramos):
        a, b = t[0], t[1]
        ini, fin = ajustar(a, b, k == len(tramos) - 1)
        if len(t) > 2 and t[2] == "fijo":
            fin = b
        n = round((fin - ini) * FPS)
        d = n / FPS
        src = f"wshorts/{sid}-{k}.mp4"
        dst = os.path.join(PUBLIC, src)
        sh("ffmpeg", "-v", "error", "-y", "-ss", f"{ini:.3f}", "-i", FUENTE, "-t", f"{d:.4f}", "-vf", f"fps={FPS},{RECORTE}", "-frames:v", str(n),
           "-af", f"aresample=48000,apad,atrim=0:{d:.4f}", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "192k", "-threads", "2", dst)
        wav = f"/home/user/trabajo/wshorts/{sid}-{k}.wav"
        sh("ffmpeg", "-v", "error", "-y", "-i", dst, "-ac", "1", "-ar", "16000", wav)
        pal += [dict(p, t=arreglar(p["t"])) for p in palabras(wav, en)]
        planos.append({"src": src, "desde": 0, "dur": round(d, 3), "en": round(en, 3), "zoom": 1.0 if k % 2 == 0 else 1.06})
        # Diapositivas a pantalla completa: se tapan con recursos del Camino.
        for x, y in fuera_de_plano(ini, fin):
            t = x - ini + en
            resto = y - x + 0.15
            intentos = 0
            while resto > 0.2:
                # Un resto corto alarga el recurso anterior si va pegado; si
                # no, se cubre igual. Antes se quedaba en bucle buscando un
                # clip de 0,6 s que nunca cabía.
                if resto < 0.6 and recursos and abs(recursos[-1]["en"] + recursos[-1]["dur"] - t) < 0.01:
                    recursos[-1]["dur"] = round(recursos[-1]["dur"] + resto, 3)
                    break
                clip = pool[usados % len(pool)]
                usados += 1
                intentos += 1
                c, desde = clip.split("@")
                dmax = duracion(c) - float(desde) - 0.1
                dd = min(resto, dmax, 4.0)
                if dd < min(0.6, resto) and intentos <= len(pool):
                    continue
                recursos.append({"en": round(t, 3), "dur": round(dd, 3), "src": c, "desde": float(desde)})
                t += dd
                resto -= dd
        en += d
    total = round(en, 3)
    cartelas = []
    for clave, dur, ante, principal in s["cartelas"]:
        m = [p for p in pal if clave.lower() in p["t"].lower()]
        if not m:
            print(f"  ! {sid}: no encuentro '{clave}'")
            continue
        t0 = max(m[0]["en"], 3.6)  # nunca encima del titular del principio (3,4 s)
        if cartelas and t0 < cartelas[-1]["en"] + cartelas[-1]["dur"]:
            t0 = cartelas[-1]["en"] + cartelas[-1]["dur"] + 0.1
        cartelas.append({"en": round(t0, 2), "dur": min(dur, round(total - t0 - 0.3, 2)), "principal": principal, "secundaria": ante})
    entrada = {
        "id": sid,
        "titulo": [l.replace("[", "").replace("]", "") for l in s["titulo"]],
        "tituloCaja": s["titulo"],
        "duracion": total,
        "finVoz": total,
        "planos": planos,
        "recursos": recursos,
        "palabras": pal,
        "cartelas": cartelas,
        "musica": {"src": "musica/chill_Backbay_Lounge.mp3", "vol": 0},
        "sinCierre": True,
        "cartelasTop": 230,
    }
    datos = json.load(open(SALIDA_JSON)) if os.path.exists(SALIDA_JSON) else []
    datos = [e for e in datos if e["id"] != sid] + [entrada]
    datos.sort(key=lambda e: e["id"])
    json.dump(datos, open(SALIDA_JSON, "w"), ensure_ascii=False, indent=1)
    print(f"{sid}: {total:.1f} s, {len(planos)} tramos, {len(recursos)} recursos, {len(cartelas)} cartelas")


if __name__ == "__main__":
    ids = list(SHORTS) if sys.argv[1:] == ["todos"] else sys.argv[1:]
    for i in ids:
        construir(i)
