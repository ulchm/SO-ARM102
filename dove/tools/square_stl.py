import struct,sys,math
for f in sys.argv[1:]:
    d=open(f,'rb').read(); n=struct.unpack('<I',d[80:84])[0]; T=[struct.unpack('<12f',d[84+50*i:132+50*i]) for i in range(n)]
    best=(0,0)
    for t in T:
        v=[t[3+3*j:6+3*j] for j in range(3)]
        if abs(t[2])<.1:
            for a,b in((0,1),(1,2),(2,0)):
                if abs(v[a][2])<1e-3 and abs(v[b][2])<1e-3:
                    L=math.hypot(v[a][0]-v[b][0],v[a][1]-v[b][1])
                    if L>best[0]+1e-3: best=(L,math.atan2(v[b][1]-v[a][1],v[b][0]-v[a][0]))
    c,s=math.cos(-best[1]),math.sin(-best[1]); out=[]
    for t in T:
        r=[]
        for j in range(4): x,y,z=t[3*j:3*j+3]; r+=[c*x-s*y,s*x+c*y,z]
        out.append(r)
    lo=[min(r[3+3*j+i] for r in out for j in range(3)) for i in range(3)]; hi=[max(r[3+3*j+i] for r in out for j in range(3)) for i in range(3)]
    ctr=[(lo[0]+hi[0])/2,(lo[1]+hi[1])/2,lo[2]]
    with open(f,'wb') as o:
        o.write(b'SO-ARM102 camera mount'.ljust(80,b' ')+struct.pack('<I',n))
        for r in out:
            for j in range(1,4):
                for i in range(3): r[3*j+i]-=ctr[i]
            o.write(struct.pack('<12fH',*r,0))
    print(f.split('/')[-1],[round(h-l,3) for l,h in zip(lo,hi)])
