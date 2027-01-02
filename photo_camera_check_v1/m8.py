from m4 import *
M_=np.load('mant.npz');X,u,o,up,pr,Ln=[M_[k] for k in('X','u','o','n','pr','L')];Ln=float(Ln)
f=lambda a,b,c:X+np.multiply.outer(a,u)+np.multiply.outer(b,o)+np.multiply.outer(c,up)
P=V-X;va,vb,vc=P@u,P@o,P@up
# wall behind: offset of wall beside the right end
k=(va>Ln+.03)&(va<Ln+.12)&(vc>-.15)&(vc<.1);print('wall b beside right end',np.percentile(vb[k],[10,50,90]).round(3) if k.any() else None)
BK=-.24
(iA,cA),(iB,cB),(iC,cC)=pr
prof=[(BK,0),(0,0),(-iA,-cA),(-iB,-cA),(-iB,-cB),(-iC,-cB),(-iC,-cC),(BK,-cC)]  # (b,c); ends inset by -b for front part
ga,gb,gc=[q.mean(1) for q in(va[T],vb[T],vc[T])]
cut=(ga>-.004)&(ga<Ln+.035)&(((gb>BK)&(gb<.10)&(gc>-cC-.004)&(gc<.005))|((gb>-.004)&(gb<.10)&(gc>-cC)&(gc<.008)))
uc=UV.mean(1);col=tex[np.clip(((1-uc[:,1])*8192).astype(int),0,8191),np.clip((uc[:,0]*8192).astype(int),0,8191)].astype(int);bare=np.abs(col-tex[10,10].astype(int)).max(1)<4;zb=(ga>-.004)&(ga<Ln+.05)&(gb>-.3)&(gb<.1)&(gc>-cC-.01)&(gc<.01);print('unpainted tris total',bare.sum(),'near shelf',(bare&zb).sum());cut|=bare&zb
print('triangles cut',cut.sum(),'of',len(T))
# photos for paint
names=[nm(w) for w in(183.5,183.8)];IM={n:cv2.imread(PH[n]).astype(np.float32) for n in names}
LE=[nm(w) for w in(68.4,69.3,70.8,71.4)];IM.update({n:cv2.imread(PH[n]).astype(np.float32) for n in LE})
def samp(W,ns,ref):
    S=[]
    for n in ns:
        q=proj(W.reshape(-1,3),C[n],1.).astype(np.float32);v=cv2.remap(IM[n],q[:,0].reshape(W.shape[:2]),q[:,1].reshape(W.shape[:2]),cv2.INTER_LINEAR,borderValue=(np.nan,)*3);v[(q[:,2]<0).reshape(W.shape[:2])]=np.nan;S.append(v)
    G_=[]
    for n in ns:
        q=proj(W0.reshape(-1,3),C[n],1.).astype(np.float32);i=(q[:,0]>5)&(q[:,0]<1914)&(q[:,1]>5)&(q[:,1]<1194)&(q[:,2]>0);G_.append(TG/np.median(cv2.remap(IM[n],q[i,0:1],q[i,1:2],1)[:,0],0))
    S=[v*gg for v,gg in zip(S,G_)]
    return np.nanmedian(np.stack(S),0)
fm=(ga>.2)&(ga<1.5)&(gb>-.06)&(gb<.01)&(gc<-.008)&(gc>-.03);uvc=UV[fm].mean(1);TG=np.median(tex[((1-uvc[:,1])*8192).astype(int),(uvc[:,0]*8192).astype(int)],0);print('model paint on shelf front',TG)
W0=X+np.linspace(.2,1.5,300)[:,None,None]*u-np.linspace(.008,.03,10)[None,:,None]*up
px=.001;atl=[];VV=[];FF=[];UU=[];x0,y0=200,0
tex2=tex.copy();H=8192
used=np.zeros((H,H),bool);uvp=UV.reshape(-1,2);free_y=int((1-uvp[:,1].max())*H)-60;print('free rows above',free_y);cy=40;cnt=0
def add(quad,ns,ref,nu,nv,flat=None,trim=0):
    global cy,cnt
    s,t_=np.meshgrid((np.arange(nu)+.5)/nu,(np.arange(nv)+.5)/nv);A,B,C_,D_=quad;s=s[...,None];t_=t_[...,None]
    W=(A*(1-s)+B*s)*(1-t_)+(D_*(1-s)+C_*s)*t_
    im=samp(W,ns,ref) if flat is None else np.broadcast_to(flat,(nv,nu,3)).copy()
    im=np.nan_to_num(im,nan=150.);im=np.array(im)
    if flat is None and trim:
        if trim&1: im[:3]=im[3:4]
        if trim&2: im[-3:]=im[-4:-3]
    pad=6;q=cv2.copyMakeBorder(np.clip(im,0,255).astype(np.uint8),pad,pad,pad,pad,cv2.BORDER_REPLICATE);tex2[cy:cy+q.shape[0],40:40+q.shape[1]]=q
    yy,xx=cy+pad,40+pad;uv=np.array([[xx,yy],[xx+nu,yy],[xx+nu,yy+nv],[xx,yy+nv]])/H;uv[:,1]=1-uv[:,1]
    K=16 if nu>600 else 2
    for h in range(K):
        a0,a1=h/K,(h+1)/K;L_=lambda p,q_,r:p*(1-r)+q_*r
        VV.extend([L_(A,B,a0),L_(A,B,a1),L_(D_,C_,a1),L_(D_,C_,a0)]);w_=np.array([L_(uv[0],uv[1],a0),L_(uv[0],uv[1],a1),L_(uv[3],uv[2],a1),L_(uv[3],uv[2],a0)])
        FF.extend([[cnt,cnt+1,cnt+2],[cnt,cnt+2,cnt+3]]);UU.extend([w_[[0,1,2]],w_[[0,2,3]]]);cnt+=4
    cy+=q.shape[0]+4;return im
pt=lambda a,b,c:X+a*u+b*o+c*up
ins=lambda b:-max(b,-iC) if b<0 else 0
front=None
for j in range(1,6):
    (b1,c1),(b2,c2)=prof[j],prof[j+1];i1,i2=ins(b1),ins(b2);nv=max(3,int(round(np.hypot(b1-b2,c1-c2)/px)))
    im=add([pt(i1,b1,c1),pt(Ln-i1,b1,c1),pt(Ln-i2,b2,c2),pt(i2,b2,c2)],names,0,int(Ln/px),nv,trim=(1 if j==1 else 2 if j==5 else 0))
    if j==1: front=np.median(im[10:28],(0,1))
print('front colour',front);add([pt(0,BK,0),pt(Ln,BK,0),pt(Ln,0,0),pt(0,0,0)],None,0,int(Ln/px),int(-BK/px),flat=front)
add([pt(iC,-iC,-cC),pt(Ln-iC,-iC,-cC),pt(Ln-iC,BK,-cC),pt(iC,BK,-cC)],None,0,int(Ln/px),60,flat=front*.55)
for side in(0,1):
    for j in range(1,6):
        (b1,c1),(b2,c2)=prof[j],prof[j+1];i1,i2=ins(b1),ins(b2);e=(lambda i:i) if side==0 else (lambda i:Ln-i);nv=max(3,int(round(np.hypot(b1-b2,c1-c2)/px)))
        add([pt(e(i1),b1,c1),pt(e(i1),BK,c1),pt(e(i2),BK,c2),pt(e(i2),b2,c2)],LE if side==0 else [nm(183.8),nm(183.5)],0,int(-BK/px),nv)
VV=np.array(VV);FF=np.array(FF);UU=np.array(UU)
V2=np.vstack([V,VV]);T2=np.vstack([T[~cut],FF+len(V)]);UV2=np.vstack([UV[~cut],UU]);print('atlas rows',cy,'new tris',len(FF),'total',len(T2))
np.savez('fix1.npz',V=V2,T=T2,UV=UV2,cut=cut);cv2.imwrite('fix1_tex.png',tex2);cv2.imwrite('strip.png',tex2[30:cy,30:1800])
fn=np.cross(V2[T2[:,1]]-V2[T2[:,0]],V2[T2[:,2]]-V2[T2[:,0]]);fn/=np.linalg.norm(fn,axis=1)[:,None]+1e-12
rows=[]
for w in(183.5,185.1,70.8,214.0):
    n=nm(w);a=cv2.imread(PH[n]);b,_,_=render(V,T,UV,tex,C[n],1.);d,Z,I=render(V2,T2,UV2,tex2,C[n],1.);sh=np.abs(fn@C[n]['R'][2])*.75+np.abs(fn[:,2])*.25;cl=np.zeros_like(a);cl[I>=0]=(40+200*sh[I[I>=0]])[:,None]
    q=proj(np.array([pt(0,0,0),pt(Ln,0,0)]),C[n],1.)[:,:2];x0=int(max(0,q[:,0].min()-60));x1=int(min(1920,q[:,0].max()+60));ym=int(q[:,1].mean());hh=int((x1-x0)*.16)+10
    c=lambda z:cv2.resize(cv2.convertScaleAbs(z[max(0,ym-hh):ym+hh,x0:x1],alpha=1.25,beta=12),(1000,350),interpolation=3);rows.append(np.hstack([c(a),c(b),c(d),c(cl)]))
    if w==70.8:
        g_=(np.abs(d.astype(int)-tex[10,10]).max(2)<6)&(I>=0);ids=I[g_];print('grey px',g_.sum(),'new piece',(ids>=(~cut).sum()).sum());o_=np.unique(ids[ids<(~cut).sum()]);print('old tris',len(o_),'uv',UV2[o_[:3]].round(3).tolist())
cv2.imwrite('m8.jpg',np.vstack(rows))
