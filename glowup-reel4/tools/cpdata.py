import json,sys,random
random.seed(7)
D=int(sys.argv[1])
p=[.85,.75,.7,.9,.7,.65,.6,.75,.6,.7]
H=[[random.random()<p[h] or d in (0,1,2) and h<6 for d in range(31)] for h in range(10)]
rows=[[H[h][d] if d<D else False for d in range(31)] for h in range(10)]
rows+=[[None]*31 for _ in range(3)]
todo=[True,True,True,False,True,True,False]; goal=[300,2,2,5,18,3,24]
for i in range(7):
    r=[None]*31
    r[7]= todo[i] and D>=8*(1+i%3)
    r[25]= round(goal[i]*D/24) if D else 0
    rows.append(r)
print(json.dumps(rows,separators=(',',':')))
