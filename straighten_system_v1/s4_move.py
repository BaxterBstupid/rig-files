"""STEP 4: one solve for the whole scene. Edges go to their straight lines, flat areas to their planes, misplaced areas to where the photos agree; everything between follows smoothly. The paint travels with the surface."""
from s1_lines import *
from scipy.spatial import cKDTree
import scipy.sparse as sp
from scipy.sparse.linalg import cg
import s3_blobs as s3
t=time.time();VN=s3.VN;nV=len(V)
E=np.vstack([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]);E=np.unique(np.sort(E,1),axis=0);tg=[]   # (vertex, target move, weight, kind)
# ---- flat areas
fn=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]);ar=np.linalg.norm(fn,axis=1)/2;fn/=2*ar[:,None]+1e-15;ce=V[T].mean(1)
big=ar<4e-4;tr=cKDTree(V);rng=np.random.default_rng(1)
S_=rng.choice(nV,60000,p=None);free=np.ones(len(S_),bool);SN=VN[S_]
nb=tr.query(V[S_],k=40,distance_upper_bound=.06)[1];nb[nb==nV]=0;SN=VN[nb].mean(1);SN/=np.linalg.norm(SN,axis=1)[:,None]+1e-9
planes=[]
for _ in range(14):
    best=(0,)
    idx=np.where(free)[0]
    if len(idx)<1500: break
    for _2 in range(500):
        i=rng.choice(idx);n=SN[i];d=V[S_[i]]@n;k=free&(np.abs(V[S_]@n-d)<.015)&(SN@n>.9)
        if k.sum()>best[0]: best=(k.sum(),n,d)
    c,n,d=best
    for _3 in range(8):
        k=free&(np.abs(V[S_]@n-d)<.015)&(SN@n>.9);Q=V[S_][k];m=Q.mean(0);n2=np.linalg.svd(Q-m,full_matrices=False)[2][2];n=n2*np.sign(n2@n);d=m@n
    k=free&(np.abs(V[S_]@n-d)<.03)&(SN@n>.8);k1=free&(np.abs(V[S_]@n-d)<.015)&(SN@n>.9)
    if k1.sum()<900: break
    free&=~k;ext=np.sort(np.ptp(V[S_][k1],0))[::-1];planes.append((n,d,k1.sum(),ext));print('flat area',n.round(2),'spots',k1.sum(),'size m',ext.round(2)[:2])
# square them up: floor first, then walls at right angles to it if within 4 degrees
fl=max(planes,key=lambda p:p[2]*(abs(p[0][2])>.9));up=fl[0]*np.sign(fl[0][2]);print('floor tilt deg',np.degrees(np.arccos(abs(up[2]))).round(2))
P2=[]
for n,d,c,ext in planes:
    a=np.degrees(np.arcsin(np.clip(n@up,-1,1)));m=n
    if abs(a)<4: m=n-(n@up)*up
    elif abs(a)>86: m=up*np.sign(n@up)
    m=m/np.linalg.norm(m);k=(np.abs(V[S_]@n-d)<.015)&(SN@n>.9);dd=np.median(V[S_][k]@m);P2.append((m,dd,c));print('  angle to floor %.1f -> squared by %.2f deg'%(a,np.degrees(np.arccos(min(1,m@n)))))
pickle.dump(P2,open('planes.pkl','wb'))
nb=tr.query(V,k=24,distance_upper_bound=.05)[1];nb[nb==nV]=0;VS=VN[nb].mean(1);VS/=np.linalg.norm(VS,axis=1)[:,None]+1e-9
for m,dd,c in P2:
    r=V@m-dd;k=np.where((np.abs(r)<.02)&(VS@m>.85))[0];tg.append((k,-r[k][:,None]*m,np.full(len(k),.6)))
# ---- places the photos put elsewhere (neighbours vote)
B=np.load('blob.npz');P,N,res,tex,OFF,span,ix=[B[k] for k in('P','N','res','tex','OFF','span','ix')];tp=cKDTree(P);nn=tp.query(P,k=30,distance_upper_bound=.035)[1];bad=nn==len(P);nn[bad]=0
W=(~bad)&((N[nn]*N[:,None]).sum(2)>.5)&(tex[nn]>5)&(span[nn]>10);R=np.nan_to_num(res)[nn]*W[:,:,None];cnt=W.sum(1);ag=R.sum(1)/np.maximum(cnt,1)[:,None]
z=len(OFF)//2;bi=ag.argmax(1);bs=ag.max(1);gain=bs-ag[:,z];mv_=(cnt>=8)&(bs>.3)&(gain>.08)&(bi>0)&(bi<len(OFF)-1);print('spots moved by the photos',mv_.sum(),'of',len(P),'median move cm',np.median(np.abs(OFF[bi[mv_]]))*100)
keep=(cnt>=8)&(bs>.3)&(bi==z)
tg.append((ix[mv_],N[mv_]*OFF[bi[mv_]][:,None],np.clip(gain[mv_]*4,.2,1.2)));tg.append((ix[keep],np.zeros((keep.sum(),3)),np.full(keep.sum(),.5)))
np.savez('agg.npz',ag=ag,cnt=cnt,bi=bi,bs=bs)
# ---- straight edges
import s2_merge as s2
K_=pickle.load(open('lines.pkl','rb'));acc={}
ZZ={n:render(V,T,UV,np.zeros((8,8,3),np.uint8),dict(C[n],k=np.zeros(3)),.5)[1] for n in s2.names}
for li,r in enumerate(K_):
    X,Y=r['X'],r['Y'];l=np.linalg.norm(Y-X);u=(Y-X)/l
    for j in r['js']:
        n=s2.names[int(s2.A[j,0])];K=s2.KS[n];a,b=s2.A[j,1:3],s2.A[j,3:5];m=max(3,int(np.hypot(*(b-a))/3));q=a+(b-a)*np.linspace(.03,.97,m)[:,None];dr=(b-a)/np.hypot(*(b-a));nr=np.array([-dr[1],dr[0]])
        zs=[]
        for o in(-3,0,3):
            w=q+nr*o;zs.append(ZZ[n][(w[:,1]/2).astype(int).clip(0,599),(w[:,0]/2).astype(int).clip(0,959)])
        zz=np.min(zs,0);g=zz<50;ray=np.c_[(q[:,0]-K[0,2])/K[0,0],(q[:,1]-K[1,2])/K[1,1],np.ones(m)]@C[n]['R'];G=C[n]['C']+ray*zz[:,None]
        w0=X-C[n]['C'];bb=ray@u;cc=(ray**2).sum(1);d=u@w0;e=ray@w0;s=(bb*e-cc*d)/(cc-bb*bb+1e-12);g&=(s>-.01)&(s<l+.01);H=X+np.outer(s,u);D=H-G;g&=np.linalg.norm(D,axis=1)<.08
        if g.any():
            v=tr.query(G[g])[1]
            for a_,b_ in zip(v,D[g]): acc.setdefault(int(a_),[]).append(b_)
vk=np.array([k for k,v in acc.items() if len(v)>=2]);vd=np.array([np.median(acc[k],0) for k in vk]);vw=np.array([min(4.,1+.3*len(acc[k])) for k in vk]);tg.append((vk,vd,vw));print('surface points tied to straight edges',len(vk),'median move cm',(np.median(np.linalg.norm(vd,axis=1))*100).round(2))
# ---- solve
w=np.zeros(nV);b=np.zeros((nV,3))
for k,d,c in tg: np.add.at(w,k,c);np.add.at(b,k,d*c[:,None])
el=np.linalg.norm(V[E[:,0]]-V[E[:,1]],axis=1);ew=np.clip(.008/np.maximum(el,1e-4),.1,2.);Lp=sp.coo_matrix((np.r_[-ew,-ew],(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),shape=(nV,nV)).tocsr();Lp=Lp+sp.diags(-np.asarray(Lp.sum(1)).ravel());AA=Lp*1.2+sp.diags(w+.004)
pre=sp.diags(1/AA.diagonal());D=np.stack([cg(AA,b[:,k],rtol=1e-5,maxiter=800,M=pre)[0] for k in range(3)],1)
np.savez('moved.npz',V=V+D,D=D);print('moved: median %.1f mm, 90%% %.1f mm, max %.0f mm'%tuple(np.percentile(np.linalg.norm(D,axis=1)*1000,[50,90,100])),round(time.time()-t),'s')
