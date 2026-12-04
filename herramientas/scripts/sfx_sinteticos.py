#!/usr/bin/env python3
"""Genera efectos de sonido propios (sin licencias de terceros) en video/public/sfx.

error.wav: el "eh-eh" grave de respuesta incorrecta, suave.
caja.wav:  caja registradora ("cha-ching"): golpe del cajón y campanilla brillante.
"""
import numpy as np, wave

SR = 48000
def guardar(nombre, x):
    x = x / (np.abs(x).max() + 1e-9) * 0.8
    with wave.open(f'video/public/sfx/{nombre}', 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())

def env(n, a=0.005, r=0.04):
    e = np.ones(n); na, nr = int(a * SR), int(r * SR)
    e[:na] = np.linspace(0, 1, na); e[-nr:] = np.linspace(1, 0, nr); return e

# error: dos tonos cuadrados suavizados (armónicos impares limitados), 150 Hz
def tono(f, d):
    t = np.arange(int(d * SR)) / SR
    x = sum(np.sin(2 * np.pi * f * k * t) / k for k in (1, 3, 5, 7))
    return x * env(len(t), 0.008, 0.05)
sil = np.zeros(int(0.07 * SR))
guardar('error.wav', np.concatenate([tono(150, 0.17), sil, tono(140, 0.30), np.zeros(int(0.1 * SR))]))

# caja: ruido metálico corto (cajón) + campanilla con parciales inarmónicos
t = np.arange(int(1.3 * SR)) / SR
rng = np.random.default_rng(1)
cajon = rng.standard_normal(len(t)) * np.exp(-t * 40) * 0.5
cajon = np.convolve(cajon, np.ones(6) / 6, 'same')
def campana(t0):
    tt = np.clip(t - t0, 0, None); on = (t >= t0)
    return on * sum(a * np.sin(2 * np.pi * f * tt) * np.exp(-tt * d)
                    for f, a, d in ((2093, 1.0, 4.0), (3136, 0.6, 5.5), (4186, 0.35, 7.0), (5274, 0.2, 9.0)))
guardar('caja.wav', cajon + 0.55 * campana(0.09) + 0.45 * campana(0.21))
print('ok')
