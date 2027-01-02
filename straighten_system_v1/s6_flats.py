"""STEP 5: propose a flat piece between every pair of matching straight edges. The photos vote on each: it stays only if photos from different sides show the same picture on it, and show it best at that exact depth."""
from s1_lines import *
import s2_merge as s2
t=time.time();K_=pickle.load(open('lines.pkl','rb'));G_={n:cv2.GaussianBlur(cv2.cvtColor(cv2.imread(PH[n]),6).astype(np.float32),(0,0),.8) for n in good};ZB={n:render(V,T,UV,np.zeros((8,8,3),np.uint8),C[n],.5)[1] for n in good}
Lx=np.array([r['X'] for r in K_]);Ly=np.array([r['Y'] for r in K_]);Lu=(Ly-Lx);Ll=np.linalg.norm(Lu,axis=1);Lu/=Ll[:,None]
SH=np.arange(-6,6.1,1.)/100
def quad(i,j):
    u=Lu[i];v=Lu[j]*np.sign(Lu[j]@u)
    if v@u<np.cos(np.radians(4)): return None
    a=np.sort([(p-Lx[i])@u for p in(Lx[i],Ly[i])]);b=np.sort([(p-Lx[i])@u for p in(Lx[j],Ly[j])]);lo,hi=max(a[0],b[0]),min(a[1],b[1]);s=min(Ll[i],Ll[j])
    if hi-lo<.6*s or hi-lo<.08: return None
    # run to the longer edge's ends only where both nearly agree
    lo2=min(a[0],b[0]) if abs(a[0]-b[0])<.06 else lo;hi2=max(a[1],b[1]) if abs(a[1]-b[1])<.06 else hi
    at=lambda k,x:(lambda P,w,t0:P+w*((x-t0)/(w@u)))(Lx[k],Lu[k],(Lx[k]-Lx[i])@u)
    q=np.array([at(i,lo2),at(i,hi2),at(j,hi2),at(j,lo2)]);d=np.linalg.norm(q[3]-q[0]);d2=np.linalg.norm(q[2]-q[1])
    if not(.02<min(d,d2) and max(d,d2)<.9): return None
    return q
def grid(q,m=3.,mx=(90,60)):
    w,h=np.linalg.norm(q[1]-q[0]),np.linalg.norm(q[3]-q[0]);st=.003;nu,nv=int(np.clip(w/st,12,mx[0])),int(np.clip(h/st,8,mx[1]));e=.006;s=np.linspace(-e/w,1+e/w,nu);r=np.linspace(-e/h,1+e/h,nv);S_,R=np.meshgrid(s,r);S_,R=S_[...,None],R[...,None];return (q[0]*(1-S_)+q[1]*S_)*(1-R)+(q[3]*(1-S_)+q[2]*S_)*R
def vote(q,shifts=SH,maxp=10):
    n_=np.cross(q[1]-q[0],q[3]-q[0]);n_/=np.linalg.norm(n_);ce=q.mean(0);W=grid(q);sh=W.shape[:2];W=W.reshape(-1,3);ca=[]
    for n in good:
        c=C[n];v=c['C']-ce;d=np.linalg.norm(v);cs=abs(v@n_)/d
        if cs<.25: continue
        p=proj(W,c,1.)
        if (p[:,2]<.2).any() or p[:,0].min()<5 or p[:,0].max()>1914 or p[:,1].min()<5 or p[:,1].max()>1194: continue
        zz=ZB[n][(p[:,1]/2).astype(int),(p[:,0]/2).astype(int)]
        if np.mean(zz<p[:,2]-.10)>.15: continue
        ca.append((cs/d,n,v/d))
    if len(ca)<4: return None
    ca.sort(key=lambda x:-x[0]);se=[ca[0]]
    while len(se)<min(maxp,len(ca)):
        r=max((c for c in ca if all(c[1]!=s[1] for s in se)),key=lambda c:min(20,min(np.degrees(np.arccos(min(1,c[2]@s[2]))) for s in se))*c[0]);se.append(r)
    dr=np.array([s[2] for s in se]);ang=np.degrees(np.arccos(np.clip(dr@dr.T,-1,1)));iu=np.triu_indices(len(se),1);ok=ang[iu]>8
    if ok.sum()<3: return None
    o=[]
    for s in shifts:
        I=[]
        for _,n,_v in se:
            p=proj(W+s*n_,C[n],1.).astype(np.float32);x=cv2.remap(G_[n],p[:,0:1],p[:,1:2],1)[:,0];I.append((x-x.mean())/(x.std()+3))
        I=np.array(I);M=(I@I.T/I.shape[1])[iu][ok];o.append(np.median(M))
    return np.array(o),[s[1] for s in se],ang.max(),n_
def one(ij):
    q=quad(*ij)
    if q is None: return None
    v=vote(q)
    if v is None: return None
    o,ns,sp,n_=v;k=int(o.argmax());return ij,q+SH[k]*n_,o[k],o,ns,sp,n_,SH[k]
if __name__=='__main__':
    pr=[(i,j) for i in range(len(K_)) for j in range(i+1,len(K_)) if abs(Lu[i]@Lu[j])>.997 and np.linalg.norm((Lx[i]+Ly[i]-Lx[j]-Ly[j])/2)<1.6]
    print('pairs of edges',len(pr))
    with Pool(2) as p: R=[r for r in p.imap_unordered(one,pr,chunksize=16) if r]
    pickle.dump(R,open('cand.pkl','wb'));s=np.array([r[2] for r in R]);print('flat pieces proposed',len(R),'votes pct',np.percentile(s,[10,50,90]).round(2),round(time.time()-t),'s')
    # accept: good vote, peak inside the search range and clearly above the vote 3+ cm away
    acc=[r for r in R if r[2]>.55 and abs(r[7])<.045 and r[2]-max(r[3][np.abs(SH-r[7])>=.03])>.06];print('accepted',len(acc))
    acc.sort(key=lambda r:-(r[2]-.4)*np.sqrt(np.linalg.norm(r[1][1]-r[1][0])*np.linalg.norm(r[1][3]-r[1][0])));pickle.dump(acc,open('acc.pkl','wb'))
    M=np.load('/home/claude/cam/mant.npz');B=np.stack([M['u'],M['o'],M['n']])
    for r in acc[:60]:
        c=(r[1].mean(0)-M['X'])@B.T*100;print('at along %4.0f out %4.0f up %4.0f cm | %3.0f x %3.0f cm | vote %.2f shift %+.0f cm photos %d span %.0f'%(*c,np.linalg.norm(r[1][1]-r[1][0])*100,np.linalg.norm(r[1][3]-r[1][0])*100,r[2],r[7]*100,len(r[4]),r[5]))
