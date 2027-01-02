from lib import *
import os,csv
from scipy.spatial.transform import Rotation as Ro
D=np.load('mesh.npz');V,T,UV=D['V'],D['T'],D['uv0'];C=cams(U+'xmas_rslens/cams_114923_rslens.html');tex=cv2.imread(U+'corner_pair/corner_Bm_u1_v1_diffuse_2.png')
L=[l.strip().split('\\')[-1] for l in open(U+'rs/for_repo_2026-12-30/corner_near736.imagelist',encoding='utf-8-sig') if 'img_' in l]
PH={}
for d in('rs/photos_114923_half','rs/photos_114923_half_cal','photos_114923_half_cal'):
    if os.path.isdir(U+d):
        for f in os.listdir(U+d):
            if f.endswith('.jpg'): PH[f]=U+d+'/'+f
S,M=48,48
def g(a): return cv2.GaussianBlur(cv2.cvtColor(a,6).astype(np.float32),(0,0),1.2)
def tiles(a,b,I,Z):
    o=[];h,w=b.shape;ok=(I>=0).astype(np.uint8)
    for y in range(M,h-S-M,24):
        for x in range(M,w-S-M,24):
            if ok[y:y+S,x:x+S].mean()<.97: continue
            t=b[y:y+S,x:x+S]
            if t.std()<7: continue
            gx,gy=np.gradient(t);e=np.linalg.eigvalsh([[(gx*gx).mean(),(gx*gy).mean()],[(gx*gy).mean(),(gy*gy).mean()]])
            if e[0]/e[1]<.15: continue
            m=cv2.matchTemplate(a[y-M:y+S+M,x-M:x+S+M],t,5);c=m.max()
            if c<.7: continue
            j=np.unravel_index(m.argmax(),m.shape);z=m.copy();z[max(0,j[0]-6):j[0]+7,max(0,j[1]-6):j[1]+7]=-1
            if z.max()>c-.1: continue
            sx=sy=0.
            if 0<j[0]<2*M and 0<j[1]<2*M:
                p=m[j[0]-1:j[0]+2,j[1]-1:j[1]+2];q=p[1,0]-2*p[1,1]+p[1,2];r=p[0,1]-2*p[1,1]+p[2,1]
                sx=.5*(p[1,0]-p[1,2])/q if q else 0;sy=.5*(p[0,1]-p[2,1])/r if r else 0
            o.append((x+S/2-.5,y+S/2-.5,j[1]-M+sx,j[0]-M+sy))
    return np.array(o).reshape(-1,4)
def world(x,y,I,Z,c,s,R):
    xi,yi=np.round(x).astype(int),np.round(y).astype(int);z=Z[yi,xi];K=np.array([[c['f']*1920*s,0,(960+c['px']*1920)*s],[0,c['f']*1920*s*c['asp'],(600+c['py']*1920)*s],[0,0,1]])
    dist=np.array([c['k'][0],c['k'][1],0,0,c['k'][2]]);n=cv2.undistortPoints(np.stack([xi,yi],1).astype(float).reshape(-1,1,2),K,dist).reshape(-1,2)
    return np.c_[n*z[:,None],z]@R+c['C'],K,dist,xi,yi
def solve(n,R=None,s=.5,a=None):
    c=C[n];R0=c['R'];R=R0 if R is None else R
    a=cv2.imread(PH[n]) if a is None else a;a=cv2.resize(a,(960,600),interpolation=3);im,Z,I=render(V,T,UV,tex,c,s,R);cov=(I>=0).mean()
    o=tiles(g(a),g(im),I,Z);k='t'
    def pnp(x,y,u,v,th):
        P,K,dist,xi,yi=world(x,y,I,Z,c,s,R);u=u+xi-x;v=v+yi-y
        ok,r,t,inl=cv2.solvePnPRansac(P,np.stack([u,v],1),K,dist,iterationsCount=2000,reprojectionError=th,confidence=.9999,flags=cv2.SOLVEPNP_EPNP)
        if not ok or inl is None or len(inl)<6: return None
        i=inl[:,0];r,t=cv2.solvePnPRefineLM(P[i],np.stack([u,v],1)[i],K,dist,r,t);Q=cv2.Rodrigues(r)[0];X=(-Q.T@t)[:,0]
        return np.degrees(np.linalg.norm(Ro.from_matrix(Q@R0.T).as_rotvec())),100*np.linalg.norm(X-c['C']),len(i),len(x),Q
    med=np.median(o[:,2:],0)*2 if len(o) else (np.nan,)*2;res=pnp(o[:,0],o[:,1],o[:,0]+o[:,2],o[:,1]+o[:,3],3.) if len(o)>=8 else None
    if res is None or res[2]<.4*res[3]:
        sf=cv2.SIFT_create(4000,contrastThreshold=.02);m=cv2.erode((I>=0).astype(np.uint8),np.ones((9,9)))*255
        k1,d1=sf.detectAndCompute(cv2.cvtColor(im,6),m);k2,d2=sf.detectAndCompute(cv2.cvtColor(a,6),None)
        if d1 is not None and d2 is not None and len(k1)>8:
            q=[x for x,y in cv2.BFMatcher().knnMatch(d1,d2,k=2) if x.distance<.75*y.distance]
            if len(q)>=10:
                A=np.array([k1[x.queryIdx].pt for x in q]);B=np.array([k2[x.trainIdx].pt for x in q]);r2=pnp(A[:,0],A[:,1],B[:,0],B[:,1],3.)
                if r2 and (res is None or r2[2]>res[2]): res=r2;k='s'
    return dict(n=n,cov=cov,nt=len(o),mx=med[0],my=med[1],kind=k,res=res)
