"""STEP 5, second version: a flat piece is proposed only where straight edges close around it on all four sides, each seen in several photos."""
from s6_flats import *
def side_support(a,b,tol=4.):
    """how many photos show an edge along a-b covering most of it, among those that look at it"""
    see=hit=0;dirs=[]
    for i,n in enumerate(s2.names):
        q,z=s2.pj(n,np.array([a,b]))
        if (z<.2).any() or q.min()<5 or q[:,0].max()>1914 or q[:,1].max()>1194: continue
        l=np.hypot(*(q[1]-q[0]))
        if l<14: continue
        m=(a+b)/2;p=proj(m[None],C[n],1.)[0]
        if ZB[n][int(np.clip(p[1]/2,0,599)),int(np.clip(p[0]/2,0,959))]<p[2]-.10: continue
        see+=1;d=(q[1]-q[0])/l;nn=np.array([-d[1],d[0]]);ix=s2.IDX[i];A=s2.A[ix,1:3]-q[0];B=s2.A[ix,3:5]-q[0];k=(np.abs(A@nn)<tol)&(np.abs(B@nn)<tol)
        if not k.any(): continue
        g=np.linspace(0,l,40);c=np.zeros(40,bool)
        for x,y in zip((A@d)[k],(B@d)[k]): c|=(g>=min(x,y)-2)&(g<=max(x,y)+2)
        if c.mean()>.55: hit+=1;v=C[n]['C']-m;dirs.append(v/np.linalg.norm(v))
    sp=np.degrees(np.arccos(np.clip((np.array(dirs)@np.array(dirs).T).min(),-1,1))) if len(dirs)>1 else 0
    return see,hit,sp
def corners(i,j,k,l):
    """corner points: middle of the shortest join between neighbouring edges"""
    def near(a,b):
        w=Lx[a]-Lx[b];c=Lu[a]@Lu[b];d=1-c*c
        if d<.5: return None
        s=(c*(Lu[b]@w)-Lu[a]@w)/d;t_=(Lu[b]@w-c*(Lu[a]@w))/d;p,q=Lx[a]+s*Lu[a],Lx[b]+t_*Lu[b]
        ea=max(-s,s-Ll[a],0);eb=max(-t_,t_-Ll[b],0);return (p+q)/2,np.linalg.norm(p-q),ea,eb
    o=[near(i,k),near(i,l),near(j,l),near(j,k)]
    if any(x is None for x in o) or max(x[1] for x in o)>.045: return None
    if sum(max(x[2],x[3])>.05 for x in o)>1: return None
    return np.array([x[0] for x in o])
def test(q):
    w=[np.linalg.norm(q[a]-q[(a+1)%4]) for a in range(4)]
    if min(w)<.03 or max(w)>1.2 or abs(w[0]-w[2])>.2*max(w[0],w[2])+.01 or abs(w[1]-w[3])>.2*max(w[1],w[3])+.01: return None
    n_=np.cross(q[1]-q[0],q[3]-q[0]);n_/=np.linalg.norm(n_)
    if abs((q[2]-q[0])@n_)>.04: return None
    S_=[side_support(q[a],q[(a+1)%4]) for a in range(4)]
    v=vote(q)
    return q,S_,v,w
if __name__=='__main__':
    t=time.time();N=len(K_);mid=(Lx+Ly)/2;Q=[]
    par=[(i,j) for i in range(N) for j in range(i+1,N) if abs(Lu[i]@Lu[j])>.99 and .025<np.linalg.norm(np.cross(mid[j]-mid[i],Lu[i]))<1.2 and np.linalg.norm(mid[i]-mid[j])<1.3]
    from collections import defaultdict
    print('parallel pairs',len(par))
    P_=np.array(par);seen=[]
    for a in range(len(par)):
        i,j=par[a];c=(mid[i]+mid[j])/2;r=max(Ll[i],Ll[j],np.linalg.norm(mid[i]-mid[j]))
        for b in range(a+1,len(par)):
            k,l=par[b]
            if abs(Lu[i]@Lu[k])>.25 or np.linalg.norm((mid[k]+mid[l])/2-c)>.5*r+.05: continue
            q=corners(i,j,k,l)
            if q is None: continue
            if any(np.abs(q-s).max()<.015 for s in seen): continue
            seen.append(q)
    print('closed four-sided shapes',len(seen),round(time.time()-t),'s')
    with Pool(2) as p: R=[r for r in p.imap_unordered(test,seen,chunksize=4) if r]
    pickle.dump(R,open('closed.pkl','wb'));M=np.load('/home/claude/cam/mant.npz');B=np.stack([M['u'],M['o'],M['n']]);ok=[]
    for q,S_,v,w in R:
        h=[s[1] for s in S_]
        if min(h)>=4 and sum(x>=8 for x in h)>=3: ok.append((q,S_,v,w))
    ok.sort(key=lambda r:-sum(s[1] for s in r[1]));pickle.dump(ok,open('closed_ok.pkl','wb'));print('tested',len(R),'with an edge on all four sides',len(ok),round(time.time()-t),'s')
    for q,S_,v,w in ok[:40]:
        c=(q.mean(0)-M['X'])@B.T*100;print('along %4.0f out %4.0f up %4.0f | %3.0f x %3.0f cm | photos per side %s | vote %s'%(*c,w[0]*100,w[1]*100,[s[1] for s in S_],'-' if v is None else '%.2f at %+.0f cm'%(v[0].max(),SH[v[0].argmax()]*100)))
    O=[]
    for wt in(185.1,71.8,183.5,30.5):
        n=min(good,key=lambda n:abs(tt(n)-wt));a=cv2.convertScaleAbs(cv2.imread(PH[n]),alpha=.9,beta=15);f=a.copy()
        for q,*_ in ok:
            p=proj(q,C[n],1.);ce=proj(q.mean(0)[None],C[n],1.)[0]
            if (p[:,2]<.2).any() or not(0<ce[0]<1919 and 0<ce[1]<1199) or ZB[n][int(ce[1]/2),int(ce[0]/2)]<ce[2]-.15: continue
            cv2.fillPoly(f,[np.round(p[:,:2]).astype(np.int32)],(0,255,0));cv2.polylines(a,[np.round(p[:,:2]).astype(np.int32)],True,(0,255,0),3,cv2.LINE_AA)
        O.append(cv2.addWeighted(a,.7,f,.3,0))
    cv2.imwrite('d7.jpg',cv2.resize(np.vstack([np.hstack(O[:2]),np.hstack(O[2:])]),(2400,1500),interpolation=3))
