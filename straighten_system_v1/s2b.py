from s2_merge import *
rng=np.random.default_rng(0)
def cap(js,m=70): return js if len(js)<=m else rng.choice(js,m,replace=False)
def refit_ends(X,Y,js,ends=True):
    """like refit, and the places where the edge stops in each photo also pin its two corners (this gives depth)"""
    js=cap(js,90);l0=np.linalg.norm(Y-X);gr={}
    for j in js: gr.setdefault(int(A[j,0]),[]).append(j)
    ec=[]
    for i,jj in gr.items():
        q,z=pj(names[i],np.array([X,Y]))
        if (z<.15).any(): continue
        E_=np.vstack([A[jj,1:3],A[jj,3:5]])
        for w in(0,1):
            if not(15<q[w,0]<1905 and 15<q[w,1]<1185): continue
            d=np.hypot(*(E_-q[w]).T);k=d.argmin()
            if d[k]<14: ec.append((i,w,E_[k]))
    if len(ec)>0:
        EI=np.array([e[0] for e in ec]);EW=np.array([e[1] for e in ec]);EP=np.array([e[2] for e in ec])
    def f(p,full=False):
        a,b=p[:3],p[3:];r=[]
        for i,jj in gr.items():
            q,z=pj(names[i],np.array([a,b]));d=q[1]-q[0];d/=np.hypot(*d)+1e-9;nn=np.array([-d[1],d[0]]);s=A[jj];r.append((s[:,1:3]-q[0])@nn);r.append((s[:,3:5]-q[0])@nn)
        r1=np.concatenate(r)
        if full: return r1
        o=[r1]
        if ends and ec:
            rr=[]
            for i in gr:
                m=EI==i
                if m.any():
                    q,_=pj(names[i],np.array([a,b]));rr.append(((EP[m]-q[EW[m]])/3.).ravel())
            o+=rr
        o.append((p-np.r_[X,Y])*.5)
        return np.concatenate(o)
    r=least_squares(f,np.r_[X,Y],loss='soft_l1',f_scale=1.,max_nfev=25);H=r.jac.T@r.jac;cv=np.linalg.pinv(H)*2.2;u=(Y-X)/l0;Pn=np.eye(3)-np.outer(u,u)
    sd=max(np.sqrt(np.linalg.eigvalsh(Pn@cv[:3,:3]@Pn).max()),np.sqrt(np.linalg.eigvalsh(Pn@cv[3:,3:]@Pn).max()));return r.x[:3],r.x[3:],np.abs(f(r.x,True)),sd,(len([1 for e in ec if e[1]==0]),len([1 for e in ec if e[1]==1]))
def grow(j):
    X,Y=P1[j],P2[j];js=support(X,Y,12)
    if len(set(A[js,0]))<5: return None
    for tol in(8,5,3.5):
        X,Y,e,sd=refit(X,Y,cap(js));c_=clip(X,Y,js)
        if c_ is None or not .08<np.linalg.norm(c_[1]-c_[0])<5: return None
        X,Y=c_;js=support(X,Y,tol)
        if len(set(A[js,0]))<5: return None
    for _ in range(2):
        X,Y,e,sd,ne=refit_ends(X,Y,js);js=support(X,Y,3.5)
        if len(set(A[js,0]))<5: return None
    return dict(X=X,Y=Y,ph=len(set(A[js,0])),sp=spread(X,Y,js),err=np.median(e),sd=sd,ne=ne,js=js)
def wk(j):
    try: return j,grow(j)
    except Exception: return j,None
if __name__=='__main__':
    t=time.time();used=np.zeros(len(A),bool);order=[j for j in np.argsort(-px*np.minimum(Ln,1))];res=[];pos=0
    with Pool(2) as p:
        while pos<len(order) and time.time()-t<520:
            batch=[]
            while pos<len(order) and len(batch)<24:
                if not used[order[pos]]: batch.append(order[pos]);used[order[pos]]=True
                pos+=1
            for j,r in p.map(wk,batch,chunksize=2):
                if r and r['ph']>=6 and r['err']<1.6 and r['sd']<.03 and np.linalg.norm(r['Y']-r['X'])>.1: used[r['js']]=True;res.append(r)
    res.sort(key=lambda r:-r['ph']*np.linalg.norm(r['Y']-r['X']));K_=[]
    for r in res:
        u=(r['Y']-r['X'])/np.linalg.norm(r['Y']-r['X']);dup=False
        for s in K_:
            v=s['Y']-s['X'];l=np.linalg.norm(v);v/=l;d=lambda p:np.linalg.norm((p-s['X'])-((p-s['X'])@v)*v);tx,ty=(r['X']-s['X'])@v,(r['Y']-s['X'])@v;sj=set(s['js']);
            if min(max(tx,ty),l)-max(min(tx,ty),0)>.4*abs(tx-ty) and (max(d(r['X']),d(r['Y']))<.01 or len(sj&set(r['js']))>.4*len(r['js'])): dup=True
        if not dup: K_.append(r)
    pickle.dump(K_,open('lines.pkl','wb'));print('seeds tried',pos,'of',len(order),'| straight edges',len(K_),'from',len(res),'| total %.0f m'%sum(np.linalg.norm(r['Y']-r['X']) for r in K_),round(time.time()-t),'s')
    import dbg
