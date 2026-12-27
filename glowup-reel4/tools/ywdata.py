import json,sys
T,F=True,False
H=[l.split() for l in """TTTTTTTTFTTTTTTTFTFFTTFTTTTTTTT
FTFTTTTTTTTTTTFTFTFTFTTFTTTTFTT
FTFTTTTTTTTTTTFTFTFFFFFTFTTTFTT
TFTTTTTTTTTTTFFFFTTTFFFTFTFTFTT
TTTTTTTTFTTTTTTTFTFTTTFFTFTTFFT
FFFFTFTFFTFTTTTFFFFTFFFTFFFFFFT
TTTTTTTTTTTTTTTTTTTTTTTTTFTTFTT
FFFTTFTTFTTTTTFFFFTFTTTTTTTFFTT
TTTTTTTTTTTTTTTTFTTTTFFFTTTTFTT
FFTTTTFFFTTTTFTFFTTTFFFFTFFTFFT""".split('\n')]
H=[[c=='T' for c in l[0]] for l in H]
mood="😴 😐 😐 😄 😐 🙂 🙂 😄 😔 😄 😄 🙂 😄 😐 😔 🙂 😔 🙂 😴 😄 😐 😐 😔 🙂 😄 🙂 😐 😄 😔 🙂 😄".split()
sl=[7.5,6,6,7.5,8.5,8,7,7,6.5,7,7.5,7.5,7,8,6,6.5,6.5,8.5,5.5,9,6.5,6,5.5,6,5.5,6.5,7,8,6,5.5,7]
wa=[8,5,8,8,10,10,9,10,7,11,11,8,10,10,6,8,5,7,7,8,9,8,8,7,8,8,9,10,4,9,9]
fo=[2.5,1,.5,3,4,1.5,4.5,3.5,2,0,1.5,3.5,1.5,3,3,1.5,0,5,2,2,3,2.5,1,1,2,3,1.5,3,4.5,1,0]
mo=[8,37,60,37,20,12,40,34,50,35,0,2,101,15,25,23,14,19,34,30,32,53,37,146,36,37,16,20,38,59,30]
D=int(sys.argv[1]); rows=[]
for h in H: rows.append([h[i] if i<D else False for i in range(31)])
rows+= [[False]*31]*2 + [[None]*31]*3
for arr in (mood,sl,wa,fo,mo): rows.append([arr[i] if i<D else "" for i in range(31)])
print(json.dumps(rows,ensure_ascii=False,separators=(',',':')))
