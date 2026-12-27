import cv2, numpy as np, json
res={}
vis=[]
for i in range(84,170):
    im=cv2.imread(f'ref/f{i:04d}.jpg'); g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY)
    b=(g>120).astype(np.uint8)
    b=cv2.morphologyEx(b,cv2.MORPH_OPEN,np.ones((5,5),np.uint8))
    n,lab,st,cen=cv2.connectedComponentsWithStats(b)
    best=None
    for k in range(1,n):
        x,y,w,h,a=st[k]
        cx,cy=cen[k]
        # the screen: a large blob in the laptop's area, not touching the frame's left/right edges much
        if a<4000 or cy<350 or cy>1200 or x<=2: continue
        m=(lab==k).astype(np.uint8)
        cnts,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
        c=max(cnts,key=cv2.contourArea)
        hull=cv2.convexHull(c)
        sol=cv2.contourArea(c)/max(1,cv2.contourArea(hull))
        if sol<0.85: continue
        if best is None or a>best[0]: best=(a,hull,k)
    if best:
        hull=best[1]
        ap=cv2.approxPolyDP(hull,0.02*cv2.arcLength(hull,True),True)
        res[i]=ap.reshape(-1,2).tolist()
    if i in (86,88,90,92,95,100,110,125,150,169):
        v=im.copy()
        if best: cv2.polylines(v,[ap],True,(0,0,255),4)
        vis.append(cv2.resize(v,(270,480)))
json.dump(res,open('screen2_raw.json','w'))
cv2.imwrite('/tmp/claude-0/s/999596275438/scratchpad/s2det.jpg',np.hstack(vis))
print({k:len(v) for k,v in list(res.items())[::6]})
