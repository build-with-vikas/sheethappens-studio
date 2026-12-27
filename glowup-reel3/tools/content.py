# Capy Club screen content at time t (seconds of the reel). Only real pixels of the shop's
# own Capy picture: empty states are the sheet's own empty cells / colours, then revealed.
import cv2, numpy as np
CAPY = cv2.imread('capy.webp')
H, W = CAPY.shape[:2]
COL = lambda d: 211.7 + (d - 1) * 27.45
ROW = lambda r: 336 + r * 29.28
CW, RH = 27.45, 29.28
# empty base: grid cells covered by day 18's empty cells
EMPTY = CAPY.copy()
def cellrect(d, r):
    x, y = COL(d), ROW(r); return int(round(x)), int(round(y)), int(round(x + CW)), int(round(y + RH))
for d in range(1, 18):
    for r in range(6):
        x0, y0, x1, y1 = cellrect(d, r); e0, f0, e1, f1 = cellrect(18, r)
        EMPTY[y0:y1, x0:x1] = cv2.resize(CAPY[f0:f1, e0:e1], (x1 - x0, y1 - y0))
# donut: orange part painted the ring's own light green
CX, CY = 498.9, 688.2
yy, xx = np.mgrid[0:H, 0:W]
dist = np.hypot(xx - CX, yy - CY); ang = (np.degrees(np.arctan2(yy - CY, xx - CX)) + 90) % 360  # 0 at top, clockwise
b, g, r = [CAPY[..., i].astype(int) for i in range(3)]
ORANGE = (r > 200) & (g > 110) & (g < 190) & (b < 120) & (dist > 47) & (dist < 84)
EMPTY[ORANGE] = (198, 233, 222)
# chart: area right of the reveal edge replaced by the chart's own empty column
CH = (697, 600, 945, 778)   # x0,y0,x1,y1
emptycol = CAPY[CH[1]:CH[3], 1100:1101]
CHART_EMPTY = np.repeat(emptycol, CH[2] - CH[0], axis=1)

def clamp(x): return max(0.0, min(1.0, x))
def ease(x): x = clamp(x); return 1 - (1 - x) ** 3

def tick_time(d, r):
    # S3 (5.63-9.53): visible days 1-6 are ticked one by one, column by column; the rest fill fast after
    if d <= 6: return 5.95 + ((d - 1) * 6 + r) * 0.085
    return 9.1 + (d - 7) * 0.02 + r * 0.005

def state(t, donut=(None, None), chart=(None, None)):
    im = EMPTY.copy()
    for d in range(1, 18):
        for r in range(6):
            tt = tick_time(d, r)
            if t < tt: continue
            x0, y0, x1, y1 = cellrect(d, r)
            k = ease((t - tt) / 0.12)
            if k >= 1: im[y0:y1, x0:x1] = CAPY[y0:y1, x0:x1]; continue
            s = 0.6 + 0.4 * k
            w, h = x1 - x0, y1 - y0
            sw, sh = max(1, int(w * s)), max(1, int(h * s))
            patch = cv2.resize(CAPY[y0:y1, x0:x1], (sw, sh))
            ox, oy = x0 + (w - sw) // 2, y0 + (h - sh) // 2
            im[oy:oy + sh, ox:ox + sw] = patch
    # donut sweep
    a0, a1 = donut
    if a0 is not None and t >= a0:
        sweep = 360 * ease((t - a0) / (a1 - a0))
        m = ORANGE & (ang <= sweep)
        im[m] = CAPY[m]
    # chart wipe
    c0, c1 = chart
    if c0 is None or t < c0:
        im[CH[1]:CH[3], CH[0]:CH[2]] = CHART_EMPTY
    else:
        xr = int(CH[0] + (CH[2] - CH[0]) * ease((t - c0) / (c1 - c0)))
        if xr < CH[2]: im[CH[1]:CH[3], xr:CH[2]] = CHART_EMPTY[:, xr - CH[0]:]
    return im
