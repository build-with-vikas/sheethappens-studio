# Capy Club Planner 2027: January page filling day by day.
# Real snapshots of the sheet; the checkbox cells (exported as TRUE/FALSE text) are drawn as the
# checkboxes the browser shows, and the orange emoji the export drops is drawn with Noto Color Emoji.
import cv2, numpy as np, math, json, subprocess
from PIL import Image, ImageDraw, ImageFont
from common import *
S = {d: cv2.imread(f'snap/cp{d:02d}.png') for d in (0, 8, 16, 24)}
KS = sorted(S); FIN, EMP = S[24], S[0]
H, W = EMP.shape[:2]
X0, CW, Y0, RH = 433.0, 43.2, 616.0, 66.5
cx = lambda c: X0 + (c - 1) * CW
DATA = json.loads(subprocess.check_output(['python3', 'tools/cpdata.py', '24']))[:10]
ORANGE_DAY = [sum(DATA[r][c] for r in range(10)) >= 5 for c in range(24)] + [False] * 7
GREEN = tuple(int(v) for v in FIN[640, 438])
ROWBG = [tuple(int(v) for v in EMP[int(Y0 + (r + .5) * RH), 1790]) for r in range(10)]
TAN = (150, 175, 196)
def box(size, checked, fill, tick, outline):
    s = 4; im = Image.new('RGBA', (size * s, size * s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if checked:
        d.rounded_rectangle((0, 0, size * s - 1, size * s - 1), radius=4 * s, fill=fill)
        d.line([(0.22 * size * s, 0.52 * size * s), (0.42 * size * s, 0.72 * size * s), (0.8 * size * s, 0.3 * size * s)], fill=tick, width=int(3.2 * s), joint='curve')
    else:
        d.rounded_rectangle((s, s, size * s - s, size * s - s), radius=4 * s, outline=outline, width=int(2.6 * s))
    im = im.resize((size, size), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32); return a[..., :3][..., ::-1].copy(), a[..., 3:] / 255
def rgb(c): return (c[2], c[1], c[0], 255)
BX_ON = box(30, True, (255, 255, 255, 255), rgb(GREEN), None)
BX_OFF = box(30, False, None, None, rgb(TAN))
TD_ON = box(30, True, (240, 145, 60, 255), (255, 255, 255, 255), None)
TD_OFF = box(30, False, None, None, rgb(TAN))
def stamp(dst, b, x, y):
    p, a = b; h, w = p.shape[:2]
    sub = dst[y:y + h, x:x + w].astype(np.float32); dst[y:y + h, x:x + w] = (sub * (1 - a) + p * a).astype(np.uint8)
def cell_img(r, c, on):
    x0, x1 = int(round(cx(c))), int(round(cx(c + 1))); y0, y1 = int(round(Y0 + r * RH)) + 2, int(round(Y0 + (r + 1) * RH)) - 2
    p = np.empty((y1 - y0, x1 - x0, 3), np.uint8); p[:] = GREEN if on else ROWBG[r]
    stamp(p, BX_ON if on else BX_OFF, (x1 - x0 - 30) // 2, (y1 - y0 - 30) // 2)
    return p, x0, y0
EM = Image.open('/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf') if False else None
_f = ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf', 109)
_e = Image.new('RGBA', (136, 128), (0, 0, 0, 0)); ImageDraw.Draw(_e).text((0, 0), '\U0001F34A', font=_f, embedded_color=True)
_e = _e.crop(_e.getbbox()).resize((40, 40), Image.LANCZOS); _ea = np.asarray(_e).astype(np.float32)
ORG = (_ea[..., :3][..., ::-1].copy(), _ea[..., 3:] / 255)
OY0, OY1 = 1283, 1349
TDX, TDY = 712, [1451 + 73 * i for i in range(7)]
TODO = [True, True, True, False, True, True, False]
def snap_mix(d):
    lo = max(k for k in KS if k <= d); hi = min([k for k in KS if k > lo] or [lo])
    if hi == lo: return S[lo].copy()
    return blend(S[lo], S[hi], smooth((d - lo - (hi - lo) * 0.55) / ((hi - lo) * 0.45)))
def state(t, day, cell_t=None):
    d = max(0.0, day); full = int(math.floor(d))
    im = snap_mix(full)
    for c in range(1, 32):
        for r in range(10):
            on = DATA[r][c - 1] if c <= 24 else False
            k = None
            if cell_t is not None and cell_t(c, r) is not None:
                tt = cell_t(c, r); k = (t - tt) / 0.14 if on else None
                done = t >= tt
            else:
                done = c <= full
                if c == full + 1 and on: k = (d - full - r * 0.04) / 0.5
            pon, x0, y0 = cell_img(r, c, on)
            poff, _, _ = cell_img(r, c, False)
            im[y0:y0 + poff.shape[0], x0:x0 + poff.shape[1]] = poff
            if on and done: im[y0:y0 + pon.shape[0], x0:x0 + pon.shape[1]] = pon
            elif on and k is not None and k > 0: pop(im, pon, x0, y0, k)
        # oranges row: the emoji lands once the day's ticks are in
        if ORANGE_DAY[c - 1]:
            if cell_t is not None and c <= 8:
                last = max(cell_t(c, r) or 0 for r in range(10)); k = (t - last - 0.08) / 0.25
            else: k = (d - c) / 0.6 + 1
            if k > 0:
                x0 = int(round(cx(c))); x1 = int(round(cx(c + 1)))
                bg = EMP[OY0 + 4, x0 + 2]; im[OY0 + 2:OY1 - 2, x0:x1] = bg
                p = np.empty((40, 40, 3), np.uint8); p[:] = bg; stamp(p, ORG, 0, 0)
                pop(im, p, x0 + (x1 - x0 - 40) // 2, OY0 + 13, k)
    for i, y in enumerate(TDY):
        on = TODO[i] and full >= 8 * (1 + i % 3)
        im[y + 4:y + 68, 700:736] = EMP[1440, 720]
        im[y + 4:y + 68, 736:784] = EMP[y + 36, 1180]
        stamp(im, TD_ON if on else TD_OFF, 742, y + 21)
    return im
