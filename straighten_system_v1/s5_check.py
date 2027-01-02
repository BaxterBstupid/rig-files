from s1_lines import *
import sys
D=np.load(sys.argv[1] if len(sys.argv)>1 else 'moved.npz');V3=D['V'];M=np.load('/home/claude/cam/mant.npz');X,u,o,up,Ln=[M[k] for k in('X','u','o','n','L')];Ln=float(Ln);B=np.stack([u,o,up])
for nme,v in(('before',V),('after',V3)):
    q=(v-X)@B.T;k=(np.abs(q[:,1]+.02)<.09)&(np.abs(q[:,2])<.07);r=[]
    for s in np.arange(.05,Ln-.05,.02):
        j=k&(q[:,0]>s-.012)&(q[:,0]<s+.012)
        if j.sum()<4: continue
        p=q[j];c=p[np.argmax(p[:,1]*.707+p[:,2]*.707)];r.append(c[1:])   # outermost upper corner
    r=np.array(r)*1000;print('mantel edge',nme,': off the PASSED line, out %.0f mm, up %.0f mm; wobble out %.0f, up %.0f mm'%(*np.median(r,0),*((np.percentile(r,90,0)-np.percentile(r,10,0))/2)))
def clay(v,c,s=1.):
    f=np.cross(v[T[:,1]]-v[T[:,0]],v[T[:,2]]-v[T[:,0]]);f/=np.linalg.norm(f,axis=1)[:,None]+1e-12;f*=np.sign(-(f@c['R'][2]))[:,None];l=up*.75+o*.25+u*.6;l/=np.linalg.norm(l);sh=np.clip(f@l,-1,1)*.45+.5
    im,Z,I=render(v,T,UV,tex,c,s);z=np.zeros_like(im);z[I>=0]=(20+215*sh[I[I>=0]])[:,None];return im,z
def virt(p,q):
    f=(q-p)/np.linalg.norm(q-p);r=np.cross(f,up);r/=np.linalg.norm(r);return dict(C[good[0]],C=p,R=np.stack([r,np.cross(f,r),f]))
rows=[]
for c in(virt(X+.5*Ln*u+2.3*o+.1*up,X+.5*Ln*u-.3*up),virt(X-1.1*u+1.5*o+.35*up,X+.7*u-.25*up)):
    a,b=clay(V,c),clay(V3,c);rows.append(np.hstack([cv2.resize(x,(800,500),interpolation=3) for x in(a[1],b[1],a[0],b[0])]))
cv2.imwrite('chk.jpg',np.vstack(rows))
