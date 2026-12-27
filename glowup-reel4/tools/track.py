# Camera tracking of the reference footage, shared by both reels.
import json, cv2, numpy as np
REF = '../glowup-reel3/ref'
raw = {int(k): np.float32(v) for k, v in json.load(open('../glowup-reel3/screen2_raw.json')).items() if len(v) == 4}
def order(q):
    s = q.sum(1); d = q[:, 0] - q[:, 1]
    return np.float32([q[s.argmin()], q[d.argmax()], q[s.argmax()], q[d.argmin()]])
S2 = {i: order(q) for i, q in raw.items() if i >= 89}
ks = sorted(S2)
S2s = {i: np.median([S2[j] for j in ks if abs(j - i) <= 2], axis=0) for i in ks}
SH = {3: (169, 285, [[250, 606], [1090, 574], [1120, 1450], [316, 1540]]),
      4: (286, 391, [[165, 318], [980, 334], [885, 895], [88, 772]]),
      5: (392, 468, [[402, 588], [915, 624], [788, 1128], [278, 1035]])}
# the anchor rects used when Q was picked (content coords of the old Capy picture)
R0 = {3: (25, 290, 340, 620), 4: (20, 170, 880, 580), 5: (378, 565, 622, 805)}
def textmask(f):
    m = np.full((1920, 1080), 255, np.uint8)
    if f < 289: m[160:365, 130:960] = 0
    else: m[1300:1510, 130:960] = 0
    return m
T = {}
for s, (a, b, Q) in SH.items():
    Tc = np.eye(3); T[a] = Tc.copy()
    prev = cv2.imread(f'{REF}/f{a+1:04d}.jpg', 0)
    for f in range(a + 1, b + 1):
        cur = cv2.imread(f'{REF}/f{f+1:04d}.jpg', 0)
        m = cv2.bitwise_and((prev > 95).astype(np.uint8) * 255, textmask(f - 1))
        p0 = cv2.goodFeaturesToTrack(prev, 600, 0.01, 12, mask=m)
        p1, st, _ = cv2.calcOpticalFlowPyrLK(prev, cur, p0, None, winSize=(31, 31), maxLevel=4)
        g0, g1 = p0[st == 1], p1[st == 1]
        if len(g0) >= 12:
            Hd, _ = cv2.findHomography(g0, g1, cv2.RANSAC, 3)
            if Hd is not None: Tc = Hd @ Tc
        T[f] = Tc.copy(); prev = cur
np.savez('track.npz', S2=json.dumps({k: v.tolist() for k, v in S2s.items()}), T=json.dumps({k: v.tolist() for k, v in T.items()}))
print('ok')
