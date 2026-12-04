#!/usr/bin/env python3
"""Efectos de sonido sintéticos para los shorts (sin muestras de terceros):
whoosh.wav (ruido filtrado que sube y baja) y pop.wav (golpe corto).

    python3 efectos.py carpeta
"""
import sys, wave
import numpy as np
SR = 48000

def guarda(nombre, x):
    x = x / np.abs(x).max() * 0.8
    d = (np.stack([x, x], 1) * 32767).astype("<i2")
    with wave.open(nombre, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(d.tobytes())

def whoosh(dur=0.55):
    n = int(SR * dur); t = np.arange(n) / SR
    ruido = np.random.default_rng(1).standard_normal(n)
    # Paso banda que barre de 300 Hz a 3 kHz: filtro de un polo variable.
    fc = 300 + 2700 * np.sin(np.pi * t / dur) ** 2
    a = np.exp(-2 * np.pi * fc / SR); y = np.zeros(n); prev = 0.0
    for i in range(n):
        prev = (1 - a[i]) * ruido[i] + a[i] * prev; y[i] = prev
    y = y - np.convolve(y, np.ones(40) / 40, "same")
    return y * np.sin(np.pi * t / dur) ** 1.5

def pop(dur=0.18):
    t = np.arange(int(SR * dur)) / SR
    f = 900 * np.exp(-t * 18) + 300
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 28)

def click():
    """Clic de ratón: dos golpes secos (pulsar y soltar) de ruido muy corto."""
    rng = np.random.default_rng(3)
    x = np.zeros(int(SR * 0.12))
    for t0, amp in ((0.0, 1.0), (0.055, 0.6)):
        n = int(SR * 0.006); i = int(SR * t0)
        golpe = rng.standard_normal(n) * np.exp(-np.arange(n) / (SR * 0.0012))
        golpe += 0.6 * np.sin(2 * np.pi * 3200 * np.arange(n) / SR) * np.exp(-np.arange(n) / (SR * 0.002))
        x[i:i + n] += amp * golpe
    return x

d = sys.argv[1]
guarda(f"{d}/whoosh.wav", whoosh()); guarda(f"{d}/pop.wav", pop()); guarda(f"{d}/click.wav", click())
