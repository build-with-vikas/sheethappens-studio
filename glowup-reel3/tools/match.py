import cv2, numpy as np, json
raw=json.load(open('screen2_raw.json'))
q=np.array(raw['168'],np.int32)
s=cv2.SIFT_create(10000)
A=cv2.imread('ref/f0169.jpg',0)
ma=np.zeros_like(A); cv2.fillPoly(ma,[q],255); ma=cv2.erode(ma,np.ones((9,9),np.uint8))
ka,da=s.detectAndCompute(A,ma)
print('A feats',len(ka))
bf=cv2.BFMatcher()
def tmask(B):
    m=np.full_like(B,255); m[170:355,140:950]=0; m[1310:1500,140:950]=0; return m
for f in (170,240,287,340,393,440):
    B=cv2.imread(f'ref/f{f:04d}.jpg',0)
    kb,db=s.detectAndCompute(B,tmask(B))
    m=bf.knnMatch(da,db,k=2)
    good=[a for a,b in m if a.distance<0.8*b.distance]
    pa=np.float32([ka[g.queryIdx].pt for g in good]); pb=np.float32([kb[g.trainIdx].pt for g in good])
    H,inl=cv2.findHomography(pa,pb,cv2.RANSAC,10) if len(good)>=8 else (None,None)
    print(f,len(good),int(inl.sum()) if inl is not None else 0)
