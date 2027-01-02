import pickle,cv2,numpy as np,sys
D=pickle.load(open('sorted.pkl','rb'));O,meta=D['O'],D['meta'];COL=dict(green=(70,210,60),yellow=(0,215,255),red=(50,50,235))
def draw(n,kinds=('red','yellow','green'),fill=.28,num=True):
    v=cv2.imread('sam89/%s.jpg'%n);S=pickle.load(open('sam89/%s.pkl'%n,'rb'))['M'];T=[]
    for kd in kinds:
        L=[(o,meta[i]) for o in O if o['kind']==kd for i in o['mem'] if meta[i]['n']==n]
        for o,mt in sorted(L,key=lambda t:-t[1]['a']):
            m=S[mt['k']];f=np.zeros(v.shape[:2],np.uint8);f[m['y']:m['y']+m['m'].shape[0],m['x']:m['x']+m['m'].shape[1]]=m['m'];c=np.array(COL[kd]);v[f>0]=(v[f>0]*(1-fill)+c*fill).astype(np.uint8);cv2.drawContours(v,cv2.findContours(f,0,1)[0],-1,COL[kd],3 if kd=='green' else 2)
            if kd=='green' and num:
                d=cv2.distanceTransform(cv2.copyMakeBorder(f,1,1,1,1,0),2,5);_,r,_,(x,y)=cv2.minMaxLoc(d);T.append((x,y,o['num'],r))
    seen=set();put=[];Q=[]
    for x,y,k,r in sorted(T,key=lambda t:-t[3]):
        if k in seen: continue
        seen.add(k)
        while any(abs(x-a)<34 and abs(y-b)<24 for a,b in put): y+=25
        put.append((x,y));Q.append((x,y,k,r))
    for x,y,k,r in Q:
        s=.62 if r<22 else .9;(w,h),_=cv2.getTextSize(str(k),0,s,2);cv2.putText(v,str(k),(x-w//2,y+h//2),0,s,(0,0,0),5,16);cv2.putText(v,str(k),(x-w//2,y+h//2),0,s,(255,255,255),2,16)
    return v,[(k,x,y) for x,y,k,r in Q]
if __name__=='__main__':
    from s1_lines import tt
    for w in map(float,sys.argv[1:]):
        n=min(D['names'],key=lambda q:abs(tt(q)-w));v,k=draw(n);cv2.imwrite('d_%.0f.jpg'%w,v,[1,92]);print(w,len(k))
