import sys; sys.path.insert(0,'tools'); import cv2, yw
for i,(d,ms) in enumerate([(0,None),(5.5,None),(13.3,None),(31,0.5)]):
    cv2.imwrite(f'/tmp/claude-0/s/999596275438/scratchpad/yt{i}.jpg', cv2.resize(yw.state(10,d,mood_sweep=ms),(711,786),interpolation=cv2.INTER_AREA))
