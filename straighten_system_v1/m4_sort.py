"""Sort into green, yellow, red. Number the objects. Score the known answers."""
import sys;sys.path.insert(0,'/home/claude/cam')
from m3_agree import *
from m4 import nm,tri
from k2 import TR_,W
import cv2
A=pickle.load(open('agree.pkl','rb'));O,meta=A['O'],A['meta'];_,M,Vis,_,vc,_=load();M_=np.load('mant.npz');up=M_['n']
clk=lambda q,x0,y0:(q[0]/2+x0,q[1]/2+y0)
TL,e1,_=tri({182.5:clk((322,258),650,100),110.2:clk((345,455),1000,50)},M_['X']+np.array([0,0,1.]));TR,e2,_=tri({182.5:clk((908,98),650,100),110.2:clk((1262,45),1000,50)},M_['Y']+np.array([0,0,1.]))
ux=TR-TL;wid=np.linalg.norm(ux);ux/=wid;nx=np.cross(ux,up);nx/=np.linalg.norm(nx);cc=np.mean([C[n]['C'] for n in A['names']],0)
if (cc-TL)@nx<0: nx=-nx
print('mirror frame',wid.round(3),'m wide, px err',e1,e2)
R_=vc-TL;along,down,out=R_@ux,-(R_@up),R_@nx;shelf=(M_['X']-TL)@up*-1;glass=(along>.04)&(along<wid-.04)&(down>.04)&(down<shelf)&(out<.03)
fl=(vc@up);floor=fl<.03
sizes=[]
for o in O:
    q=o['vox'];
    if len(q)<6: o['kind']='red';o['why']='too small to place';continue
    P=vc[q];s=np.linalg.svd(P-P.mean(0),compute_uv=False)/np.sqrt(len(P));area=len(q)*VOX**2;o['area']=area;o['flat']=s[2]
    if floor[q].mean()>.6: o['kind'],o['why']='red','floor or rug'
    elif not o['green'] and glass[q].mean()>.5: o['kind'],o['why']='red','reflection in the mirror'
    elif area>.5 and s[2]<.03: o['kind'],o['why']='red','too large and flat: a wall or a curtain'
    elif area>.3 and sum(g is not o and g['green'] and len(g['vox'])<.5*len(q) and np.isin(g['vox'],q).mean()>.7 for g in O)>=3: o['kind'],o['why']='red','several objects in one outline'
    elif o['green']: o['kind'],o['why']='green','agreed'
    else: o['kind'],o['why']='yellow','not agreed yet'
import collections;print(collections.Counter((o['kind'],o['why']) for o in O));print('green on the glass',sum(o['kind']=='green' and glass[o['vox']].mean()>.5 for o in O),'yellow seen by one photo only',sum(o['kind']=='yellow' and o['n']==1 for o in O))
# one number per object: the same thing seen from different sides can come out as two lists. Join them if they fill the same place and are not two separate outlines in the same photos
from scipy.spatial import cKDTree
G=sorted([o for o in O if o['kind']=='green'],key=lambda o:-o['n']);ph=lambda o:set(meta[i]['n'] for i in o['mem']);par=list(range(len(G)))
def fr(i):
    while par[i]!=i: i=par[i]
    return i
TT=[cKDTree(vc[o['vox']]) for o in G];nj=0;P_=[ph(o) for o in G]
for i in range(len(G)):
    for j in range(i+1,len(G)):
        if np.linalg.norm(G[i]['c']-G[j]['c'])>.25: continue
        f=min((TT[j].query(vc[G[i]['vox']])[0]<.025).mean(),(TT[i].query(vc[G[j]['vox']])[0]<.025).mean());both=len(P_[i]&P_[j])/min(len(P_[i]),len(P_[j]))
        if f>=.5 and both<=.25:
            a,b=fr(i),fr(j)
            if a!=b and len(P_[a]&P_[b])/min(len(P_[a]),len(P_[b]))<=.25: par[max(a,b)]=min(a,b);P_[min(a,b)]=P_[a]|P_[b];nj+=1
ro=sorted(set(fr(i) for i in range(len(G))),key=lambda r:-len(P_[r]));num={r:k+1 for k,r in enumerate(ro)}
for i,o in enumerate(G): o['num']=num[fr(i)];o['allph']=len(P_[fr(i)])
print('green lists',len(G),'joined',nj,'-> numbered objects',len(ro))
pickle.dump(dict(O=O,meta=meta,names=A['names'],TL=TL,ux=ux,nx=nx,up=up),open('sorted.pkl','wb'))
# known answers, hand-marked corners in photos
cl=lambda L,x0,y0:[clk(q,x0,y0) for q in L];ci=lambda x,y,rx,ry:[(x+rx*np.cos(t),y+ry*np.sin(t)) for t in np.linspace(0,6.28,24)]
KN={'truck card':{w:[TR_[k][W.index(w)] for k in('TL','TR','BR','BL')] for w in W},
'clock':{182.5:cl([(468,612),(672,617),(668,750),(638,750),(636,675),(570,675),(568,750),(532,750),(536,705),(480,705)],650,100),110.2:cl([(523,875),(568,862),(660,868),(852,878),(845,940),(832,1000),(828,1085),(782,1085),(778,962),(670,970),(672,1085),(615,1085),(624,1008),(540,1003),(538,915)],1000,50)},
'clock face':{182.5:cl(ci(507,652,32,42),650,100),110.2:cl(ci(580,948,43,55),1000,50)},
'blue vase':{182.5:cl([(275,612),(330,612),(326,672),(335,706),(250,706),(262,690),(280,668)],650,100),110.2:cl([(276,885),(335,885),(330,950),(368,990),(350,1005),(250,1003),(262,985),(287,955)],1000,50)}}
fm=lambda m:(lambda z:(z.__setitem__((slice(m['y'],m['y']+m['m'].shape[0]),slice(m['x'],m['x']+m['m'].shape[1])),m['m']),z)[1])(np.zeros((1200,1920),bool))
mem={};[mem.setdefault(i,o) for o in O for i in o['mem']]
for k,d in KN.items():
    for w,q in d.items():
        n=nm(w)
        if n not in A['names']: print(k,w,'not in the 89');continue
        S=pickle.load(open('sam89/%s.pkl'%n,'rb'))['M'];T_=cv2.fillPoly(np.zeros((1200,1920),np.uint8),[np.round(np.array(q)).astype(np.int32)],1)>0
        r=[(lambda f:(f&T_).sum()/(f|T_).sum())(fm(m)) for m in S];j=int(np.argmax(r));mi=[i for i,m in enumerate(meta) if m['n']==n and m['k']==j];o=mem.get(mi[0]) if mi else None
        print('%-11s %.1f s overlap %.2f ->'%(k,w,r[j]),(o['kind'],o.get('num'),'agreed by %d of %d'%(o['n'],o['seen'])) if o else 'twin of another / off the model')
