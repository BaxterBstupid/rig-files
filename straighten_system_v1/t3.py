import numpy as np
B=np.load('blob.npz');P,res,tex,OFF,span=[B[k] for k in('P','res','tex','OFF','span')];z=len(OFF)//2;s0=res[:,z];r=np.nan_to_num(res,nan=-1);bi=r.argmax(1);sb=r.max(1);ok=(tex>6)&(span>12)&np.isfinite(s0)
print('judgeable',ok.mean().round(2),'agreement at the surface pct',np.percentile(s0[ok],[10,25,50,75,90]).round(2))
g=ok&(sb>.6)&(sb-s0>.15);print('moved would fix',g.sum(),'mean |move| cm',np.abs(OFF[bi[g]]).mean()*100);bad=ok&(sb<.3);print('agree nowhere',bad.sum())
print('best offset histogram (judgeable, best>.6):',dict(zip((OFF*100).round().astype(int),np.bincount(bi[ok&(sb>.6)],minlength=len(OFF)))))
M=np.load('/home/claude/cam/mant.npz');Q=(P-M['X'])@np.stack([M['u'],M['o'],M['n']]).T;L=float(M['L'])
def rep(n,k): k=k&np.isfinite(s0);j=k&ok;print('%-34s spots %5d judgeable %.2f agree %.2f | best %.2f | nowhere %.2f'%(n,k.sum(),ok[k].mean(),np.median(s0[j]) if j.any() else -1,np.median(sb[j]) if j.any() else -1,(sb[j]<.3).mean() if j.any() else -1))
rep('THE BLOB (failed by eye)',(Q[:,0]>.04)&(Q[:,0]<.17)&(Q[:,1]>.03)&(Q[:,1]<.15)&(Q[:,2]>0)&(Q[:,2]<.12));rep('rest of shelf front',(Q[:,0]>.4)&(Q[:,0]<1.5)&(np.abs(Q[:,1]+.02)<.04)&(Q[:,2]>-.06)&(Q[:,2]<.005));rep('mantel objects',(Q[:,0]>.2)&(Q[:,0]<1.6)&(Q[:,2]>.02)&(Q[:,2]<.3)&(Q[:,1]<0));rep('floor/rug',(P[:,2]<.05));rep('garland',(Q[:,0]>.2)&(Q[:,0]<1.6)&(Q[:,2]<-.1)&(Q[:,2]>-.3)&(Q[:,1]>-.1)&(Q[:,1]<.2));rep('all',np.ones(len(P),bool))
# control: shuffled partner = chance level
print('chance level ~0; share of surface agreeing >.5:',(s0[ok]>.5).mean().round(2))
