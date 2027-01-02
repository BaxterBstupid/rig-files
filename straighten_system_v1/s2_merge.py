"""STEP 2: join the same edge seen in many photos into one 3D line; keep it only if photos from clearly different places agree."""
from s1_lines import *
S=pickle.load(open('segs.pkl','rb'));names=list(S)
KS={n:Kof(C[n])[0] for n in names}
A=[];
for i,n in enumerate(names):
    for s in S[n]: A.append(np.r_[i,s])
A=np.array(A);P1,P2=A[:,5:8],A[:,8:11];Ln=np.linalg.norm(P2-P1,axis=1);ok=(Ln>.08)&(Ln<4);A=A[ok];P1,P2,Ln=P1[ok],P2[ok],Ln[ok];U_=(P2-P1)/Ln[:,None];px=np.hypot(A[:,3]-A[:,1],A[:,4]-A[:,2])
print('segments with a 3D guess',len(A))
def pj(n,P): q=(P-C[n]['C'])@C[n]['R'].T;K=KS[n];z=q[:,2];return np.c_[q[:,0]/z*K[0,0]+K[0,2],q[:,1]/z*K[1,1]+K[1,2]],z
IDX={i:np.where(A[:,0]==i)[0] for i in range(len(names))}
def support(X,Y,tol):
    """segments in every photo that lie on the projected line X-Y and overlap it"""
    out=[]
    for i,n in enumerate(names):
        q,z=pj(n,np.array([X,Y]))
        if (z<.15).any(): continue
        d=q[1]-q[0];l=np.hypot(*d)
        if l<15: continue
        d/=l;nn=np.array([-d[1],d[0]]);ix=IDX[i];a=A[ix,1:3]-q[0];b=A[ix,3:5]-q[0];da,db=a@nn,b@nn;ta,tb=a@d,b@d;lo,hi=np.minimum(ta,tb),np.maximum(ta,tb);ov=np.minimum(hi,l)-np.maximum(lo,0)
        k=(np.abs(da)<tol)&(np.abs(db)<tol)&(ov>.5*(hi-lo))
        for j in ix[k]: out.append(j)
    return np.array(out,int)
def refit(X,Y,js):
    D=Y-X;l0=np.linalg.norm(D);D/=l0;e1=np.cross(D,[0,0,1.]) if abs(D[2])<.9 else np.cross(D,[1.,0,0]);e1/=np.linalg.norm(e1);e2=np.cross(D,e1)
    gr={}
    for j in js: gr.setdefault(int(A[j,0]),[]).append(j)
    def f(p):
        a=X+p[0]*e1+p[1]*e2;b=Y+p[2]*e1+p[3]*e2;r=[]
        for i,jj in gr.items():
            q,z=pj(names[i],np.array([a,b]));d=q[1]-q[0];d/=np.hypot(*d)+1e-9;nn=np.array([-d[1],d[0]]);s=A[jj];r.append((s[:,1:3]-q[0])@nn);r.append((s[:,3:5]-q[0])@nn)
        return np.concatenate(r+[p*3])
    r=least_squares(f,np.zeros(4),loss='soft_l1',f_scale=1.);p=r.x;a=X+p[0]*e1+p[1]*e2;b=Y+p[2]*e1+p[3]*e2;e=np.abs(f(p)[:-4]);H=r.jac.T@r.jac;cv=np.sqrt(np.diag(np.linalg.pinv(H)))*1.5
    return a,b,e,cv.max()
def spread(X,Y,js):
    """largest angle between viewing planes: depth is only known if this is not small"""
    u=(Y-X)/np.linalg.norm(Y-X);N=[]
    for i in set(A[js,0].astype(int)):
        v=C[names[i]]['C']-X;v=v-v@u*u;N.append(v/np.linalg.norm(v))
    N=np.array(N);return np.degrees(np.arccos(np.clip((N@N.T).min(),-1,1)))
def clip(X,Y,js):
    u=(Y-X)/np.linalg.norm(Y-X);R=[]
    for j in js:
        n=names[int(A[j,0])];K=KS[n];t_=[]
        for e in(A[j,1:3],A[j,3:5]):
            r=np.array([(e[0]-K[0,2])/K[0,0],(e[1]-K[1,2])/K[1,1],1])@C[n]['R'];w=X-C[n]['C'];a,b,c,d,e_=1,u@r,r@r,u@w,r@w;t_.append((b*e_-c*d)/(a*c-b*b+1e-12))
        R.append(sorted(t_))
    R=np.array(R);g=np.arange(R[:,0].min(),R[:,1].max(),.01);c=np.array([(R[:,0]<=x)&(R[:,1]>=x) for x in g]).sum(1);k=np.where(c>=max(3,.25*c.max()))[0]
    return (X+g[k[0]]*u,X+g[k[-1]]*u) if len(k)>5 else None
if __name__=='__main__':
    t=time.time();used=np.zeros(len(A),bool);res=[]
    for j in np.argsort(-px*np.minimum(Ln,1)):
        if used[j] or time.time()-t>480: continue
        X,Y=P1[j],P2[j];js=support(X,Y,12);good_=False
        if len(set(A[js,0]))>=4:
            for tol in(8,5,3.5):
                X,Y,e,sd=refit(X,Y,js);c_=clip(X,Y,js)
                if c_ is None or np.linalg.norm(c_[1]-c_[0])>5: break
                X,Y=c_;js=support(X,Y,tol)
                if len(set(A[js,0]))<4: break
            else:
                X,Y,e,sd=refit(X,Y,js);ph=len(set(A[js,0]));sp=spread(X,Y,js);good_=ph>=6 and sp>12 and np.median(e)<1.6 and np.linalg.norm(Y-X)>.1
        used[j]=True
        if good_: used[js]=True;res.append(dict(X=X,Y=Y,ph=ph,sp=sp,err=np.median(e),sd=sd,js=js))
    # drop doubles
    res.sort(key=lambda r:-r['ph']*np.linalg.norm(r['Y']-r['X']));K_=[]
    for r in res:
        u=(r['Y']-r['X'])/np.linalg.norm(r['Y']-r['X']);dup=False
        for s in K_:
            v=s['Y']-s['X'];l=np.linalg.norm(v);v/=l;d=lambda p:np.linalg.norm((p-s['X'])-((p-s['X'])@v)*v);tx,ty=(r['X']-s['X'])@v,(r['Y']-s['X'])@v
            if abs(u@v)>.99 and max(d(r['X']),d(r['Y']))<.012 and min(max(tx,ty),l)-max(min(tx,ty),0)>.5*abs(tx-ty): dup=True
        if not dup: K_.append(r)
    pickle.dump(K_,open('lines.pkl','wb'));print('straight edges found',len(K_),'from',len(res),round(time.time()-t),'s; total length %.1f m'%sum(np.linalg.norm(r['Y']-r['X']) for r in K_))
    M=np.load('/home/claude/cam/mant.npz');MX,Mu,Mo,Mn,ML=M['X'],M['u'],M['o'],M['n'],float(M['L'])
    print('THE TEST: lines near the mantel edge that PASSED (angle deg, out cm, up cm, from-to along cm, photos, spread)')
    for r in K_:
        u=(r['Y']-r['X'])/np.linalg.norm(r['Y']-r['X']);m=(r['X']+r['Y'])/2-MX;a=[(p-MX)@Mu for p in(r['X'],r['Y'])]
        if abs(u@Mu)>.99 and abs(m@Mo)<.06 and abs(m@Mn)<.08: print('%.2f  %.1f  %.1f  %.0f-%.0f  %d  %.0f err %.1f'%(np.degrees(np.arccos(min(1,abs(u@Mu)))),m@Mo*100,m@Mn*100,min(a)*100,max(a)*100,r['ph'],r['sp'],r['err']))
