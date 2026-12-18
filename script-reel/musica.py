"""Genera una base strumentale scura e lenta (pad + campane rade), interamente sintetica:
nessun campione di terzi, quindi nessun diritto da citare. Uso: python3 musica.py out.wav [secondi] [seed]"""
import sys, numpy as np, soundfile as sf
SR = 44100
dur = float(sys.argv[2]) if len(sys.argv) > 2 else 60
rng = np.random.default_rng(int(sys.argv[3]) if len(sys.argv) > 3 else 11)
t = np.arange(int(dur * SR)) / SR
def hz(n): return 440 * 2 ** ((n - 69) / 12)
# accordi lenti in La minore: Am - F - Dm - E (7 s ciascuno)
acc = [[45, 52, 57, 60, 64], [41, 48, 57, 60, 65], [38, 45, 57, 62, 65], [40, 47, 56, 59, 64]]
pad = np.zeros_like(t)
step = 7.0
for i in range(int(dur // step) + 1):
    a, b = i * step, i * step + step + 2.5
    idx = np.where((t >= a) & (t < b))[0]
    if len(idx) == 0: continue
    tt = t[idx]; env = np.clip((tt - a) / 2.5, 0, 1) * np.clip((b - tt) / 2.5, 0, 1)
    for n in acc[i % 4]:
        for det in (-0.12, 0.0, 0.12):
            f = hz(n) * 2 ** (det / 12)
            ph = rng.uniform(0, 6.28)
            s = np.sin(2 * np.pi * f * tt + ph) + 0.35 * np.sin(2 * np.pi * 2 * f * tt + ph) + 0.12 * np.sin(2 * np.pi * 3 * f * tt)
            pad[idx] += s * env * 0.05
pad *= 0.75 + 0.25 * np.sin(2 * np.pi * t / 11)   # respiro lento
# campane rade, nota alta della scala minore
bell = np.zeros_like(t)
scala = [81, 84, 88, 91, 93]
tn = 3.0
while tn < dur - 4:
    n = rng.choice(scala); f = hz(n); i0 = int(tn * SR); L = int(4.5 * SR)
    tt = np.arange(L) / SR
    s = (np.sin(2 * np.pi * f * tt) + 0.4 * np.sin(2 * np.pi * 2.76 * f * tt)) * np.exp(-tt * 1.1)
    bell[i0:i0 + L] += s[:len(bell) - i0] * 0.07
    tn += rng.uniform(4.5, 8.5)
m = pad + bell
fade = np.clip(t / 2, 0, 1) * np.clip((dur - t) / 3, 0, 1)
m = m * fade; m = m / np.abs(m).max() * 0.8
sf.write(sys.argv[1], np.stack([m, np.roll(m, 900)], 1).astype(np.float32), SR)
