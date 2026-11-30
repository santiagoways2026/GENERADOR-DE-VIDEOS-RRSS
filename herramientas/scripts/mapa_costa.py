#!/usr/bin/env python3
"""Genera el mapa base del Camino Portugués por la Costa para Remotion.

Lee countries-10m.json (world-atlas, TopoJSON) y escribe
video/src/hilary/mapaCosta.json con los contornos de Portugal y España ya
proyectados a 1920x1080 y la ruta por etapas con sus km.

Uso: mapa_costa.py countries-10m.json salida.json
"""
import json
import math
import sys

topo = json.load(open(sys.argv[1]))
sc, tr = topo["transform"]["scale"], topo["transform"]["translate"]
arcs = []
for a in topo["arcs"]:
    x = y = 0
    pts = []
    for dx, dy in a:
        x += dx
        y += dy
        pts.append((x * sc[0] + tr[0], y * sc[1] + tr[1]))
    arcs.append(pts)


def arco(i):
    return arcs[i] if i >= 0 else arcs[~i][::-1]


def anillo(idx):
    out = []
    for i in idx:
        p = arco(i)
        out += p if not out else p[1:]
    return out


# Encuadre: la ruta va de 41,15 a 42,88 de latitud, en vertical.
LAT0, LAT1 = 40.95, 43.08
K = 1080 / (LAT1 - LAT0)
COS = math.cos(math.radians(42.0))
LON_C = -8.72
X_C = 1180


def proy(lon, lat):
    return (X_C + (lon - LON_C) * COS * K, (LAT1 - lat) * K)


def path(ring):
    pts = [proy(*p) for p in ring]
    if all(x < -200 or x > 2120 for x, _ in pts) or all(y < -200 or y > 1280 for _, y in pts):
        return ""
    return "M" + "L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + "Z"


paises = {}
for g in topo["objects"]["countries"]["geometries"]:
    if g.get("properties", {}).get("name") not in ("Portugal", "Spain"):
        continue
    polys = g["arcs"] if g["type"] == "MultiPolygon" else [g["arcs"]]
    d = "".join(path(anillo(r)) for poly in polys for r in poly)
    paises[g["properties"]["name"]] = d

# Etapas del guion (km redondeados de Santiago Ways).
ETAPAS = [
    ("Porto", -8.611, 41.150, 0), ("Póvoa de Varzim", -8.767, 41.383, 31), ("Esposende", -8.783, 41.533, 20),
    ("Viana do Castelo", -8.834, 41.694, 25), ("Vila Praia de Âncora", -8.859, 41.812, 18),
    ("A Guarda", -8.876, 41.902, 13), ("Baiona", -8.851, 42.117, 31), ("Vigo", -8.723, 42.232, 25),
    ("Arcade", -8.616, 42.343, 23), ("Pontevedra", -8.644, 42.431, 12), ("Caldas de Reis", -8.642, 42.605, 22),
    ("Padrón", -8.660, 42.738, 19), ("Santiago de Compostela", -8.545, 42.881, 25),
]
km = 0
ruta = []
for nombre, lon, lat, d in ETAPAS:
    km += d
    x, y = proy(lon, lat)
    ruta.append({"nombre": nombre, "x": round(x, 1), "y": round(y, 1), "km": km})
json.dump({"paises": paises, "ruta": ruta}, open(sys.argv[2], "w"), ensure_ascii=False)
print({k: len(v) for k, v in paises.items()}, ruta[0], ruta[-1])
