import numpy as np, wave
def rd(p):
    w=wave.open(p); n=w.getnframes(); ch=w.getnchannels(); sr=w.getframerate()
    a=np.frombuffer(w.readframes(n),np.int16 if w.getsampwidth()==2 else np.int32).astype(np.float32)
    a=a.reshape(-1,ch); a/= 32768 if w.getsampwidth()==2 else 2**31
    return a,sr
m,sr=rd('../glowup-reel2/audio/music.wav')
m=m[:int(15.63*sr)].copy(); L=len(m); print("music s", L/sr)
fade=np.linspace(1,0,int(1.2*sr)); m[-len(fade):]*=fade[:,None]
def tick(f=2600,dur=0.03,g=0.18):
    t=np.arange(int(dur*sr))/sr; return g*np.sin(2*np.pi*f*t)*np.exp(-t*140)
def put(x,t):
    i=int(t*sr); x=x[:max(0,L-i)]; m[i:i+len(x)]+=x[:,None]
for n in range(36): put(tick(2400+40*(n%6)), 5.95+n*0.085)
def bell(f,g=0.12,dur=0.8):
    t=np.arange(int(dur*sr))/sr; return g*(np.sin(2*np.pi*f*t)+0.4*np.sin(2*np.pi*2*f*t))*np.exp(-t*5)
put(bell(1046),2.95); put(bell(784),9.9); put(bell(1046),13.3); put(bell(1318,0.1),14.8)
m/=max(1,np.abs(m).max()/0.95)
w=wave.open('mix_raw.wav','wb'); w.setnchannels(m.shape[1]); w.setsampwidth(2); w.setframerate(sr)
w.writeframes((m*32767).astype(np.int16).tobytes()); w.close(); print('ok', sr)
