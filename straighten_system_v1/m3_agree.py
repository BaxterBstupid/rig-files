"""Which outlines do the photos agree on? Every outline is laid on the model and compared with the outlines of every other photo.
RULES, set before the result was seen:
  two outlines are the same object if they overlap by half or more of what both photos can see
  GREEN  = at least 4 photos agree, from 3 standing places 25 cm or more apart, and at least 1 in 3 of the photos that see it whole
  YELLOW = an object-like outline that does not reach that
  RED    = a surface (floor, wall, rug), larger than 0.5 square metre, or on the mirror glass"""
import sys;sys.path.insert(0,'/home/claude/cam')
from s1_lines import tt,C,V,T
import glob,pickle,numpy as np,scipy.sparse as sp,os,sys
IOU=.5;VOX=.015
def load(slide=False):
    rg=np.random.default_rng(1)
    F=sorted(glob.glob('sam89/*.pkl'));cen=V[T].mean(1);key=np.floor(cen/VOX).astype(np.int64);_,vox=np.unique(key,axis=0,return_inverse=True);vox=vox.ravel();nv=vox.max()+1
    vc=np.stack([np.bincount(vox,cen[:,k],nv) for k in range(3)],1)/np.bincount(vox,minlength=nv)[:,None]
    rows=[];cols=[];vis=[];meta=[]
    for p,f in enumerate(F):
        d=pickle.load(open(f,'rb'));n=os.path.basename(f)[:-4];I=d['I'];ok=I>=0;G=np.full(I.shape,-1);G[ok]=vox[I[ok]];tot=np.bincount(G[ok],minlength=nv);v=tot>=2;vis.append(sp.csr_matrix(v[None]))
        th=rg.uniform(0,6.28);r_=rg.uniform(60,120);dx,dy=(int(r_*np.cos(th)),int(r_*np.sin(th))) if slide else (0,0)
        for k,m in enumerate(d['M']):
            m=dict(m,x=m['x']+dx,y=m['y']+dy)
            H,W=m['m'].shape;ys,xs=np.mgrid[(m['y']+1)//2:(m['y']+H+1)//2,(m['x']+1)//2:(m['x']+W+1)//2];iy,ix=ys*2-m['y'],xs*2-m['x'];q=(iy<H)&(ix<W)&(iy>=0)&(ix>=0)&(ys>=0)&(xs>=0)&(ys<600)&(xs<960);ys,xs,iy,ix=ys[q],xs[q],iy[q],ix[q];s=m['m'][iy,ix];ys,xs=ys[s],xs[s]
            if len(ys)<30: continue
            g=G[ys,xs];cov=(g>=0).mean()
            if cov<.5: continue
            u,c=np.unique(g[g>=0],return_counts=True);u=u[(c>=.5*tot[u])&(tot[u]>=2)]
            if len(u)<6: continue
            b=m['x']<=2 or m['y']<=2 or m['x']+W>=1918 or m['y']+H>=1198
            rows.append(np.full(len(u),len(meta)));cols.append(u);meta.append(dict(p=p,k=k,n=n,iou=m['iou'],a=m['a'],cov=cov,border=b))
    M=sp.csr_matrix((np.ones(sum(map(len,rows)),np.float32),(np.concatenate(rows),np.concatenate(cols))),(len(meta),nv));return F,M,sp.vstack(vis).astype(np.float32).tocsr(),meta,vc,vox
def agree(M,Vis,meta):
    p=np.array([m['p'] for m in meta]);size=np.asarray(M.sum(1)).ravel();I=(M@M.T).toarray();S=(M@Vis.T).toarray() # S[i,q] = part of i that photo q sees
    U=S[:,p]+S[:,p].T-I;return p,size,I/np.maximum(U,1),S
if __name__=='__main__':
    F,M,Vis,meta,vc,vox=load('control' in sys.argv);p,size,J,S=agree(M,Vis,meta);names=[os.path.basename(f)[:-4] for f in F];cam=np.array([C[n]['C'] for n in names]);print('photos',len(F),'outlines on the model',len(meta))
    see=S/size[:,None]>=.8
    Jm=np.where((J>=IOU)&see[:,p],J,0);np.fill_diagonal(Jm,0)
    def places(ps):
        K=[]
        for q in ps:
            if all(np.linalg.norm(cam[q]-cam[r])>.25 for r in K): K.append(q)
        return len(K)
    left=np.ones(len(meta),bool);O=[]
    def best(i): # best partner in each other photo
        j=np.where((Jm[i]>0)&left)[0];b={}
        for q in j[np.argsort(-Jm[i,j])]: b.setdefault(p[q],q)
        b.pop(p[i],None);return list(b.values())
    sup=(Jm>0)
    while left.any():
        idx=np.where(left)[0];sc=np.array([Jm[i][left].sum() for i in idx]);i=idx[sc.argmax()]
        b=best(i);g=[i]+b;O.append(dict(seed=i,mem=g,n=len(g),places=places([p[q] for q in g]),seen=max(int(see[i].sum()),len(g)),agree=float(np.mean(Jm[i,b])) if b else 0.));left[g]=False
        # drop near twins of this object in the same photos
        left&=~(J[i]>=.7)
    for o in O:
        w=np.asarray(M[o['mem']].sum(0)).ravel();v=np.asarray(Vis[[p[q] for q in o['mem']]].sum(0)).ravel();o['vox']=np.where((w>=1)&(w>=.5*v))[0];q=vc[o['vox']];o['c']=np.median(q,0) if len(q) else np.zeros(3);o['green']=o['n']>=4 and o['places']>=3 and o['n']/o['seen']>=1/3
    print('objects',len(O),'green',sum(o['green'] for o in O));pickle.dump(dict(O=O,meta=meta,names=names),open('agree_control.pkl' if 'control' in sys.argv else 'agree.pkl','wb'))
    if 'list' in sys.argv:
      for o in [o for o in O if o['green']]: print(o['n'],'of',o['seen'],'places',o['places'],'J %.2f'%o['agree'],'size',len(o['vox']),np.round(o['c'],2))
