import sys,struct,zlib,numpy as np,cv2,numba as nb
U='/mnt/user-data/uploads/'
def fbx(p):
    b=open(p,'rb').read(); big=struct.unpack('<I',b[23:27])[0]>=7500; G=[]
    def arr(o):
        t=chr(b[o]);n,e,c=struct.unpack('<III',b[o+1:o+13]);o+=13;d={'f':'<f4','d':'<f8','l':'<i8','i':'<i4','b':'i1'}[t]
        return np.frombuffer(zlib.decompress(b[o:o+c]) if e else b[o:o+n*np.dtype(d).itemsize],d)
    H=25 if big else 13
    def go(o,end):
        while o<end-H+1:
            e,n,l,nl=struct.unpack('<QQQB' if big else '<IIIB',b[o:o+H])
            if e==0:return
            nm=b[o+H:o+H+nl].decode('latin1');q=o+H+nl
            if nm in('Objects','Geometry','LayerElementUV'):
                if nm=='Geometry':G.append({'uv':[]})
                if nm=='LayerElementUV':G[-1]['uv'].append({})
                go(q+l,e)
            elif nm in('Vertices','PolygonVertexIndex') and G:G[-1][nm]=arr(q)
            elif nm in('UV','UVIndex') and G and G[-1]['uv']:G[-1]['uv'][-1][nm]=arr(q)
            o=e
    go(27,len(b));return G
def cams(p):
    D={}
    for l in open(p,encoding='utf-8-sig',errors='ignore'):
        if l.startswith('CAM|') and '.jpg' in l:
            f=l.strip().split('|');v=np.array([float(x) for x in f[2:]])
            D[f[1]]=dict(C=v[:3],R=v[-9:].reshape(3,3),f=v[6],px=v[7],py=v[8],k=v[9:12],asp=v[15],raw=v)
    return D
@nb.njit(fastmath=True)
def ras(P,T,UV,W,H,Zb,Ub,Vb,Ib):
    for t in range(len(T)):
        a,b,c=T[t]; za,zb,zc=P[a,2],P[b,2],P[c,2]
        if za<.05 or zb<.05 or zc<.05: continue
        xa,ya,xb,yb,xc,yc=P[a,0],P[a,1],P[b,0],P[b,1],P[c,0],P[c,1]
        x0=max(0,int(np.ceil(min(xa,xb,xc))));x1=min(W-1,int(max(xa,xb,xc)))
        y0=max(0,int(np.ceil(min(ya,yb,yc))));y1=min(H-1,int(max(ya,yb,yc)))
        if x1<x0 or y1<y0 or x1-x0>W//2: continue
        d=(xb-xa)*(yc-ya)-(xc-xa)*(yb-ya)
        if d==0: continue
        for y in range(y0,y1+1):
            for x in range(x0,x1+1):
                w1=((x-xa)*(yc-ya)-(xc-xa)*(y-ya))/d; w2=((xb-xa)*(y-ya)-(x-xa)*(yb-ya))/d; w0=1-w1-w2
                if w0<-1e-6 or w1<-1e-6 or w2<-1e-6: continue
                i=w0/za+w1/zb+w2/zc; z=1/i
                if z<Zb[y,x]:
                    Zb[y,x]=z;Ib[y,x]=t
                    Ub[y,x]=(w0*UV[t,0,0]/za+w1*UV[t,1,0]/zb+w2*UV[t,2,0]/zc)*z
                    Vb[y,x]=(w0*UV[t,0,1]/za+w1*UV[t,1,1]/zb+w2*UV[t,2,1]/zc)*z
def proj(V,c,s=1.,R=None):
    q=(V-c['C'])@(c['R'] if R is None else R).T;z=q[:,2];zz=np.where(z>.02,z,1);x=q[:,0]/zz;y=q[:,1]/zz;r=x*x+y*y;k=c['k']
    d=1+k[0]*r+k[1]*r*r+k[2]*r**3; f=c['f']*1920
    X=(x*d*f+960+c['px']*1920)*s;Y=(y*d*f*c['asp']+600+c['py']*1920)*s
    z=np.where((r>2.2)|(z<.05),-1,z);return np.stack([X,Y,z],1)
def render(V,T,UV,tex,c,s=.5,R=None):
    W,H=int(1920*s),int(1200*s);Z=np.full((H,W),1e9);u=np.zeros((H,W),np.float32);v=u.copy();I=np.full((H,W),-1)
    ras(proj(V,c,s,R),T,UV,W,H,Z,u,v,I);h,w=tex.shape[:2]
    im=cv2.remap(tex,(u*w-.5).astype(np.float32),((1-v)*h-.5).astype(np.float32),cv2.INTER_LINEAR);im[I<0]=0
    return im,Z,I
