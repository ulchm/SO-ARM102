"""Helpers for checking parts against the arm: load meshes from custom/manual/mesh into the wrist frame and cut sections.
Wrist frame: origin on the wrist flex axis, -x forward, y across, z along the flex axis."""
import numpy as np
import os
M=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','manual','mesh','')
def stl(p):
    b=open(p,'rb').read();k=int.from_bytes(b[80:84],'little')
    return np.frombuffer(b[84:84+50*k],dtype=np.dtype([('n','<3f4'),('v','<9f4'),('a','<u2')]))['v'].reshape(-1,3).astype(float)
def asm(n):
    v=stl(M+n+'.stl');return np.c_[v[:,1]+132.217-69.3,v[:,2]-150.35+17.3,v[:,0]+.048].reshape(-1,3,3)
def armf(n):
    v=stl(M+n+'.stl');return (v+[-69.3,17.3,0]).reshape(-1,3,3)
def segs(T,ax,c):
    c+=1.3e-4;d=T[:,:,ax]-c;m=(d.min(1)<0)&(d.max(1)>0);T=T[m];d=d[m];o=[i for i in range(3) if i!=ax];out=[]
    for t,e in zip(T,d):
        p=[]
        for i,j in((0,1),(1,2),(2,0)):
            if e[i]*e[j]<0: p.append((t[i]+(t[j]-t[i])*e[i]/(e[i]-e[j]))[o])
        if len(p)==2: out.append(p)
    return np.array(out)
