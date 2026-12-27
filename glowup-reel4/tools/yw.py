# The Year I Kept My Word: January page filling day by day. Real snapshots of the sheet only.
import cv2, numpy as np, math
from common import *
S = {d: cv2.imread(f'snap/yw{d:02d}.png') for d in (0, 8, 16, 24, 31)}
KS = sorted(S)
H_, W_ = S[0].shape[:2]; H, W = H_, W_
FIN, EMP = S[31], S[0]
X0, CW = 327.0, 43.16
cx = lambda c: X0 + (c - 1) * CW                    # left edge of day c
Y0, RH = 462.0, 41.4                                # habit rows
GRID = [[True]*31 for _ in range(10)]
import json, subprocess
DATA = json.loads(subprocess.check_output(['python3', 'tools/ywdata.py', '31']))[:10]
# column bands that belong to a day: habit grid + score row, and the day log rows
BANDS = [(462, 1000), (1075, 1265)]
# charts: empty plots (the final chart with its blue marks removed, grid kept)
def unblue(img, box):
    x0, y0, x1, y1 = box; r = img[y0:y1, x0:x1].copy().astype(int)
    b, g, rr = r[..., 0], r[..., 1], r[..., 2]
    m = (b > rr + 6)
    out = r.copy(); out[m] = (255, 255, 255)
    return out.astype(np.uint8)
AREA = (390, 1360, 1290, 1688); AX = lambda d: 400 + (d - 1) * 36.8
SLEEP = (338, 1822, 812, 2190); SX = lambda d: 403 + (d - 1) * 20.45
AREA_E, SLEEP_E = unblue(FIN, AREA), unblue(FIN, SLEEP)
# moods donut (final) for a sweep
MC = (969, 2004)
MOOD = (812, 1822, 1225, 2190)
MOOD_E = FIN[MOOD[1]:MOOD[3], MOOD[0]:MOOD[2]].copy()
_yy, _xx = np.mgrid[MOOD[1]:MOOD[3], MOOD[0]:MOOD[2]]
_rr = np.hypot(_xx - MC[0], _yy - MC[1]); MOOD_E[(_rr > 75) & (_rr < 150)] = (255, 255, 255)
# habit bars: measured lengths per snapshot, grown smoothly between them
BY = [1384 + i * 33.2 for i in range(10)]; BX0 = 1467
def _len(img, y):
    row = img[int(y), BX0:2080].astype(int)
    g = (row[:, 1] > row[:, 2] + 30) & (row[:, 1] > row[:, 0] + 20)
    nz = np.nonzero(g)[0]; return int(nz.max()) + 1 if len(nz) else 0
BL = {k: [_len(S[k], y) for y in BY] for k in KS}
BCOL = tuple(int(v) for v in FIN[int(BY[0]), BX0 + 20])
def bars(im, d, d_lab):
    lo = max(k for k in KS if k <= d); hi = min([k for k in KS if k > lo] or [lo])
    f = 0 if hi == lo else clamp((d - lo) / (hi - lo))
    src = S[min(KS, key=lambda k: abs(k - d))]
    for i, y in enumerate(BY):
        L = int(BL[lo][i] + (BL[hi][i] - BL[lo][i]) * smooth(f))
        y0, y1 = int(y - 10), int(y + 11)
        Ls = BL[min(KS, key=lambda k: abs(k - d))][i]
        lab = src[y0 - 4:y1 + 4, BX0 + Ls + 4:BX0 + Ls + 80].copy()
        gl = (lab[..., 1].astype(int) > lab[..., 2] + 20); lab[gl] = (255, 255, 255)
        im[int(y - 16):int(y + 16), BX0:2080] = (255, 255, 255)
        if L > 0: im[y0:y1, BX0:BX0 + L] = BCOL
        if d >= 1: im[y0 - 4:y1 + 4, BX0 + L + 4:BX0 + L + 4 + lab.shape[1]] = lab
def snap_mix(d):
    """KPIs, totals, bars, donuts: the snapshot for the current day, blended quickly into the next"""
    lo = max(k for k in KS if k <= d) if d >= 0 else 0
    hi = min([k for k in KS if k > lo] or [lo])
    if hi == lo: return S[lo].copy()
    k = smooth((d - lo - (hi - lo) * 0.55) / ((hi - lo) * 0.45))
    return blend(S[lo], S[hi], k)
def state(t, day, cell_t=None, mood_sweep=None):
    """day: continuous day count shown (0..31). cell_t: optional fn(c,r)->tick time for per-cell pops."""
    d = max(0.0, day)
    im = snap_mix(int(math.floor(d + 1e-6)))
    full = int(math.floor(d))
    for c in range(1, 32):
        x0, x1 = int(round(cx(c))), int(round(cx(c + 1)))
        if cell_t is not None and c <= 8:
            # per-cell pops for the close-up
            im[BANDS[0][0]:BANDS[0][1], x0:x1] = EMP[BANDS[0][0]:BANDS[0][1], x0:x1]
            im[BANDS[1][0]:BANDS[1][1], x0:x1] = EMP[BANDS[1][0]:BANDS[1][1], x0:x1]
            done_col = True
            for r in range(10):
                tt = cell_t(c, r)
                y0, y1 = int(round(Y0 + r * RH)), int(round(Y0 + (r + 1) * RH))
                if tt is None: continue
                if t >= tt: pop(im, FIN[y0:y1, x0:x1], x0, y0, (t - tt) / 0.14)
                else: done_col = False
            last = max([cell_t(c, r) or 0 for r in range(10)])
            if t >= last + 0.05:
                k = clamp((t - last - 0.05) / 0.15)
                for (a, b) in [(Y0 + 10 * RH, BANDS[0][1]), BANDS[1]]:
                    a, b = int(a), int(b)
                    im[a:b, x0:x1] = blend(EMP[a:b, x0:x1], FIN[a:b, x0:x1], k)
            continue
        if c <= full:
            for a, b in BANDS: im[a:b, x0:x1] = FIN[a:b, x0:x1]
        else:
            for a, b in BANDS: im[a:b, x0:x1] = EMP[a:b, x0:x1]
            if c == full + 1 and d > full:
                k = d - full
                for r in range(10):
                    y0, y1 = int(round(Y0 + r * RH)), int(round(Y0 + (r + 1) * RH))
                    if DATA[r][c - 1]: pop(im, FIN[y0:y1, x0:x1], x0, y0, (k - r * 0.04) / 0.5)
    # area chart up to the current day
    x0, y0, x1, y1 = AREA
    plot = AREA_E.copy()
    if d >= 1:
        xl = min(x1 - x0, int(AX(d)) - x0 + 2)
        if xl > 0: plot[:, :xl] = FIN[y0:y1, x0:x0 + xl]
    im[y0:y1, x0:x1] = plot
    x0, y0, x1, y1 = SLEEP
    plot = SLEEP_E.copy()
    if d >= 1:
        xl = int(min(x1, SX(d) + 8)) - x0
        if xl > 0: plot[:, :xl] = FIN[y0:y1, x0:x0 + xl]
    im[y0:y1, x0:x1] = plot
    bars(im, d, d)
    x0, y0, x1, y1 = MOOD
    if d < 8: im[y0:y1, x0:x1] = MOOD_E
    if mood_sweep is not None:
        # draw the final mood donut sweeping in over a white plot
        yy, xx = np.mgrid[1830:2180, 815:1125]
        ang = (np.degrees(np.arctan2(yy - MC[1], xx - MC[0])) + 90) % 360
        rr = np.hypot(xx - MC[0], yy - MC[1])
        ring = (rr > 75) & (rr < 150)
        sub = im[1830:2180, 815:1125]
        fin = FIN[1830:2180, 815:1125]
        sub[ring] = (255, 255, 255)
        m = ring & (ang <= 360 * ease(mood_sweep))
        sub[m] = fin[m]
    return im
