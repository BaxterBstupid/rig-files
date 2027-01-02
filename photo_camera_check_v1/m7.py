from m4 import *
Rc[214.5]=Rc.pop(214.6);L2={k:v for k,v in Lc.items() if k not in(68.4,70.8)};L2[68.4]=(880.3,651)
n=np.array([.0452,-.0155,.9989]);n/=np.linalg.norm(n)
X,e,s=tri(L2,[2.1,4.35,1.2]);Y,e2,s2=tri(Rc,[3.1,3.18,1.16]);print(X.round(4),e,s.round(1));d=Y-X;print('length',np.linalg.norm(d),'vs floor',np.degrees(np.arcsin(d@n/np.linalg.norm(d))))
u=d/np.linalg.norm(d);o=np.cross(u,n);o/=np.linalg.norm(o);o=o if (C[nm(182.5)]['C']-X)@o>0 else -o;up=np.cross(o,u);up*=np.sign(up@n)
lay={'A':{185.1:(856,427),183.8:(792,478.5),183.5:(760,485.4),186.4:(1217,354.8),182.5:(733.6,495),110.2:(1072,603)},'B':{185.1:(861,431.3),183.8:(797.5,482),183.5:(765.5,488),186.4:(1224,358.7)},'C':{185.1:(870.3,436.5),183.8:(806.5,486.5),183.5:(775.5,492.7),186.4:(1233.6,364)}}
pr=[]
for k,c in lay.items():
    f=lambda p:np.concatenate([proj((X+p[0]*(u-o)-p[1]*up)[None],C[nm(w)],1.)[0,:2]-c[w] for w in c])
    r=least_squares(f,[.01,.03]);pr.append(r.x);print(k,'inset %.1f mm, bottom %.1f mm down'%tuple(1000*r.x),'err px',np.abs(r.fun).round(1))
np.savez('mant.npz',X=X,Y=Y,u=u,o=o,n=up,pr=np.array(pr),L=np.linalg.norm(d))
# check: straight lines over photos
out=[]
for w in(183.5,185.1,70.8,214.0):
    m=nm(w);a=cv2.imread(PH[m]);q=proj(np.array([X,Y]),C[m],1.);cols=[(0,255,255),(0,128,255),(255,0,255),(0,255,0)]
    for (i,c),col in zip([(0,0)]+[tuple(p) for p in pr],cols):
        P=np.array([X+i*(u-o)-c*up+u*t_*(np.linalg.norm(d)-2*i) for t_ in np.linspace(0,1,60)]);Q=proj(P,C[m],1.)[:,:2];cv2.polylines(a,[(Q*16).round().astype(np.int32)],False,col,1,cv2.LINE_AA,4)
    x0,x1=int(q[:,0].min())-20,int(q[:,0].max())+20;x0=max(0,x0);x1=min(1919,x1);y0=int(max(0,q[:,1].min()-40));y1=int(q[:,1].max()+60);z=a[y0:y1,x0:x1];out.append(cv2.resize(z,(1500,int(1500*z.shape[0]/z.shape[1])),interpolation=2))
cv2.imwrite('m7.jpg',np.vstack(out))
