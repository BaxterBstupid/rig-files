from pose import *
import pickle,json
b=open(U+'rs/lidar_into_rs_114923/lidar_114923_levelled.ply','rb').read();i=b.index(b'end_header')+11
P=np.frombuffer(b[i:],dtype=[('p','<f4',3),('c','u1',3)])['p'].astype(float);print(len(P),P.min(0),P.max(0))
t0=1798134577821998262;t=lambda n:(int(n[4:23])-t0)/1e9;W,H=192,120;res={}
for n in L:
    _,Z,I=render(V,T,UV,np.zeros((8,8,3),np.uint8),C[n],.1)
    q=proj(P,C[n],.1);x,y=np.round(q[:,0]).astype(int),np.round(q[:,1]).astype(int);k=(q[:,2]>.3)&(x>=0)&(x<W)&(y>=0)&(y<H);D_=np.full((H,W),99.);np.minimum.at(D_,(y[k],x[k]),q[k,2])
    m=(I>=0);h=m&(D_<98);bl=(D_<Z-.35)&h;res[n]=(m.mean(),h.sum(),bl.sum()/max(1,h.sum()))
pickle.dump(res,open('occ.pkl','wb'))
import collections;g=collections.defaultdict(list)
for n in L:g[int(t(n))].append(res[n])
for k in sorted(g): print(k,'photos',len(g[k]),'corner fills %.2f blocked median %.2f'%(np.median([r[0] for r in g[k]]),np.median([r[2] for r in g[k]])))
B=[n for n in L if res[n][2]>.8];print('blocked>80%',len(B),'blocked>50%',sum(res[n][2]>.5 for n in L),sorted({int(t(n)) for n in B}))
