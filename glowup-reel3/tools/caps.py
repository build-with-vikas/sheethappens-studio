from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont
import glob, os
for n in ('display', 'ui'):
    f = TTFont(f'../glowup-reel1/fonts/{n}.woff2'); f.flavor = None; f.save(f'{n}.ttf')
INK, RED, BUT = (22, 48, 59), (214, 56, 27), (255, 223, 107)
def font(path, size, wght):
    ft = ImageFont.truetype(path, size)
    try: ft.set_variation_by_axes([wght])
    except Exception: pass
    return ft
F1 = font('display.ttf', 70, 800); F2 = font('ui.ttf', 40, 600); F3 = font('display.ttf', 74, 800)
def box(d, y0, y1):
    d.rounded_rectangle([110, y0, 970, y1], radius=36, fill=BUT)
def top(im):
    d = ImageDraw.Draw(im); box(d, 150, 375)
    for i, l in enumerate(['I quit every habit tracker', 'by day 3. Except this one.']):
        d.text((540, 215 + i * 92), l, font=F1, fill=INK, anchor='mm')
def bottom(im, k):
    d = ImageDraw.Draw(im); box(d, 1290, 1520)
    d.text((540, 1350), 'Capy Club habit tracker', font=F2, fill=INK, anchor='mm')
    d.text((540, 1445), 'glowuptemplates.in', font=F3, fill=RED, anchor='mm')
os.makedirs('final', exist_ok=True)
for p in sorted(glob.glob('comp/c*.png')):
    f = int(p[-8:-4]); im = Image.open(p).convert('RGB')
    if f < 289: top(im)
    else: bottom(im, f)
    im.save(f'final/{f:04d}.png')
print('ok')
