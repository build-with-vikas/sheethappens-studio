import cv2, numpy as np
im=cv2.imread('capy.webp'); h,w=im.shape[:2]; print(w,h)
b,g,r=[im[...,i].astype(int) for i in range(3)]
box=np.zeros((h,w),bool); box[600:790,390:615]=True
orange=(r>220)&(g>120)&(g<180)&(b<90)&box
lg=(abs(r-215)<25)&(abs(g-232)<20)&(abs(b-200)<30)&box
ring=orange|lg
ys,xs=np.nonzero(ring)
# fit circle centre by least squares to ring pixels (both radii) -> use centroid of ring
cx,cy=xs.mean(),ys.mean()
d=np.hypot(xs-cx,ys-cy)
print('centre',cx,cy,'r',np.percentile(d,3),np.percentile(d,97),'n',len(xs))
oy,ox=np.nonzero(orange); a=np.degrees(np.arctan2(oy-cy,ox-cx))
print('orange angle range',a.min(),a.max(), 'lg colour', im[lg].mean(0))
# chart area
cb=im[600:780,690:1170]
print('chart bg col 1100', im[620:770:30,1100])
