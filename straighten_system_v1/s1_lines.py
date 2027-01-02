"""STEP 1: every straight edge in the scene, found from the photos alone, placed in 3D. No object is named, nothing is picked by hand."""
import sys;sys.path.insert(0,'/home/claude/cam')
from pose import *
import pickle,time
from scipy.optimize import least_squares
from multiprocessing import Pool
occ=pickle.load(open('/home/claude/cam/occ.pkl','rb'));t0_=1798134577821998262;tt=lambda n:(int(n[4:23])-t0_)/1e9
good=[n for n in L if n in PH and occ[n][2]<.5 and not(97.1<tt(n)<100.8 or 148.3<tt(n)<150.6 or 60.2<tt(n)<60.8)]
def Kof(c): f=c['f']*1920;return np.array([[f,0,960+c['px']*1920],[0,f*c['asp'],600+c['py']*1920],[0,0,1]]),np.array([c['k'][0],c['k'][1],0,0,c['k'][2]])
def seg(n):
    c=C[n];K,d=Kof(c);a=cv2.undistort(cv2.imread(PH[n]),K,d);g_=cv2.cvtColor(a,6);g_=cv2.createCLAHE(3.,(8,8)).apply(g_)
    s=cv2.createLineSegmentDetector(2).detect(g_)[0]
    if s is None: return n,np.zeros((0,4)),None
    s=s.reshape(-1,4);s=s[np.hypot(s[:,2]-s[:,0],s[:,3]-s[:,1])>35]
    cc=dict(c,k=np.zeros(3));_,Z,I=render(V,T,UV,np.zeros((8,8,3),np.uint8),cc,.5)
    out=[]
    for x1,y1,x2,y2 in s:
        L_=np.hypot(x2-x1,y2-y1);nx,ny=-(y2-y1)/L_,(x2-x1)/L_;t_=np.linspace(.08,.92,14);best=None
        for o_ in(-4,4):
            x=(x1+(x2-x1)*t_+nx*o_);y=(y1+(y2-y1)*t_+ny*o_);xi,yi=(x/2).astype(int).clip(0,959),(y/2).astype(int).clip(0,599);z=Z[yi,xi];k=z<50
            if k.sum()<9: continue
            x0,y0=x1+(x2-x1)*t_,y1+(y2-y1)*t_;P=np.c_[(x0-K[0,2])/K[0,0]*z,(y0-K[1,2])/K[1,1]*z,z][k]
            if best is None or np.median(z[k])<best[0]: best=(np.median(z[k]),P)
        if best is None: continue
        P=best[1]
        # robust straight fit in depth along the segment
        u=np.linspace(0,1,len(P));A=np.c_[u,np.ones(len(u))];iz=1/P[:,2];w=np.ones(len(u))
        for _ in range(6): co=np.linalg.lstsq(A*w[:,None],iz*w,rcond=None)[0];r=np.abs(A@co-iz);w=1/(1+(r/.01)**2)
        ze=1/np.array([co[1],co[0]+co[1]])
        if (ze<.2).any() or (ze>9).any(): continue
        E_=np.array([[(x1-K[0,2])/K[0,0],(y1-K[1,2])/K[1,1],1],[(x2-K[0,2])/K[0,0],(y2-K[1,2])/K[1,1],1]])*ze[:,None]
        W=E_@c['R']+c['C'];out.append(np.r_[x1,y1,x2,y2,W.ravel()])
    return n,np.array(out).reshape(-1,10),None
if __name__=='__main__':
    print('good photos',len(good));t=time.time()
    with Pool(4) as p: S=p.map(seg,good)
    S={n:s for n,s,_ in S};pickle.dump(S,open('segs.pkl','wb'));print('segments',sum(len(s) for s in S.values()),round(time.time()-t),'s')
