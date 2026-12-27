import sys; sys.path.insert(0,'tools')
import cv2, numpy as np, content as C
ims=[C.state(t, donut=(10,11.5), chart=(10,11.5)) for t in (3,6.5,8,10.5,12)]
cv2.imwrite('/tmp/claude-0/s/999596275438/scratchpad/ctest.jpg', np.hstack([cv2.resize(i,(480,480)) for i in ims]))
