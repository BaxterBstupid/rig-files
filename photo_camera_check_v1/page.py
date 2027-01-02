from m4 import *
import base64
F=np.load('fix1.npz');tx=cv2.imread('fix1_tex.png');M_=np.load('mant.npz');X,u,o,up,Ln=[M_[k] for k in('X','u','o','n','L')];Ln=float(Ln)
S=[(V,T,UV,tex),(F['V'],F['T'],F['UV'],tx)]
def cl(v,t_,c,I,Zz):
    f=np.cross(v[t_[:,1]]-v[t_[:,0]],v[t_[:,2]]-v[t_[:,0]]);f/=np.linalg.norm(f,axis=1)[:,None]+1e-12;l=up*.75+o*.25+u*.6;l/=np.linalg.norm(l);f*=np.sign(-(f@c['R'][2]))[:,None];s=np.clip(f@l,-1,1)*.45+.5;z=np.zeros(I.shape+(3,),np.uint8);z[I>=0]=(20+215*s[I[I>=0]])[:,None];return z
def e64(x): return base64.b64encode(cv2.imencode('.jpg',x,[1,88])[1]).decode()
c0=C[nm(183.5)]
def virt(p,q):
    f=(q-p)/np.linalg.norm(q-p);r=np.cross(f,up);r/=np.linalg.norm(r);d=np.cross(f,r);return dict(c0,C=p,R=np.stack([r,d,f]))
views=[('From the front (183.5 s)',183.5,None),('From the window side (185.1 s)',185.1,None),('From the tree side (70.8 s)',70.8,None),('Along the shelf. No photo was taken from here',None,virt(X-.55*u+.42*o+.12*up,X+.75*u-.03*up)),('From just above. No photo was taken from here',None,virt(X+.5*u+.75*o+.38*up,X+.8*u-.03*up))]
h='<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>XMAS mantel before and after</title><style>body{background:#151515;color:#eee;font:17px Arial;margin:16px}div{display:grid;grid-template-columns:1fr 1fr;gap:6px}figure{margin:0}img{width:100%;cursor:zoom-in}figcaption{color:#bbb;padding:2px 0 8px}img.z{position:fixed;inset:0;width:100vw;height:100vh;object-fit:contain;background:#000;cursor:zoom-out;z-index:9}@media(max-width:700px){div{grid-template-columns:1fr}}</style><h2>The mantel shelf: photo, before, after</h2><p>Only the shelf was changed. The gray pictures show shape with no paint. Click to enlarge.</p>'
prev=[]
for k,(ttl,w,vc) in enumerate(views):
    c=C[nm(w)] if w else vc;q=proj(np.array([X,X+Ln*u]),c,1.)
    R_=[render(*s_,c,1.) for s_ in S];tp=[r[0] for r in R_];cy_=[cl(s_[0],s_[1],c,r[2],r[1]) for s_,r in zip(S,R_)]
    if w: x0=int(max(0,q[:,0].min()-70));x1=int(min(1920,q[:,0].max()+70));m=int(q[:,1].mean());hh=int((x1-x0)*.2);sl=(slice(max(0,m-hh),m+hh),slice(x0,x1))
    else: sl=(slice(150,1100),slice(100,1820))
    b=lambda z:cv2.resize(cv2.convertScaleAbs(z[sl],alpha=1.15,beta=8),(1100,int(1100*z[sl].shape[0]/z[sl].shape[1])),interpolation=3)
    it=([('The photo',b(cv2.imread(PH[nm(w)])))] if w else [])+[('Before',b(tp[0])),('After',b(tp[1])),('Before, shape only',b(cy_[0])),('After, shape only',b(cy_[1]))]
    h+=f'<h3>{ttl}</h3><div>'+''.join(f'<figure><img onclick="this.classList.toggle(\'z\')" src="data:image/jpeg;base64,{e64(i)}"><figcaption>{t_}</figcaption></figure>'+('<span></span>' if t_=='The photo' else '') for t_,i in it)+'</div>'
    if k in(2,3,4): prev.append(np.hstack([cv2.resize(i,(480,int(480*i.shape[0]/i.shape[1]))) for _,i in it[-4:]]))
open('/mnt/user-data/outputs/XMAS_MANTEL_STRAIGHT_v1_2027-01-01.html','w').write(h);cv2.imwrite('pv.jpg',np.vstack(prev))
