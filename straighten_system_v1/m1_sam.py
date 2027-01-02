"""Outline every object in a photo (MobileSAM). Photo is brightened, cleaned of grain, and read in tiles so small things are large enough."""
import sys;sys.path.append('/home/claude/dl/MobileSAM');sys.path.insert(0,'/home/claude/cam')
import torch,cv2,numpy as np,time,pickle
from mobile_sam import sam_model_registry,SamAutomaticMaskGenerator
from mobile_sam.modeling.sam import Sam
import functools
_l=torch.load;torch.load=functools.partial(_l,weights_only=True)
sam=sam_model_registry['vit_t'](checkpoint='/home/claude/dl/MobileSAM/weights/mobile_sam.pt').eval();torch.set_num_threads(2)
def clean(a):
    a=cv2.fastNlMeansDenoisingColored(a,None,6,8,5,15);g=a.astype(np.float32)/255;L=cv2.GaussianBlur(g.max(2),(0,0),60);gain=np.clip(.55/(L+.08),.8,3.);return np.clip(np.power(np.clip(g*gain[...,None],0,1),.85)*255,0,255).astype(np.uint8)
from mobile_sam import SamPredictor
_P=SamPredictor(sam)
def seeds(c,roi,n):
    g=cv2.GaussianBlur(c,(0,0),1.2);e=cv2.Canny(g,25,70);d=cv2.distanceTransform((e==0).astype(np.uint8),cv2.DIST_L2,5);d=np.minimum(d,40);pk=(d==cv2.dilate(d,np.ones((17,17))))&(d>3)
    if roi is not None: pk&=roi
    y,x=np.where(pk);o=np.argsort(-d[y,x]*(1+.01*np.random.default_rng(0).random(len(y))));y,x=y[o],x[o];K=[]
    for a,b in zip(x,y):
        if all((a-p)**2+(b-q)**2>196 for p,q in K): K.append((a,b))
        if len(K)>=n: break
    return np.array(K)
@torch.no_grad()
def masks(img,roi=None,npt=130,tile=(3,2),iou_t=.80,stab_t=.86):
    """grid of points, sorted out at small size, only the keepers enlarged"""
    H,W=img.shape[:2];nx,ny=tile;tw,th=W//nx+160,H//ny+120;out=[]
    for iy in range(ny):
        for ix in range(nx):
            x0=int(np.clip(ix*(W-tw)/(nx-1),0,W-tw));y0=int(np.clip(iy*(H-th)/(ny-1),0,H-th));_P.set_image(cv2.cvtColor(img[y0:y0+th,x0:x0+tw],4))
            pt=seeds(img[y0:y0+th,x0:x0+tw],None if roi is None else roi[y0:y0+th,x0:x0+tw],npt)
            if len(pt)<2: continue
            sc_=1024/max(th,tw);tp=torch.as_tensor(_P.transform.apply_coords(pt.astype(float),(th,tw)),dtype=torch.float)[:,None];L_=[];S_=[];cov=torch.zeros(256,256,dtype=torch.int);px_=(pt*sc_/4).astype(int).clip(0,255);left=list(range(len(pt)))
            while left:
                bt=[];
                while left and len(bt)<16:
                    q=left.pop(0)
                    if cov[px_[q,1],px_[q,0]]<2: bt.append(q)
                if not bt: break
                with torch.autocast('cpu',dtype=torch.bfloat16):
                    se,de=sam.prompt_encoder(points=(tp[bt],torch.ones(len(bt),1,dtype=torch.int)),boxes=None,masks=None);r=sam.mask_decoder(image_embeddings=_P.features,image_pe=sam.prompt_encoder.get_dense_pe(),sparse_prompt_embeddings=se,dense_prompt_embeddings=de,multimask_output=True)
                lo,io=r[0].float().flatten(0,1),r[1].float().flatten();st=(lo>1).flatten(1).sum(1)/((lo>-1).flatten(1).sum(1)+1e-6);k=(io>iou_t)&(st>stab_t);L_.append(lo[k]);S_.append(io[k])
                for m in lo[k]:
                    if (m>0).sum()<2500: cov+=(m>0).int()
            if not L_: continue
            lo=torch.cat(L_);sc=torch.cat(S_)
            if not len(lo): continue
            hh,ww=int(round(th*sc_/4)),int(round(tw*sc_/4));B=(lo[:,:hh,:ww]>0);ar=B.flatten(1).sum(1).float();o=sc.argsort(descending=True);keep=[];Bf=B.flatten(1).float()
            for q in o.tolist():
                if ar[q]<12 or ar[q]>.5*hh*ww: continue
                if keep:
                    it=Bf[keep]@Bf[q];u=ar[keep]+ar[q]-it
                    if (it/u).max()>.75: continue
                keep.append(q)
            for q in keep:
                m=torch.nn.functional.interpolate(lo[q:q+1,None,:hh,:ww],(th,tw),mode='bilinear',align_corners=False)[0,0].numpy()>0
                n_,lb,stt,_=cv2.connectedComponentsWithStats(m.astype(np.uint8))
                if n_<2: continue
                g=1+stt[1:,4].argmax();x,y,w,h,a=stt[g]
                if a<150 or (x==0 and x0>0) or (x+w>=tw and x0+tw<W) or (y==0 and y0>0) or (y+h>=th and y0+th<H): continue
                out.append(dict(x=x0+x,y=y0+y,m=lb[y:y+h,x:x+w]==g,iou=float(sc[q]),a=int(a)))
    out.sort(key=lambda o:-o['iou']);k=[]
    def iou(p,q):
        x0,y0=max(p['x'],q['x']),max(p['y'],q['y']);x1,y1=min(p['x']+p['m'].shape[1],q['x']+q['m'].shape[1]),min(p['y']+p['m'].shape[0],q['y']+q['m'].shape[0])
        if x1<=x0 or y1<=y0: return 0
        i=(p['m'][y0-p['y']:y1-p['y'],x0-p['x']:x1-p['x']]&q['m'][y0-q['y']:y1-q['y'],x0-q['x']:x1-q['x']]).sum();return i/(p['a']+q['a']-i)
    for o in out:
        if all(iou(o,q)<.75 for q in k): k.append(o)
    return k
def full(o,sh=(1200,1920)):
    z=np.zeros(sh,bool);z[o['y']:o['y']+o['m'].shape[0],o['x']:o['x']+o['m'].shape[1]]=o['m'];return z
if __name__=='__main__':
    from pose import *
    from m4 import nm
    from k2 import TR_,W
    R={};pan=[];rng=np.random.default_rng(3)
    for w in(71.8,182.5,185.1,110.2):
        t=time.time();a=cv2.imread(PH[nm(w)]);b=clean(a);I_=render(V,T,UV,np.zeros((8,8,3),np.uint8),C[nm(w)],.5)[2];roi=cv2.resize((I_>=0).astype(np.uint8),(1920,1200))>0;M=masks(b,roi);R[w]=M;q=np.array([TR_[k][W.index(w)] for k in('TL','TR','BR','BL')],np.float32);T_=cv2.fillPoly(np.zeros((1200,1920),np.uint8),[np.round(q).astype(np.int32)],1)>0
        best=max((((f:=full(o))&T_).sum()/(f|T_).sum(),o['iou']) for o in M);print('%.1f s: objects outlined %d | truck card overlap %.2f (1.00 is perfect) | %.0f s'%(w,len(M),best[0],time.time()-t),flush=True)
        v=b.copy()
        for o in sorted(M,key=lambda o:-o['a']):
            f=full(o).astype(np.uint8);col=tuple(int(x) for x in rng.integers(60,255,3));v[f>0]=(v[f>0]*.6+np.array(col)*.4).astype(np.uint8);cv2.drawContours(v,cv2.findContours(f,0,1)[0],-1,col,2)
        pan.append(v)
    pickle.dump(R,open('sam_test.pkl','wb'));cv2.imwrite('sam_test.jpg',np.vstack([np.hstack(pan[:2]),np.hstack(pan[2:])]),[1,90])
