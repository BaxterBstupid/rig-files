from pose import *
from scipy.optimize import least_squares
t0=1798134577821998262;t=lambda n:(int(n[4:23])-t0)/1e9
def nm(w): return min((n for n in PH if n in C),key=lambda n:abs(t(n)-w))
Lc={31.15:(703,770),68.4:(911,650),70.8:(671,645.7),110.2:(1070,592.5),179.7:(1008,505.4),181.2:(660,531),182.5:(733,486),183.5:(758,475),183.8:(790,468),185.1:(854,415),186.4:(1215,339.5)}
Rc={31.15:(1106,779),68.4:(1331,611),70.8:(1131,596),71.8:(1038,612),110.2:(1757,597),179.7:(1380,478),181.2:(1037,501),182.5:(1151,473),183.5:(1240.6,471),183.8:(1293.6,464),185.1:(1456,410),214.0:(1488,350.6),214.6:(588.5,465)}
def tri(c,x0):
    k=list(c);f=lambda X:np.concatenate([(proj(X[None],C[nm(w)],1.)[0,:2]-c[w]) for w in k])
    r=least_squares(f,x0,loss='soft_l1',f_scale=2.);e=np.hypot(*f(r.x).reshape(-1,2).T);J=r.jac;cov=np.linalg.inv(J.T@J)*4
    return r.x,dict(zip(k,e.round(1))),1000*np.sqrt(np.diag(cov))
if __name__=='__main__':
    X,e,s=tri(Lc,[2.1,4.35,1.195]);print('L',X.round(4),'px err',e,'sd mm',s.round(1));Y,e,s=tri(Rc,[3.1,3.18,1.16]);print('R',Y.round(4),'px err',e,'sd mm',s.round(1))
    d=Y-X;print('length %.3f m, drop %.1f mm, tilt %.2f deg'%(np.linalg.norm(d),d[2]*1000,np.degrees(np.arcsin(d[2]/np.linalg.norm(d)))))
