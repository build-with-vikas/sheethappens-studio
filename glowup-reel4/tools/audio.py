import numpy as np, wave, json, sys
NAME = sys.argv[1]
def rd(p):
    w = wave.open(p); n = w.getnframes(); ch = w.getnchannels(); sr = w.getframerate()
    a = np.frombuffer(w.readframes(n), np.int16).astype(np.float32).reshape(-1, ch) / 32768
    return a, sr
m, sr = rd('../glowup-reel2/audio/music.wav'); m = m[:int(15.63 * sr)].copy(); L = len(m)
m = np.pad(m, ((0, max(0, int(15.63 * sr) - L)), (0, 0))); L = len(m)
fade = np.linspace(1, 0, int(1.2 * sr)); m[-len(fade):] *= fade[:, None]
def tick(f=2600, dur=0.03, g=0.16):
    t = np.arange(int(dur * sr)) / sr; return g * np.sin(2 * np.pi * f * t) * np.exp(-t * 140)
def put(x, t):
    i = int(t * sr); x = x[:max(0, L - i)]; m[i:i + len(x)] += x[:, None]
for n, t in enumerate(json.load(open(f'out_{NAME}_ticks.json'))): put(tick(2400 + 40 * (n % 6)), t)
# S4: one soft tick per day as the month fills (smoothstep timing, as in render.py)
d0, d1 = (6, 31) if NAME == 'yw' else (7, 20)
import math
for k in range(1, d1 - d0 + 1):
    x = k / (d1 - d0)
    # invert smoothstep
    lo, hi = 0, 1
    for _ in range(30):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if mid * mid * (3 - 2 * mid) < x else (lo, mid)
    put(tick(2000 + 60 * (k % 5), 0.04, 0.12), 9.75 + 3.0 * lo)
if NAME == 'cp':
    for k in range(1, 5): put(tick(2200, 0.04, 0.12), 13.3 + 1.8 * (k / 4))
def bell(f, g=0.12, dur=0.8):
    t = np.arange(int(dur * sr)) / sr; return g * (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * 2 * f * t)) * np.exp(-t * 5)
put(bell(1046), 2.95); put(bell(784), 9.55); put(bell(1046), 13.1); put(bell(1318, 0.1), 14.6)
m /= max(1, np.abs(m).max() / 0.95)
w = wave.open(f'mix_{NAME}.wav', 'wb'); w.setnchannels(m.shape[1]); w.setsampwidth(2); w.setframerate(sr)
w.writeframes((m * 32767).astype(np.int16).tobytes()); w.close(); print('ok')
