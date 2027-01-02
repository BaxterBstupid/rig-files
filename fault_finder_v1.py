"""FAULT FINDER v1 (tally chat, January 1, 2027). Reads pictures only; runs nothing in RealityScan.
Compares a render with the PHOTO taken from the same camera and marks where they disagree.
  python3 fault_finder_v1.py photo.png render.png marked.jpg
Both pictures: same size, same camera, same lens (the sheets' own panels do). Pure green = nothing built.
RED wrong: the spot does not match the photo, even moved by up to 10 px.
ORANGE soft: it matches less than well and has under half the photo's fine detail.
MAGENTA blotch: the photo is plain there, the render is not.
Brightness is not judged. Blown-out parts of the photo cannot be judged and are skipped.
First run, XMAS corner, 4 cameras: Mosaicing 16.9 %, B 21.3 %, photo-consistency 25.5 % marked;
the operator had ranked Mosaicing first before this existed. Limits were set by hand, not learned."""
import sys,numpy as np,cv2
S,M=48,10
def grey(a): return cv2.cvtColor(a,cv2.COLOR_BGR2LAB)[...,0].astype(np.float32)
def band(a):
    L=cv2.cvtColor(a,cv2.COLOR_BGR2GRAY).astype(np.float32); return cv2.GaussianBlur(L,(0,0),1.5)-cv2.GaussianBlur(L,(0,0),6)
def find(ph,r,ok=None):
    i=r.astype(int)
    built=~((i[...,1]>i[...,2]+40)&(i[...,1]>i[...,0]+40)) if ok is None else ok
    lp=cv2.GaussianBlur(grey(ph),(0,0),1.2); lr=cv2.GaussianBlur(grey(r),(0,0),1.2); bp,br=band(ph),band(r)
    h,w=lp.shape; out=[]
    for y in range(M,h-S-M,S):
        for x in range(M,w-S-M,S):
            if built[y:y+S,x:x+S].mean()<.9: continue
            p0=lp[y:y+S,x:x+S]; t=lr[y:y+S,x:x+S]
            if p0.mean()>245: continue
            m=float(cv2.matchTemplate(lp[y-M:y+S+M,x-M:x+S+M],t,cv2.TM_CCOEFF_NORMED).max()) if t.std()>.3 else 0.
            a=bp[y:y+S,x:x+S].std()/(ph[y:y+S,x:x+S].mean()+12); b=br[y:y+S,x:x+S].std()/(r[y:y+S,x:x+S].mean()+12)
            flat=p0.std()<4
            k='wrong' if not flat and m<.55 else 'soft' if not flat and m<.9 and b<.5*a and a>.03 else 'blotch' if flat and b>2.5*a+.02 else ''
            out.append((x,y,k,round(m,2)))
    return out
def draw(r,o):
    C={'wrong':(0,0,255),'soft':(0,170,255),'blotch':(255,0,255)}; v=r.copy()
    for x,y,k,_ in o:
        if k: cv2.rectangle(v,(x,y),(x+S,y+S),C[k],-1)
    return cv2.addWeighted(v,.45,r,.55,0)
if __name__=='__main__':
    ph,r=cv2.imread(sys.argv[1]),cv2.imread(sys.argv[2])
    if ph is None or r is None or ph.shape!=r.shape: sys.exit('FAIL: pictures missing or not the same size')
    o=find(ph,r); cv2.imwrite(sys.argv[3],draw(r,o)); n=len(o) or 1
    print('spots',len(o),*(f'{k} {100*sum(q[2]==k for q in o)/n:.1f}%' for k in('wrong','soft','blotch')),f'all {100*sum(bool(q[2]) for q in o)/n:.1f}%')
