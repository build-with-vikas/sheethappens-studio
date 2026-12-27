# find the burned-in caption in every frame (template match), save bbox + glyph mask
import cv2, numpy as np, json, glob
fr = sorted(glob.glob('ref/f*.jpg'))
g = cv2.imread(fr[39], 0)
x0,y0,x1,y1 = 120,160,980,370
crop = g[y0:y1, x0:x1]
m = ((crop > 238) | (crop < 70)).astype(np.uint8)
ys,xs = np.nonzero(m); bx0,by0,bx1,by1 = xs.min(),ys.min(),xs.max(),ys.max()
print('glyph bbox', bx0+x0,by0+y0,bx1+x0,by1+y0)
tpl = crop[by0:by1+1, bx0:bx1+1]; tm = m[by0:by1+1, bx0:bx1+1]
cv2.imwrite('ref_tpl.png', tpl); cv2.imwrite('ref_tplmask.png', tm*255)
out=[]
for i,f in enumerate(fr):
    im = cv2.imread(f,0)
    r = cv2.matchTemplate(im, tpl, cv2.TM_CCORR_NORMED, mask=tm*255)
    r[~np.isfinite(r)] = 0
    _,mx,_,loc = cv2.minMaxLoc(r)
    out.append([loc[0],loc[1],round(float(mx),3)])
json.dump({'w':int(tpl.shape[1]),'h':int(tpl.shape[0]),'loc':out}, open('text.json','w'))
for i in range(0,470,20): print(i+1, out[i])
