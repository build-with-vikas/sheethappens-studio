import sys, json, os; sys.path.insert(0, 'tools')
import cv2, numpy as np, importlib
from common import rect, clamp, smooth, ease
NAME = sys.argv[1]; C = importlib.import_module(NAME)
REF = '../glowup-reel3/ref'; FPS = 30; N = 469
tr = np.load('track.npz'); S2 = {int(k): np.float32(v) for k, v in json.loads(str(tr['S2'])).items()}
T = {int(k): np.array(v) for k, v in json.loads(str(tr['T'])).items()}
Q = {3: (169, 285, [[250, 606], [1090, 574], [1120, 1450], [316, 1540]]),
     4: (286, 391, [[165, 318], [980, 334], [885, 895], [88, 772]]),
     5: (392, 468, [[402, 588], [915, 624], [788, 1128], [278, 1035]])}
def ticks_of(data, days, t0, dt):
    seq = [(c, r) for c in range(1, days + 1) for r in range(10) if data[r][c - 1]]
    return {cr: t0 + i * dt for i, cr in enumerate(seq)}
if NAME == 'yw':
    R = {2: rect(0, 0, 2135, 1334), 3: rect(10, 370, 700, 1110), 4: rect(0, 380, 2135, 1720), 5: rect(800, 1530, 1240, 1965)}
    TK = ticks_of(C.DATA, 6, 6.0, 0.058)
    def frame(t, s):
        if s == 2 or s is None: return C.state(t, 0)
        if s == 3: return C.state(t, 0, cell_t=lambda c, r: TK.get((c, r)) if c <= 6 else None)
        if s == 4: return C.state(t, 6 + 25 * smooth((t - 9.75) / 3.0))
        return C.state(t, 31, mood_sweep=clamp((t - 13.35) / 1.3))
    DAYCROSS = [9.75 + 3.0 * x for x in []]
else:
    R = {2: rect(0, 0, 2134, 1334), 3: rect(10, 450, 760, 1360), 4: rect(0, 0, 2134, 1342), 5: rect(1120, 640, 1840, 1360)}
    TK = ticks_of(C.DATA, 7, 6.0, 0.052)
    def frame(t, s):
        if s == 2 or s is None: return C.state(t, 0)
        if s == 3: return C.state(t, 0, cell_t=lambda c, r: TK.get((c, r), 99) if c <= 7 else None)
        if s == 4: return C.state(t, 7 + 13 * smooth((t - 9.75) / 3.0))
        return C.state(t, 20 + 4 * smooth((t - 13.3) / 1.8))
json.dump(sorted(TK.values()), open(f'out_{NAME}_ticks.json', 'w'))
def screen_mask(g, seed):
    b = (g > 95).astype(np.uint8)
    b = cv2.morphologyEx(b, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
    n, lab = cv2.connectedComponents(b)
    sx, sy = int(np.clip(seed[0], 0, 1079)), int(np.clip(seed[1], 0, 1919))
    k = lab[sy, sx]
    if k == 0:
        cnt = np.bincount(lab.ravel()); cnt[0] = 0; k = cnt.argmax()
    m = (lab == k).astype(np.uint8)
    cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    out = np.zeros_like(m); cv2.drawContours(out, cs, -1, 1, -1); return out
def ph(Hm, p): v = Hm @ np.array([p[0], p[1], 1.0]); return v[:2] / v[2]
os.makedirs(f'comp_{NAME}', exist_ok=True)
A, B = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (0, N)
for f in range(A, B):
    t = f / FPS
    fr = cv2.imread(f'{REF}/f{f+1:04d}.jpg'); g = cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY)
    Hm = None
    if f in S2:
        s = 2; Hm = cv2.getPerspectiveTransform(R[2], S2[f])
        mask = np.zeros(g.shape, np.uint8); cv2.fillPoly(mask, [S2[f].astype(np.int32)], 1)
        mask = cv2.erode(mask, np.ones((3, 3), np.uint8))
    else:
        s = next((k for k, (a, b, _) in Q.items() if a <= f <= b), None)
        if s:
            Hm = T[f] @ cv2.getPerspectiveTransform(R[s], np.float32(Q[s][2]))
            mask = screen_mask(g, ph(Hm, R[s].mean(0)))
    if Hm is not None:
        img = frame(t, s)
        sc = np.linalg.norm(ph(Hm, R[s][1]) - ph(Hm, R[s][0])) / (R[s][1][0] - R[s][0][0])
        k = min(1.0, sc * 1.5)
        if k < 1: img = cv2.resize(img, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
        pad = 600; bgc = tuple(int(v) for v in img[2, 2])
        big = cv2.copyMakeBorder(img, pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=bgc)
        Hp = Hm @ np.diag([1 / k, 1 / k, 1]) @ np.array([[1, 0, -pad], [0, 1, -pad], [0, 0, 1.0]])
        warped = cv2.warpPerspective(big, Hp, (1080, 1920), flags=cv2.INTER_CUBIC)
        warped = cv2.GaussianBlur(warped, (0, 0), 0.55)
        L = cv2.GaussianBlur(g.astype(np.float32), (0, 0), 40)
        ref = np.percentile(L[mask > 0], 90) if mask.sum() else 1
        light = np.clip((L / max(ref, 1)) ** 0.6, 0.78, 1.04)[..., None]
        warped = np.clip(warped.astype(np.float32) * light, 0, 255)
        a = cv2.GaussianBlur(mask.astype(np.float32), (0, 0), 1.2)[..., None]
        fr = (fr.astype(np.float32) * (1 - a) + warped * a).astype(np.uint8)
    cv2.imwrite(f'comp_{NAME}/c{f:04d}.png', fr)
print('done', NAME, A, B)
