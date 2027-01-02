"""STEP 3: for each spot of the surface, do photos from different sides agree? If not, where along its normal do they agree?"""
from s1_lines import *
from scipy.spatial import cKDTree
fnv=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]])
VN=np.zeros_like(V)
for k in range(3): np.add.at(VN,T[:,k],fnv)
VN/=np.linalg.norm(VN,axis=1)[:,None]+1e-15
OFF=np.arange(-12,12.1,1.)/100
def prep(n):
    c=C[n];Z=render(V,T,UV,np.zeros((8,8,3),np.uint8),c,.5)[1];return cv2.GaussianBlur(cv2.cvtColor(cv2.imread(PH[n]),6).astype(np.float32),(0,0),.8),Z.astype(np.float32)
def main():
    t=time.time();pts=[];seen=set()
    key=np.floor(V/.011).astype(int);_,ix=np.unique(key,axis=0,return_index=True);P=V[ix];N=VN[ix]
    # smoother normals
    tr=cKDTree(P);nb=tr.query(P,k=14,distance_upper_bound=.03)[1];nb[nb==len(P)]=0;N2=N[nb].sum(1)*.5+N*2;N=N2/(np.linalg.norm(N2,axis=1)[:,None]+1e-12);print('spots',len(P))
    D=[prep(n) for n in good];CC=np.array([C[n]['C'] for n in good]);nP,nC=len(P),len(good)
    vis=np.zeros((nP,nC),bool);sc=np.full((nP,nC),-1.,np.float32)
    for k,n in enumerate(good):
        q=proj(P,C[n],1.);x,y,z=q.T;i=(x>30)&(x<1889)&(y>30)&(y<1169)&(z>.2);zz=D[k][1][(y[i]/2).astype(int),(x[i]/2).astype(int)];w=np.zeros(nP,bool);w[np.where(i)[0]]=np.abs(zz-z[i])<.05+.01*z[i]
        d=CC[k]-P;dl=np.linalg.norm(d,axis=1);cs=np.abs((d*N).sum(1))/dl;vis[:,k]=w&(cs>.25);sc[:,k]=cs/np.maximum(dl,1.)
    print('visible from >=3 photos',(vis.sum(1)>=3).mean().round(2),round(time.time()-t))
    # up to 7 photos per spot, chosen to differ in direction
    sel=np.full((nP,7),-1);dirs=CC[None]-P[:,None];dirs/=np.linalg.norm(dirs,axis=2)[:,:,None]
    s=np.where(vis,sc,-9.);sel[:,0]=s.argmax(1);ok0=s.max(1)>0
    far=np.ones((nP,nC))*9
    for j in range(1,7):
        last=np.take_along_axis(dirs,sel[:,j-1][:,None,None].repeat(3,2),1);ang=np.degrees(np.arccos(np.clip((dirs*last).sum(2),-1,1)));far=np.minimum(far,ang)if j>1 else ang
        g_=np.where(vis&(far>3),np.minimum(far,25)*np.maximum(sc,0),-1);b=g_.argmax(1);sel[:,j]=np.where(g_.max(1)>0,b,-1)
        sel[:,j]=np.where(sel[:,j]<0,sel[:,0],sel[:,j])
    d0=np.take_along_axis(dirs,sel[:,:,None].repeat(3,2),1);span=np.degrees(np.arccos(np.clip(np.einsum('nik,njk->nij',d0,d0).min((1,2)),-1,1)))
    a=np.where(np.abs(N[:,2:])<.9,[[0,0,1.]],[[1.,0,0]]);e1=np.cross(N,a);e1/=np.linalg.norm(e1,axis=1)[:,None];e2=np.cross(N,e1);g1=np.linspace(-.02,.02,9);gx,gy=np.meshgrid(g1,g1);G=np.stack([gx.ravel(),gy.ravel()],1)
    res=np.full((nP,len(OFF)),np.nan,np.float32);tex_=np.zeros(nP,np.float32)
    for oi,o in enumerate(OFF):
        W=P+o*N;S_=np.zeros((nP,7,81),np.float32)
        for k,n in enumerate(good):
            r,c_=np.where(sel==k)
            if len(r)==0: continue
            X_=(W[r][:,None]+G[None,:,:1]*e1[r][:,None]+G[None,:,1:]*e2[r][:,None]).reshape(-1,3);q=proj(X_,C[n],1.).astype(np.float32)
            m=q.shape[0];ch=32000*8;v=np.concatenate([cv2.remap(D[k][0],q[i:i+30000,0:1],q[i:i+30000,1:2],1,borderMode=cv2.BORDER_REPLICATE)[:,0] for i in range(0,m,30000)]);S_[r,c_]=v.reshape(-1,81)
        sd=S_.std(2);S_=(S_-S_.mean(2,keepdims=True))/(sd[:,:,None]+2.);M=np.einsum('nik,njk->nij',S_,S_)/81
        iu=np.triu_indices(7,1);pa=M[:,iu[0],iu[1]];diff=sel[:,iu[0]]!=sel[:,iu[1]];pa=np.where(diff,pa,np.nan);res[:,oi]=np.nanmean(pa,1)
        if abs(o)<1e-9: tex_=np.median(sd,1)
    np.savez('blob.npz',P=P,N=N,ix=ix,res=res,tex=tex_,nv=vis.sum(1),span=span,OFF=OFF);print('done',round(time.time()-t),'s')
if __name__=='__main__': main()
