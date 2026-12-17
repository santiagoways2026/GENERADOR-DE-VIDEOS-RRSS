"""Suaviza los arranques bruscos de una voz (la puerta de ruido de WhatsApp
hace que la voz entre de golpe desde silencio digital y suena a chasquido).
Uso: python3 suavizar_arranques.py voz.mp3  (lo reescribe)"""
import subprocess, sys, numpy as np
f = sys.argv[1]; SR = 48000
r = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout
a = np.frombuffer(r, np.float32).copy()
v = 240; e = np.array([np.sqrt((a[i:i + v] ** 2).mean()) for i in range(0, len(a) - v, v)])
n = 0
for k in range(1, len(e)):
    if e[k - 1] < 0.004 and e[k] > 0.1:
        i = k * v; L = int(0.03 * SR)
        a[i:i + L] *= np.linspace(0, 1, L) ** 2; n += 1
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", "lowpass=f=7600", "-b:a", "192k", f],
               input=a.tobytes(), check=True)
print(f, n, "arranques suavizados")
