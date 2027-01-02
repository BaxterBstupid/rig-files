from m4 import *
# how far do the shelf's edges sit from the photo's edges? and match in the shelf band
F=np.load('fix1.npz');tx=cv2.imread('fix1_tex.png');M_=np.load('mant.npz');X,u,up,Ln,pr,o=[M_[k] for k in('X','u','n','L','pr','o')]
for w in(182.9,183.2,183.5,183.8,185.1,186.4,68.4,69.3,70.8,71.4,110.2,181.2,214.0,214.5):
    n=nm(w);a=g(cv2.imread(PH[n]));r=[]
    for (v,t_,uv,x_) in((V,T,UV,tex),(F['V'],F['T'],F['UV'],tx)):
        im,Z,I=render(v,t_,uv,x_,C[n],1.);b=g(im);off=[];cc=[]
        for s_ in np.arange(.06,Ln-.05,.04):
            p=proj((X+s_*u-.018*up)[None],C[n],1.)[0];x,y=int(round(p[0])),int(round(p[1]))
            if not(40<x<1880 and 50<y<1150): continue
            q=cv2.matchTemplate(a[y-42:y+43,x-20:x+21],b[y-22:y+23,x-20:x+21],5)[:,0]
            cc.append(q[20])
            pa,pb=[z[y-25:y+26,x-4:x+5].mean(1) for z in(a,b)]
            e=lambda z:np.argmax(np.diff(z)[3:38])   # dark above to white shelf
            off.append(e(pb)-e(pa))
        r+=[len(off),np.median(np.abs(off)) if off else np.nan,np.percentile(np.abs(off),90) if off else np.nan,np.mean(cc) if cc else np.nan]
    print('%6.1f used for paint:%s | before: edge off %.0f px, worst tenth %.0f, match %.2f | after: %.0f, %.0f, %.2f'%(w,'yes' if w in(183.5,183.8) else 'no ',*r[1:4],*r[5:8]))
