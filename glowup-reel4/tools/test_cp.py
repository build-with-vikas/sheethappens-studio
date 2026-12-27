import sys; sys.path.insert(0,'tools'); import cv2, cp
for i,d in enumerate([0,5.5,15.3,24]):
    cv2.imwrite(f'/tmp/claude-0/s/999596275438/scratchpad/ct{i}.jpg', cv2.resize(cp.state(10,d),(711,946),interpolation=cv2.INTER_AREA))
cv2.imwrite('/tmp/claude-0/s/999596275438/scratchpad/ctz.png', cp.state(10,15.3)[440:1700,0:1300])
