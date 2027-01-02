from pose import *
import pickle,base64
res=pickle.load(open('occ.pkl','rb'));t0=1798134577821998262;t=lambda n:(int(n[4:23])-t0)/1e9
raw={l.strip().split('\\')[-1]:l.strip() for l in open(U+'rs/for_repo_2026-12-30/corner_near736.imagelist',encoding='utf-8-sig') if 'img_' in l}
A=[n for n in L if res[n][2]>.8];B=[n for n in L if n not in A and (97.1<t(n)<100.8 or 148.3<t(n)<150.6)];K=[n for n in L if n not in A]
O='/mnt/user-data/outputs/'
for f,x in(('corner_blocked%d.imagelist'%len(A),A),('corner_shifted%d.imagelist'%len(B),B),('corner_near%d_sees_corner.imagelist'%len(K),K)):
    open(O+f,'w',newline='').write('\r\n'.join(raw[n] for n in x)+'\r\n');print(f,len(x))
u=sorted({round(t(n),1) for n in A});print('blocked times',[ (a) for a in u if a<100][:12],min(a for a in u if a>100),max(u));print('shifted groups',sum(t(n)<110 for n in B),sum(t(n)>110 for n in B))
def row(w,wire):
    n=min((n for n in PH if n in C),key=lambda n:abs(t(n)-w));a=cv2.resize(cv2.imread(PH[n]),(960,600),interpolation=3);im,Z,I=render(V,T,UV,tex,C[n])
    a=cv2.convertScaleAbs(a,alpha=1.2,beta=10);b=im.copy();b[I<0]=(60,60,60);o=a.copy();e=cv2.Canny(cv2.GaussianBlur(im,(0,0),1.5),40,90);e[cv2.erode((I>=0).astype(np.uint8),np.ones((7,7)))==0]=0;o[cv2.dilate(e,np.ones((2,2)))>0]=(0,255,255)
    return [a,b,o]
h='<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>XMAS cameras against the photos</title><style>body{background:#151515;color:#eee;font:17px Arial;margin:16px}div{display:grid;grid-template-columns:repeat(3,1fr);gap:6px}img{width:100%;cursor:zoom-in}img.z{position:fixed;inset:0;width:100vw;height:100vh;object-fit:contain;background:#000;cursor:zoom-out;z-index:9}@media(max-width:700px){div{grid-template-columns:1fr}}</style><p>Left: the photo. Middle: the corner model seen from where RealityScan says that photo was taken. Right: the model\'s edges in yellow on the photo. They should sit on the objects. Click a picture to enlarge.</p>'
for w,c in((181.2,'181.2 s: a camera that lines up'),(100.06,'100.1 s: same room, camera off by about 80 pixels'),(149.04,'149.0 s: from the doorway, camera off by about 45 pixels'),(143.1,'143.1 s: taken in the wood-paneled room. The corner is behind a wall, yet this photo was in the build')):
    h+=f'<h3>{c}</h3><div>'+''.join('<img onclick="this.classList.toggle(\'z\')" src="data:image/jpeg;base64,%s">'%base64.b64encode(cv2.imencode('.jpg',x,[1,86])[1]).decode() for x in row(w,0))+'</div>'
open(O+'XMAS_CAMERAS_AGAINST_PHOTOS_v1_2027-01-01.html','w').write(h)
