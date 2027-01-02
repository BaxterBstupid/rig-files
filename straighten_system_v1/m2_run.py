"""Outline every good photo. Keeps each photo's answer as soon as it is done, so a stop loses nothing."""
from m1_sam import *
from s1_lines import good,tt,C,PH,V,T,UV,render
import os
os.makedirs('sam89',exist_ok=True)
g=sorted(good,key=tt);print('photos',len(g),flush=True)
order=[g[i] for s in range(4) for i in range(s,len(g),4)]   # every 4th first, so the whole walk is covered early
for i,n in enumerate(order):
    f='sam89/%s.pkl'%n
    if os.path.exists(f): continue
    t=time.time();b=clean(cv2.imread(PH[n]));_,Z,I=render(V,T,UV,np.zeros((8,8,3),np.uint8),C[n],.5);roi=cv2.resize((I>=0).astype(np.uint8),(1920,1200))>0
    M=masks(b,roi) if roi.sum()>20000 else [];pickle.dump(dict(M=M,Z=Z.astype(np.float16),I=I.astype(np.int32)),open(f+'.t','wb'));os.rename(f+'.t',f);cv2.imwrite('sam89/%s.jpg'%n,b,[1,90])
    print('%d/%d %.1f s: %d outlines, %.0f s'%(i+1,len(order),tt(n),len(M),time.time()-t),flush=True)
print('DONE',flush=True)
