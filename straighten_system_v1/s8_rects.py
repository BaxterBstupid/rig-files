"""STEP 5, third version: find closed four-sided outlines in single photos; treat each as a flat rectangle, which fixes its angle; let the other photos vote on its distance."""
from s6_flats import *
def quads2d(n):
    c=C[n];K,d=Kof(c);g_=cv2.cvtColor(cv2.undistort(cv2.imread(PH[n]),K,d),6);g_=cv2.GaussianBlur(cv2.createCLAHE(2.5,(8,8)).apply(g_),(0,0),.9)
    s=cv2.createLineSegmentDetector(1).detect(g_)[0].reshape(-1,4);l=np.hypot(s[:,2]-s[:,0],s[:,3]-s[:,1]);s=s[l>14];l=l[l>14];o=np.argsort(-l)[:900];s,l=s[o],l[o];N=len(s);P=s.reshape(N,2,2);u=(P[:,1]-P[:,0])/l[:,None]
    J=[[[],[]] for _ in range(N)]   # junctions: at end e of segment a -> (b, end f, point)
    E_=P.reshape(-1,2);tr=cKDTree(E_) if (cKDTree:=__import__('scipy.spatial',fromlist=['cKDTree']).cKDTree) else None
    for a in range(N):
        for e in(0,1):
            for m in tr.query_ball_point(P[a,e],max(7,min(16,.22*l[a]))):
                b,f=m//2,m%2
                if b==a: continue
                cr=u[a,0]*u[b,1]-u[a,1]*u[b,0]
                if abs(cr)<.35: continue
                w=P[b,0]-P[a,0];t_=(w[0]*u[b,1]-w[1]*u[b,0])/cr;x=P[a,0]+t_*u[a]
                if np.hypot(*(x-P[a,e]))<max(6,.25*l[a]) and np.hypot(*(x-P[b,f]))<max(6,.25*l[b]): J[a][e].append((b,f,x))
    out=[]
    for a in range(N):
        for b,f,x1 in J[a][1]:
            for c_,g1,x2 in J[b][1-f]:
                if c_==a: continue
                for d_,h,x3 in J[c_][1-g1]:
                    if d_ in(a,b): continue
                    for a2,e2,x4 in J[d_][1-h]:
                        if a2==a and e2==0 and a==min(a,b,c_,d_):
                            q=np.array([x1,x2,x3,x4]);A_=np.roll(q,-1,0)-q;B_=np.roll(A_,-1,0);z=A_[:,0]*B_[:,1]-A_[:,1]*B_[:,0]
                            if (z>0).all() or (z<0).all():
                                ar=abs(cv2.contourArea(q.astype(np.float32)))
                                if 350<ar<400000: out.append(q if z[0]>0 else q[::-1])
    o=[]
    for q in sorted(out,key=lambda q:-cv2.contourArea(q.astype(np.float32))):
        if all(min(np.abs(np.roll(q,r,0)-p).max() for r in range(4))>5 for p in o): o.append(q)
    return n,o
def rect3d(n,q):
    """plane normal (camera frame) that makes the outline a rectangle"""
    K=Kof(C[n])[0];r=np.c_[(q[:,0]-K[0,2])/K[0,0],(q[:,1]-K[1,2])/K[1,1],np.ones(4)]
    v1=np.cross(np.cross(r[0],r[1]),np.cross(r[3],r[2]));v2=np.cross(np.cross(r[1],r[2]),np.cross(r[0],r[3]));v1/=np.linalg.norm(v1);v2/=np.linalg.norm(v2);return r,v1,v2
def fit(a):
    n,q=a;r,v1,v2=rect3d(n,q);ctr=q.mean(0);z0=ZB[n][int(np.clip(ctr[1]/2,0,599)),int(np.clip(ctr[0]/2,0,959))]
    if z0>50 or z0<.3: return None
    cand=[]
    m=np.cross(v1,v2);sq=abs(v1@v2)
    if sq<.25: cand.append(m/np.linalg.norm(m))
    R=C[n]['R'];upc=R@np.array([.05,-.02,1.]);upc/=np.linalg.norm(upc)
    # small or head-on shapes give a poor angle: also try upright planes at every turn, and level ones
    h=np.cross(upc,[0,0,1.]);h/=np.linalg.norm(h);f_=np.cross(h,upc)
    for a_ in np.radians(np.arange(-60,61,15)): cand.append(np.cos(a_)*f_+np.sin(a_)*h)
    cand.append(upc);best=None
    def q3(nn,z):
        rc=np.r_[(ctr[0]-Kof(C[n])[0][0,2])/Kof(C[n])[0][0,0],(ctr[1]-Kof(C[n])[0][1,2])/Kof(C[n])[0][1,1],1.];k=(nn@rc)*z/(r@nn)
        return None if (k<=.1).any() or k.max()/k.min()>2 else (r*k[:,None])@R+C[n]['C']
    for nn in cand:
        for dz in np.arange(-.15,.201,.025):
            W=q3(nn,z0+dz)
            if W is None: continue
            w=[np.linalg.norm(W[(i+1)%4]-W[i]) for i in range(4)]
            if max(w)>1.6 or min(w)<.025: continue
            vv=vote(W,[0.],8)
            if vv is None: continue
            s=vv[0][0]
            if best is None or s>best[0]: best=(s,nn,z0+dz)
    if best is None or best[0]<.4: return None
    from scipy.optimize import minimize
    def cost(p):
        nn=best[1]+p[0]*.3*h+p[1]*.3*upc;nn=nn/np.linalg.norm(nn);W=q3(nn,best[2]+p[2]*.05)
        if W is None: return 1.
        vv=vote(W,[0.],10);return 1. if vv is None else -vv[0][0]
    m=minimize(cost,np.zeros(3),method='Nelder-Mead',options=dict(maxfev=70,initial_simplex=np.array([[0,0,0],[.5,0,0],[0,.5,0],[0,0,.5]])))
    nn=best[1]+m.x[0]*.3*h+m.x[1]*.3*upc;nn/=np.linalg.norm(nn);W=q3(nn,best[2]+m.x[2]*.05)
    if W is None: return None
    vv=vote(W)
    if vv is None: return None
    o,ns,sp,N_=vv;e1,e2=W[1]-W[0],W[2]-W[1];return dict(n=n,q=q,W=W,s=o[6],curve=o,np=len(ns),sp=sp,N=N_,ang=np.degrees(np.arccos(abs(e1@e2)/np.linalg.norm(e1)/np.linalg.norm(e2))),z0=z0,z=best[2])
if __name__=='__main__':
    t=time.time();key=sorted(good,key=tt)[::4]
    with Pool(2) as p: Q=dict(p.map(quads2d,key))
    J=[(n,q) for n in key for q in Q[n]];print('photos',len(key),'closed outlines',len(J),round(time.time()-t),'s')
    R=[]
    with Pool(2) as p:
        for r in p.imap_unordered(fit,J,chunksize=3):
            if r: R.append(r)
            if time.time()-t>500: print('time limit');p.terminate();break
    pickle.dump(R,open('rects.pkl','wb'));acc=[r for r in R if r['s']>.6 and r['np']>=5 and r['sp']>12 and r['ang']>75 and r['curve'].argmax() in(5,6,7) and r['s']-max(r['curve'][2],r['curve'][10])>.08]
    print('rectangles fitted',len(R),'accepted',len(acc),round(time.time()-t),'s')
    acc.sort(key=lambda r:-r['s']);K2=[]
    for r in acc:
        if all(np.linalg.norm(r['W'].mean(0)-k['W'].mean(0))>.03 or abs(r['N']@k['N'])<.9 for k in K2): K2.append(r)
    pickle.dump(K2,open('rects_ok.pkl','wb'));print('different ones',len(K2));M=np.load('/home/claude/cam/mant.npz');B=np.stack([M['u'],M['o'],M['n']])
    for r in K2[:40]:
        c=(r['W'].mean(0)-M['X'])@B.T*100;w=[np.linalg.norm(r['W'][(i+1)%4]-r['W'][i])*100 for i in(0,1)];print('along %4.0f out %4.0f up %4.0f | %3.0f x %3.0f cm | vote %.2f, 4 cm off %.2f/%.2f | photos %d span %.0f | corner angle %.0f'%(*c,*w,r['s'],r['curve'][2],r['curve'][10],r['np'],r['sp'],r['ang']))
    O=[]
    for wt in(185.1,71.8,183.5,30.5):
        n=min(good,key=lambda n:abs(tt(n)-wt));a=cv2.convertScaleAbs(cv2.imread(PH[n]),alpha=.9,beta=15);f=a.copy()
        for r in K2:
            p=proj(r['W'],C[n],1.);ce=proj(r['W'].mean(0)[None],C[n],1.)[0]
            if (p[:,2]<.2).any() or not(0<ce[0]<1919 and 0<ce[1]<1199) or ZB[n][int(ce[1]/2),int(ce[0]/2)]<ce[2]-.15: continue
            cv2.fillPoly(f,[np.round(p[:,:2]).astype(np.int32)],(0,255,0));cv2.polylines(a,[np.round(p[:,:2]).astype(np.int32)],True,(0,255,0),3,cv2.LINE_AA)
        O.append(cv2.addWeighted(a,.7,f,.3,0))
    cv2.imwrite('d8.jpg',cv2.resize(np.vstack([np.hstack(O[:2]),np.hstack(O[2:])]),(2400,1500),interpolation=3))
