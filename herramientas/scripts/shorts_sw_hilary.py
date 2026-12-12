#!/usr/bin/env python3
"""Shorts verticales del vídeo 1 de Hilary con la plantilla Portomarín (ShortSW).

Copia de hilary_shorts.py: mismas frases, ahora con 14 shorts, mapas verticales
y titulares de tres líneas. Escribe video/src/shorts/shorts_sw.json.


Uso: hilary_shorts.py <id> [<id> ...]   (o "todos")

Para cada short de SHORTS:
  1. Busca cada tramo por sus frases en la transcripción del vídeo limpio
     (palabras_final.json) y ajusta entrada y salida al silencio real del
     audio; el final, 0,25 s después de la última palabra.
  2. Corta el tramo del vídeo limpio a vertical, centrado en Hilary, con su
     propia voz, en video/public/hshorts/.
  3. Los subtítulos salen de la misma transcripción (con los topónimos bien
     escritos); no hace falta volver a pasar Whisper.
  4. Los recursos y mapas son los del montaje de YouTube (v1-recursos.json)
     que caen dentro del tramo, a pantalla completa.
  5. Escribe la entrada en video/src/paula/hilary_shorts.json, que reutiliza
     la composición de los shorts (ShortPaula).
"""
import json
import os
import re
import subprocess
import sys

import numpy as np

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PUBLIC = os.path.join(RAIZ, "video/public")
FUENTE = os.path.join(PUBLIC, "hilary1/base/limpio.mp4")
PALABRAS = "/home/user/trabajo/hil1/palabras_final.json"
MONTAJE = os.path.join(RAIZ, "video/src/hilary/v1-recursos.json")
SALIDA_JSON = os.path.join(RAIZ, "video/src/shorts/shorts_sw.json")
FPS = 30
# Hilary está hacia x = 1040 en el plano 1920x1080.
RECORTE = "crop=608:1080:736:0,scale=1080:1920:flags=lanczos,setsar=1"

# Topónimos y nombres que Whisper escribe mal. Secuencias de palabras
# (minúsculas, sin puntuación) -> texto correcto.
ARREGLOS = [
    ("olla", "Oia"), ("cabo cierro", "Cabo Silleiro"), ("theas islands", "Cíes Islands"), ("to villa", "to Vigo"), ("center of river", "Douro River"),
    ("pavua de verzim", "Póvoa de Varzim"), ("eshpusend", "Esposende"),
    ("pavua da verzine", "Póvoa de Varzim"), ("ávua de varzim", "Póvoa de Varzim"), ("povoa de varzim", "Póvoa de Varzim"),
    ("eshpusend", "Esposende"), ("viana de castello", "Viana do Castelo"), ("viana do castello", "Viana do Castelo"),
    ("villa prea de ancora", "Vila Praia de Âncora"), ("aguarda", "A Guarda"), ("aguada", "A Guarda"),
    ("in camino you cross", "In Caminha, you cross"), ("oya", "Oia"), ("cabo sierro", "Cabo Silleiro"), ("thies", "Cíes"),
    ("biona", "Baiona"), ("bayona", "Baiona"), ("vio", "Vigo"), ("arcadé", "Arcade"), ("arquide", "Arcade"),
    ("redondella", "Redondela"), ("redadella", "Redondela"), ("me and", "meet in"), ("ponte vedra", "Pontevedra"),
    ("ponte sempayo", "Ponte Sampaio"), ("caldera de re", "Caldas de Reis"), ("caldera", "Caldas"), ("padron", "Padrón"),
    ("durham", "Douro"), ("santa luizia", "Santa Luzia"), ("mignon", "Miño"), ("balacao", "bacalhau"), ("tata", "tarta"),
    ("albarino", "Albariño"), ("buon", "Buen"), ("alberge", "Albergues"), ("tui", "Tui"), ("compostela", "Compostela"),
    ("pilgrims credential", "pilgrim's credential"), ("camino's", "Caminos"),
]

MAPAS_V = {
    "hilary1/mapas/costa-completa.mp4": "hilary1/mapas-v/costa.mp4",
    "hilary1/mapas/costa-seguimiento.mp4": "hilary1/mapas-v/costa.mp4",
    "hilary1/mapas/costa-baiona.mp4": "hilary1/mapas-v/baiona.mp4",
    "hilary1/mapas/caminos-sin-titulo.mp4": None,
}

# Recursos que no funcionan en vertical (fotos panorámicas o tarjetas con texto).
SIN_VERTICAL = {"v60.mp4"}

# Cada tramo: [frase de inicio, frase de fin] (la frase de fin incluida).
SHORTS = {
    "h01-error-albergue": {
        "tramos": [
            [
                "a lot of people think",
                "carry a heavy backpack"
            ]
        ],
        "titulo": [
            "The [#1 mistake]",
            "on the Coastal",
            "Camino"
        ],
        "cartelas": [
            [
                "served",
                4.5,
                "Public albergues",
                "First come, first served"
            ],
            [
                "advance",
                4.5,
                "The other way",
                "Hotels booked in advance"
            ]
        ]
    },
    "h02-porto-o-baiona": {
        "tramos": [
            [
                "so you really have two options",
                "not a race"
            ]
        ],
        "titulo": [
            "Porto or Baiona?",
            "[Two ways]",
            "to walk it"
        ],
        "cartelas": [
            [
                "260",
                4.5,
                "From Porto",
                "260 km · 12 walking days"
            ],
            [
                "120",
                4.5,
                "From Baiona",
                "120 km · 6 walking days"
            ]
        ]
    },
    "h03-compostela": {
        "tramos": [
            [
                "new to the camino",
                "receive the compostela"
            ],
            [
                "if you can walk four",
                "you can do this"
            ]
        ],
        "titulo": [
            "How to get",
            "your [Compostela]",
            "(no athlete needed)"
        ],
        "cartelas": [
            [
                "100",
                4.5,
                "To get the Compostela",
                "Last 100 km, 2 stamps a day"
            ]
        ]
    },
    "h04-lo-que-nadie-cuenta": {
        "tramos": [
            [
                "now the honest part",
                "part of the story"
            ]
        ],
        "titulo": [
            "5 honest things",
            "[nobody tells you]",
            "about the coast"
        ],
        "cartelas": [
            [
                "stronger",
                2.2,
                "First",
                "The sun"
            ],
            [
                "second",
                3.0,
                "Second",
                "The wind"
            ],
            [
                "boat",
                3.5,
                "Third",
                "The boat at Caminha"
            ],
            [
                "31",
                3.5,
                "Fourth",
                "A Guarda to Baiona, 31 km"
            ],
            [
                "rain",
                3.0,
                "Fifth",
                "The rain"
            ]
        ]
    },
    "h05-zapatillas-nuevas": {
        "tramos": [
            [
                "walk a little in the weeks",
                "adapted to your pace"
            ]
        ],
        "titulo": [
            "Never walk",
            "the Camino in",
            "[brand new shoes]"
        ],
        "cartelas": [
            [
                "socks",
                5.0,
                "Pack",
                "Socks, blister kit, rain jacket"
            ]
        ]
    },
    "h06-sin-mochila": {
        "tramos": [
            [
                "you don't need to carry a heavy backpack",
                "knees will thank you"
            ]
        ],
        "titulo": [
            "Walk the Camino",
            "[without carrying]",
            "your backpack"
        ],
        "cartelas": [
            [
                "reception",
                4.5,
                "Luggage transfer",
                "Hotel to hotel"
            ]
        ]
    },
    "h07-mejor-epoca": {
        "tramos": [
            [
                "spring is the most beautiful",
                "the time that fits you"
            ]
        ],
        "titulo": [
            "The best time",
            "of year to walk",
            "[the Camino]"
        ],
        "cartelas": [
            [
                "spring",
                3.0,
                "Spring",
                "Green and mild"
            ],
            [
                "summer",
                3.0,
                "Summer",
                "Lively, long days"
            ],
            [
                "autumn",
                3.0,
                "Autumn",
                "Quieter, softer"
            ],
            [
                "winter",
                3.0,
                "Winter",
                "Real peace"
            ]
        ]
    },
    "h08-comida": {
        "tramos": [
            [
                "as for food",
                "very fair price"
            ]
        ],
        "titulo": [
            "What to eat on",
            "the [Portuguese]",
            "Camino"
        ],
        "cartelas": [
            [
                "portugal",
                4.0,
                "Portugal",
                "Bacalhau, sardines, pastel de nata"
            ],
            [
                "galicia",
                4.0,
                "Galicia",
                "Octopus, empanada, Albariño"
            ]
        ]
    },
    "h09-dudas": {
        "tramos": [
            [
                "will i get lost",
                "very few of them feel lonely"
            ],
            [
                "do i need spanish",
                "village bars"
            ]
        ],
        "titulo": [
            "Will I get",
            "[lost] on",
            "the Camino?"
        ],
        "cartelas": [
            [
                "yellow",
                4.5,
                "Follow",
                "Yellow arrows and markers"
            ],
            [
                "card",
                4.0,
                "Card or cash?",
                "Card almost everywhere"
            ]
        ]
    },
    "h10-barco-a-espana": {
        "tramos": [
            [
                "stage 5",
                "split it in two for you"
            ]
        ],
        "titulo": [
            "The day you",
            "cross into Spain",
            "[by boat]"
        ],
        "cartelas": [
            [
                "tide",
                4.5,
                "Tip",
                "Check the boat times the day before"
            ]
        ]
    },
    "h11-las-12-etapas": {
        "tramos": [
            [
                "stage 1",
                "stay there for a while"
            ]
        ],
        "titulo": [
            "All [12 stages]",
            "of the Portuguese",
            "Coastal Camino"
        ],
        "etapas": True,
        "mapa": "hilary1/mapas-v/costa.mp4"
    },
    "h12-porto-a-baiona": {
        "tramos": [
            [
                "stage 1",
                "split it in two for you"
            ]
        ],
        "titulo": [
            "From Porto",
            "to Baiona:",
            "[stages 1 to 6]"
        ],
        "etapas": True,
        "mapa": "hilary1/mapas-v/costa.mp4"
    },
    "h13-baiona-santiago": {
        "tramos": [
            [
                "and this is where the short route begins",
                "stay there for a while"
            ]
        ],
        "titulo": [
            "Baiona to Santiago:",
            "[the last 120 km]",
            "stages 7 to 12"
        ],
        "etapas": True,
        "mapa": "hilary1/mapas-v/baiona.mp4"
    },
    "h14-12-etapas-60s": {
        "tramos": [
            [
                "this is the portuguese coastal camino",
                "portuguese coastal camino"
            ],
            [
                "stage 1",
                "around 31 kilometers"
            ],
            [
                "stage 2",
                "around 20 kilometers"
            ],
            [
                "stage 3",
                "around 25 kilometers"
            ],
            [
                "stage 4",
                "around 18 km"
            ],
            [
                "stage 5",
                "around 13 km"
            ],
            [
                "stage 6",
                "around 31 kilometers"
            ],
            [
                "stage seven",
                "around 25 kilometers"
            ],
            [
                "stage eight",
                "around 23 kilometers"
            ],
            [
                "stage 9",
                "around 12 kilometers"
            ],
            [
                "stage 10",
                "around 22 kilometers"
            ],
            [
                "stage 11",
                "around 19 kilometers"
            ],
            [
                "stage 12",
                "the most emotional day"
            ]
        ],
        "titulo": [
            "The 12 stages",
            "in [60 seconds]",
            "Porto to Santiago"
        ],
        "etapas": True,
        "mapa": "hilary1/mapas-v/costa.mp4"
    }
}

# Fichas de etapa para los shorts de etapas: (número, tramo, km).
ETAPAS = [
    ("1", "Porto → Póvoa de Varzim", "31 km"), ("2", "Póvoa de Varzim → Esposende", "20 km"),
    ("3", "Esposende → Viana do Castelo", "25 km"), ("4", "Viana do Castelo → Vila Praia de Âncora", "18 km"),
    ("5", "Vila Praia de Âncora → A Guarda", "13 km"), ("6", "A Guarda → Baiona", "31 km"),
    ("7", "Baiona → Vigo", "25 km"), ("8", "Vigo → Arcade", "23 km"), ("9", "Arcade → Pontevedra", "12 km"),
    ("10", "Pontevedra → Caldas de Reis", "22 km"), ("11", "Caldas de Reis → Padrón", "19 km"), ("12", "Padrón → Santiago", "25 km"),
]


def sh(*a, **k):
    return subprocess.run(["nice", "-n", "19", *a], check=True, **k)


W = json.load(open(PALABRAS))
NUM = {"one": "1", "two": "2", "three": "3", "four": "4", "five": "5", "six": "6", "seven": "7", "eight": "8", "nine": "9", "ten": "10", "eleven": "11", "twelve": "12", "km": "kilometers"}


def norm(x):
    x = re.sub(r"[^\w'é]", "", x.lower())
    return NUM.get(x, x)


NORM = [norm(w[2]) for w in W]


def buscar(frase, desde=0):
    """Índice de la primera palabra de `frase` a partir de `desde`."""
    p = [norm(x) for x in frase.split()]
    for i in range(desde, len(W) - len(p) + 1):
        if NORM[i:i + len(p)] == p:
            return i
    raise SystemExit(f"no encuentro '{frase}'")


_R = None


def energia():
    global _R
    if _R is None:
        pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", FUENTE, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True, check=True).stdout
        x = np.frombuffer(pcm, np.int16).astype(float) / 32768
        n = len(x) // 160
        _R = 20 * np.log10(np.sqrt((x[: n * 160].reshape(n, 160) ** 2).mean(1)) + 1e-9)
    return _R


def ajustar(a, b, ultimo):
    """Entrada en el silencio previo a la primera palabra; salida en el primer
    silencio real después de la última (Whisper da los finales pronto)."""
    r = energia()
    um = -45.0
    i = int(a * 100)
    lim = max(0, i - 60)
    while i > lim and not (r[max(0, i - 8):i] < um).all():
        i -= 1
    ini = max(0.0, i / 100 - 0.04)
    j = int(b * 100)
    while j < len(r) - 12 and not (r[j:j + 12] < um).all():
        j += 1
    fin = j / 100 + (0.25 if ultimo else 0.1)
    return ini, fin


def arreglar(pal):
    """Une las secuencias mal transcritas en una palabra con el texto bueno."""
    out, i = [], 0
    while i < len(pal):
        hecho = False
        for mal, bien in ARREGLOS:
            m = mal.split()
            seq = [re.sub(r"[^\w'é]", "", p["t"].lower()) for p in pal[i:i + len(m)]]
            if seq == m:
                cola = re.sub(r"^.*?([.,?!:;]*)$", r"\1", pal[i + len(m) - 1]["t"])
                out.append({"t": bien + cola, "en": pal[i]["en"], "fin": pal[i + len(m) - 1]["fin"]})
                i += len(m)
                hecho = True
                break
        if not hecho:
            out.append(pal[i])
            i += 1
    for p in out:
        if p["t"].lower() in ("camino", "camino.", "camino,", "camino?"):
            p["t"] = "C" + p["t"][1:]
    return out


def duracion(src):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", os.path.join(PUBLIC, src)], capture_output=True, text=True).stdout)


def construir(sid):
    s = SHORTS[sid]
    os.makedirs(os.path.join(PUBLIC, "hshorts"), exist_ok=True)
    montaje = [p for p in json.load(open(MONTAJE))["piezas"] if p["tipo"] == "recurso"]
    planos, recursos, pal, en = [], [], [], 0.0
    desde_idx = 0
    for k, (fa, fb) in enumerate(s["tramos"]):
        ia = buscar(fa, desde_idx)
        ib = buscar(fb, ia) + len(fb.split()) - 1
        desde_idx = ib
        ini, fin = ajustar(W[ia][0], W[ib][1], k == len(s["tramos"]) - 1)
        n = round((fin - ini) * FPS)
        d = n / FPS
        src = f"hshorts/{sid}-{k}.mp4"  # recorte vertical con su voz
        dst = os.path.join(PUBLIC, src)
        if not os.path.exists(dst) or os.environ.get("RECORTAR") == "1":
            sh("ffmpeg", "-v", "error", "-y", "-ss", f"{ini:.3f}", "-i", FUENTE, "-t", f"{d:.4f}", "-vf", f"fps={FPS},{RECORTE}", "-frames:v", str(n),
               "-af", f"aresample=48000,apad,atrim=0:{d:.4f}", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
               "-c:a", "aac", "-b:a", "192k", "-threads", "2", dst)
        pal += [{"t": w[2].strip(), "en": round(w[0] - ini + en, 2), "fin": round(w[1] - ini + en, 2)} for w in W[ia:ib + 1]]
        planos.append({"src": src, "desde": 0, "dur": round(d, 3), "en": round(en, 3), "zoom": 1.0 if k % 2 == 0 else 1.06})
        # Recursos del montaje de YouTube que caen en el tramo.
        for p in montaje:
            a, b = max(p["en"], ini), min(p["en"] + p["dur"], fin)
            if b - a < 0.8 or os.path.basename(p["src"]) in SIN_VERTICAL:
                continue
            src_r = MAPAS_V.get(p["src"], p["src"])
            if src_r is None or not os.path.exists(os.path.join(PUBLIC, src_r)):
                print(f"  - sin {p['src']}")
                continue
            vel = p.get("velocidad", 1)
            r = {"en": round(a - ini + en, 3), "dur": round(b - a, 3), "src": src_r, "desde": round(p.get("desde", 0) + (a - p["en"]) * vel, 3)}
            if src_r in MAPAS_V.values():
                # El mapa vertical dura 8,5 s y empieza de cero.
                vel, r["desde"] = 1, 0.0
                r["dur"] = round(min(r["dur"], 8.4), 3)
            if vel != 1:
                r["velocidad"] = vel
            if p.get("mapa"):
                r["mapa"] = True
            if p.get("encuadre"):
                r["encuadre"] = p["encuadre"]
            if recursos and r["en"] < recursos[-1]["en"] + recursos[-1]["dur"]:
                recursos[-1]["dur"] = round(r["en"] - recursos[-1]["en"], 3)
            recursos.append(r)
        en += d
    total = round(en, 3)
    pal = arreglar(pal)
    recursos = [r for r in recursos if r["dur"] >= 0.6 and r["en"] < total - 0.3]
    for r in recursos:
        r["dur"] = round(min(r["dur"], total - r["en"]), 3)
    cartelas = []
    if s.get("etapas"):
        # Ficha en cada "Stage N".
        for i, p in enumerate(pal):
            if p["t"].lower().startswith("stage") and i + 1 < len(pal):
                num = re.sub(r"[^\w]", "", pal[i + 1]["t"].lower())
                num = NUM.get(num, num)
                e = next((x for x in ETAPAS if x[0] == num), None)
                if e:
                    t0 = max(p["en"], 3.6)
                    cartelas.append({"en": round(t0, 2), "dur": 3.6 if sid.startswith("h14") else 4.5, "principal": e[1], "secundaria": f"Stage {e[0]} · {e[2]}"})
        for a, b in zip(cartelas, cartelas[1:]):
            a["dur"] = round(min(a["dur"], b["en"] - a["en"] - 0.1), 2)
    for clave, dur, ante, principal in s.get("cartelas", []):
        m = [p for p in pal if clave.lower() in p["t"].lower() and p["en"] >= 3.6]
        if not m:
            print(f"  ! {sid}: no encuentro '{clave}'")
            continue
        t0 = m[0]["en"]
        if cartelas and t0 < cartelas[-1]["en"] + cartelas[-1]["dur"]:
            t0 = cartelas[-1]["en"] + cartelas[-1]["dur"] + 0.1
        cartelas.append({"en": round(t0, 2), "dur": min(dur, round(total - t0 - 0.3, 2)), "principal": principal, "secundaria": ante})
    cartelas = [c for c in cartelas if c["dur"] > 1.5]
    if s.get("mapa"):
        # Shorts de etapas: el mapa vertical tras el titular.
        recursos = [r for r in recursos if not (r["en"] < 3.2 + 8.4 and r["en"] + r["dur"] > 3.0)]
        recursos.append({"en": 3.0, "dur": round(min(8.5, total - 3.0), 3), "src": s["mapa"], "desde": 0.0, "mapa": True})
        recursos.sort(key=lambda r: r["en"])
        cartelas = [c for c in cartelas if c["en"] >= 3.0 + 8.5 or c["en"] + c["dur"] <= 3.0]
    entrada = {
        "id": sid,
        "tituloCaja": s["titulo"],
        "duracion": total,
        "planos": planos,
        "recursos": recursos,
        "palabras": pal,
        "cartelas": cartelas,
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
