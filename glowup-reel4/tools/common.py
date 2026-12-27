import cv2, numpy as np
def clamp(x): return max(0.0, min(1.0, x))
def ease(x): x = clamp(x); return 1 - (1 - x) ** 3
def smooth(x): x = clamp(x); return x * x * (3 - 2 * x)
def rect(x0, y0, x1, y1): return np.float32([[x0, y0], [x1, y0], [x1, y1], [x0, y1]])
def pop(dst, patch, x0, y0, k):
    """paste patch at x0,y0 scaled 0.55->1.08->1 by k (0..1)"""
    if k <= 0: return
    h, w = patch.shape[:2]
    s = 0.55 + 0.53 * ease(k / 0.7) - 0.08 * smooth((k - 0.7) / 0.3) if k < 1 else 1.0
    sw, sh = max(1, int(w * s)), max(1, int(h * s))
    p = cv2.resize(patch, (sw, sh), interpolation=cv2.INTER_AREA)
    ox, oy = x0 + (w - sw) // 2, y0 + (h - sh) // 2
    a0, b0 = max(0, -ox), max(0, -oy)
    ox2, oy2 = max(ox, 0), max(oy, 0)
    hh = min(sh - b0, dst.shape[0] - oy2); ww = min(sw - a0, dst.shape[1] - ox2)
    dst[oy2:oy2 + hh, ox2:ox2 + ww] = p[b0:b0 + hh, a0:a0 + ww]
def blend(a, b, k):
    if k <= 0: return a
    if k >= 1: return b
    return cv2.addWeighted(a, 1 - k, b, k, 0)
