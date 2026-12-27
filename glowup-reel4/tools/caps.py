import cv2, numpy as np, json, glob, os, math
import sys
R3 = '../glowup-reel3/'; NAME = sys.argv[1]
from PIL import Image, ImageDraw, ImageFont
tj = json.load(open(R3+'text.json')); TW, TH = tj['w'], tj['h']
gm = cv2.imread(R3+'ref_tplmask.png', 0)
_c = cv2.imread(R3+'ref/f0040.jpg')[183:183 + TH, 151:151 + TW]
_h = cv2.cvtColor(_c, cv2.COLOR_BGR2HSV)
emo = ((_h[..., 1] > 90) & (_h[..., 2] > 80)).astype(np.uint8) * 255
emo = cv2.dilate(emo, np.ones((25, 25), np.uint8))
gm = cv2.dilate(cv2.bitwise_or(gm, emo), np.ones((9, 9), np.uint8))
def F(size): f = ImageFont.truetype(R3+'display.ttf', size); f.set_variation_by_name('ExtraBold'); return f
WHITE, YEL, DARK = (255, 255, 255), (255, 223, 107), (17, 24, 28)
def line(d, y, parts, size, scale=1.0):
    f = F(int(size * scale)); sw = max(6, int(size * 0.13 * scale))
    widths = [d.textlength(t, font=f) for t, _ in parts]; x = 540 - sum(widths) / 2
    for (t, c), w in zip(parts, widths):
        d.text((x, y), t, font=f, fill=c, anchor='lm', stroke_width=sw, stroke_fill=DARK); x += w
HOOK = {'cp': ([('I quit every habit', WHITE)], [('tracker by ', WHITE), ('day 3.', YEL)], [('Except this one.', YEL)]),
        'yw': ([('Tick one box a day.', WHITE)], [('Everything else', WHITE)], [('fills itself.', YEL)])}
os.makedirs(f'final_{NAME}', exist_ok=True)
for p in sorted(glob.glob(f'comp_{NAME}/c*.png')):
    f = int(p[-8:-4]); t = f / 30
    comp = cv2.imread(p); ref = cv2.imread(R3+f'ref/f{f+1:04d}.jpg')
    x, y = 151, (183 if f < 289 else 1326)
    m = np.zeros(comp.shape[:2], np.uint8); m[y:y + TH, x:x + TW] = gm[:TH, :TW]
    if f < 289: m[250:365, 715:835] = 255
    else: m[1390:1505, 690:835] = 255
    same = (np.abs(comp.astype(int) - ref.astype(int)).max(2) < 10).astype(np.uint8) * 255
    m = cv2.bitwise_and(m, same)
    if m.any(): comp = cv2.inpaint(comp, m, 7, cv2.INPAINT_TELEA)
    im = Image.fromarray(cv2.cvtColor(comp, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(im)
    if f < 289:
        L1, L2, L3 = HOOK[NAME]
        line(d, 250, L1, 92)
        line(d, 350, L2, 92)
        if t >= 2.9:   # pops in as the laptop opens
            k = min(1, (t - 2.9) / 0.18); s = 1 + 0.25 * math.sin(k * math.pi) if k < 1 else 1
            line(d, 460, L3, 92, scale=(0.6 + 0.4 * k) * s if k < 1 else 1)
    else:
        line(d, 1340, [('Want this template?', WHITE)], 70)
        pulse = 1 + 0.05 * max(0, math.sin((t - 9.6) * 2 * math.pi / 1.0)) ** 4
        line(d, 1460, [('Comment ', WHITE), ('\u201cLINK\u201d', YEL)], 112, scale=pulse)
    im.save(f'final_{NAME}/{f:04d}.png')
print('ok')
