"""TURN CHECK v1 (2026-12-30, tally chat). Reads only; writes nothing.
Do the placed photos POINT the way the LiDAR's own path says they should?
  python turn_check_v1.py <camera export .html> <l2path path_thin.csv>
The camera export: RealityScan's report with one line per photo (name, x, y, z ... and the 9 rotation numbers LAST, world to camera).
One fixed lens-to-LiDAR turn and one fixed frame turn are fitted to all photos; what is left over is each photo's turn error.
A piece holding two groups that disagree shows as stretches many degrees off.
Tested on the XMAS 12-24 whole-walk placing: median 1.5 deg, 90 % under 3.5, largest 9.1.
Control: five stretches turned 17 deg on purpose; all five were flagged and no others."""
import sys, re, csv, numpy as np
from scipy.spatial.transform import Rotation as Q, Slerp
s=re.sub(r'<[^>]+>',' ',open(sys.argv[1],errors='ignore').read()); cam=[]
for l in s.split('\n'):
    m=re.search(r'(img_(\d{19})\.jpg)(.*)',l)
    if m:
        v=[float(x) for x in re.findall(r'-?\d+\.?\d*(?:[eE][-+]?\d+)?',m.group(3))]
        if len(v)>=12: cam.append((int(m.group(2)),v[-9:]))
if not cam: sys.exit('no photo lines with a rotation found: check the export format')
cam.sort(); ns=np.array([c[0] for c in cam]); M=np.array([c[1] for c in cam]).reshape(-1,3,3)
bad=np.abs(np.einsum('nij,nkj->nik',M,M)-np.eye(3)).max((1,2))>1e-3
if bad.mean()>.01: sys.exit('the last 9 numbers are not rotations: check the export format')
ns,M=ns[~bad],M[~bad]
r=list(csv.reader(open(sys.argv[2]))); h=r[0]; D=[(int(x[0]),[float(x[h.index(k)]) for k in ('qx','qy','qz','qw')]) for x in r[1:]]
D=sorted({a:b for a,b in D}.items()); z=ns[0]; t=np.array([(a-z)/1e9 for a,_ in D]); q=np.array([b for _,b in D]); p=(ns-z)/1e9
k=(p>t[0])&(p<t[-1]); p=p[k]; C=Q.from_matrix(M[k]); L=Slerp(t,Q.from_quat(q))(p)
best=None
# several starts, trimmed fit, so the larger agreeing group sets the frame
for seed in range(12):
    rng=np.random.default_rng(seed); a=rng.integers(0,max(1,len(p)-40)); w=(np.arange(len(p))>=a)&(np.arange(len(p))<a+max(40,len(p)//4)); W=Q.identity()
    for _ in range(60):
        X=(C[w]*W.inv()*L[w]).mean(); W=(L[w]*X.inv()*C[w]).mean(); e=np.degrees((L*X.inv()*C*W.inv()).magnitude()); w=e<=max(np.percentile(e,50),3)
    if best is None or np.median(e)<best[0]: best=(np.median(e),e)
e=best[1]; print('photos',len(p),' turn off, degrees: median %.1f  90%% under %.1f  largest %.1f'%tuple(np.percentile(e,[50,90,100])))
print('over 6 degrees: %d photos'%(e>6).sum()); cut=np.where(np.diff(p)>2)[0]+1
seg=[g for G in np.split(np.arange(len(p)),cut) for g in np.array_split(G,max(1,int(np.ceil((p[G[-1]]-p[G[0]])/15))))]
for g in seg: print('  photo time %6.1f to %6.1f s   %4d photos   median %.1f   largest %.1f%s'%(p[g[0]],p[g[-1]],len(g),np.median(e[g]),e[g].max(),'   <-- LOOK' if np.median(e[g])>6 else ''))
