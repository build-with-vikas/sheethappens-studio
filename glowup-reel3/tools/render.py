import sys, json; sys.path.insert(0, 'tools')
import cv2, numpy as np, content as C
FPS = 30; N = 469
raw = {int(k): np.float32(v) for k, v in json.load(open('screen2_raw.json')).items() if len(v) == 4}
def order(q):
    s = q.sum(1); d = q[:, 0] - q[:, 1]
    return np.float32([q[s.argmin()], q[d.argmax()], q[s.argmax()], q[d.argmin()]])  # TL TR BR BL
S2 = {i: order(q) for i, q in raw.items() if i >= 89}
ks = sorted(S2)
S2s = {i: np.median([S2[j] for j in ks if abs(j - i) <= 2], axis=0) for i in ks}
rect = lambda x0, y0, x1, y1: np.float32([[x0, y0], [x1, y0], [x1, y1], [x0, y1]])
SHOTS = {
  3: dict(a=169, b=285, R=rect(25, 290, 340, 620), Q=np.float32([[250, 606], [1090, 574], [1120, 1450], [316, 1540]]), donut=(None, None), chart=(None, None)),
  4: dict(a=286, b=391, R=rect(20, 170, 880, 580), Q=np.float32([[165, 318], [980, 334], [885, 895], [88, 772]]), donut=(10.6, 12.0), chart=(9.9, 11.4)),
  5: dict(a=392, b=468, R=rect(378, 565, 622, 805), Q=np.float32([[402, 588], [915, 624], [788, 1128], [278, 1035]]), donut=(13.3, 14.8), chart=(0, 0.01)),
}
def textmask(f):
    m = np.full((1920, 1080), 255, np.uint8)
    if f < 289: m[160:365, 130:960] = 0
    else: m[1300:1510, 130:960] = 0
    return m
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
    out = np.zeros_like(m); cv2.drawContours(out, cs, -1, 1, -1)
    return out
# per-shot tracking
Hs = {}
for s, cfg in SHOTS.items():
    H0 = cv2.getPerspectiveTransform(cfg['R'], cfg['Q'])
    T = np.eye(3)
    prev = cv2.imread(f"ref/f{cfg['a']+1:04d}.jpg", 0)
    Hs[cfg['a']] = H0
    for f in range(cfg['a'] + 1, cfg['b'] + 1):
        cur = cv2.imread(f'ref/f{f+1:04d}.jpg', 0)
        m = cv2.bitwise_and((prev > 95).astype(np.uint8) * 255, textmask(f - 1))
        p0 = cv2.goodFeaturesToTrack(prev, 600, 0.01, 12, mask=m)
        p1, st, _ = cv2.calcOpticalFlowPyrLK(prev, cur, p0, None, winSize=(31, 31), maxLevel=4)
        g0, g1 = p0[st == 1], p1[st == 1]
        if len(g0) >= 12:
            Hd, inl = cv2.findHomography(g0, g1, cv2.RANSAC, 3)
            if Hd is not None: T = Hd @ T
        Hs[f] = T @ H0
        prev = cur
    print('tracked shot', s)
def shot_of(f):
    for s, c in SHOTS.items():
        if c['a'] <= f <= c['b']: return s, c
    return None, None
R2 = rect(0, 0, 1200, 750)
for f in range(N):
    t = f / FPS
    fr = cv2.imread(f'ref/f{f+1:04d}.jpg')
    g = cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY)
    H = None; mask = None
    if f in S2s:
        H = cv2.getPerspectiveTransform(R2, S2s[f]); img = C.state(t)
        mask = np.zeros(g.shape, np.uint8); cv2.fillPoly(mask, [S2s[f].astype(np.int32)], 1)
        mask = cv2.erode(mask, np.ones((3, 3), np.uint8))
    else:
        s, c = shot_of(f)
        if s:
            H = Hs[f]; img = C.state(t, donut=c['donut'], chart=c['chart'])
            cen = H @ np.array([600, 600, 1.0]); cen = cen[:2] / cen[2]
            c0 = c['R'].mean(0); cc = H @ np.array([c0[0], c0[1], 1.0]); cc = cc[:2] / cc[2]
            mask = screen_mask(g, cc)
    if H is not None:
        bg = np.full((1203 + 800, 1200 + 800, 3), (211, 237, 226), np.uint8)   # the sheet's own green beyond its edge
        bg[400:1603, 400:1600] = img
        Hp = H @ np.array([[1, 0, -400], [0, 1, -400], [0, 0, 1.0]])
        warped = cv2.warpPerspective(bg, Hp, (1080, 1920), flags=cv2.INTER_LINEAR)
        warped = cv2.GaussianBlur(warped, (0, 0), 0.7)
        L = cv2.GaussianBlur(g.astype(np.float32), (0, 0), 40)
        ref = np.percentile(L[mask > 0], 90) if mask.sum() else 1
        light = np.clip((L / max(ref, 1)) ** 0.6, 0.78, 1.04)[..., None]
        warped = np.clip(warped.astype(np.float32) * light, 0, 255)
        a = cv2.GaussianBlur(mask.astype(np.float32), (0, 0), 1.2)[..., None]
        fr = (fr.astype(np.float32) * (1 - a) + warped * a).astype(np.uint8)
    cv2.imwrite(f'comp/c{f:04d}.png', fr)
print('done')
