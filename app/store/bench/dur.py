import json,glob,numpy as np,cv2,collections
KN={'E262':'sh','E260':'fl','E261':'na'}
def run(ext,D0='.'):
    R=collections.Counter();bad=[]
    for f in sorted(glob.glob(D0+'/*.truth.json')):
        k=f[:-11];T=json.load(open(f))
        try:D=json.load(open(f'{k}.{ext}.det.json'))
        except:continue
        def mp(A):
            P=np.float32([[h['x'],h['y']] for h in A]).reshape(-1,2)
            if ext=='pdf' or not len(P):return P
            M=np.array(json.load(open(k+'.M.json')));Q=cv2.perspectiveTransform((P*250/72)[None].astype(np.float32),M)[0];im=cv2.imread(k+'.jpg',0);h,w=im.shape
            if D.get('wp'):A_,B=D['wp'];u=Q[:,0]-w/2;Q[:,1]=(Q[:,1]-(A_-.5*B)*u)/(1+B*u/h)
            return Q*np.float32([595.28/w,841.61/h])
        P=mp(T['h']);A=mp(T['acc']);H=D['h'];m={}
        for i,p in enumerate(P):
            c=[(np.hypot(p[0]-h['x'],p[1]-h['y']),j) for j,h in enumerate(H) if j not in m.values()]
            if c and min(c)[0]<2.3:m[i]=min(c)[1]
        # 臨時記号→すぐ右の同じ高さの音符
        ta={}
        for a,q in zip(T['acc'],A):
            c=[(p[0]-q[0],i) for i,p in enumerate(P) if 0<p[0]-q[0]<16 and abs(p[1]-q[1]-(1.5 if 'E260' in a['g'] else 0))<2]
            if c:ta[min(c)[1]]=next((v for kk,v in KN.items() if kk in a['g']),'?')
        for i,j in m.items():
            t=T['h'][i];h=H[j];tr='beam' if t['b'] else 'flag' if t['f'] else 'plain';de='beam' if h['bm'] else 'flag' if h['t'] in('8','16') else 'plain'
            R[tr,'n']+=1;R[tr,'ok']+=tr==de
            if tr!=de:bad.append((k.split('/')[-1],tr,'→',de,round(h['x']),round(h['y'])))
            if i in ta:
                R['acc','n']+=1;R['acc','ok']+=h.get('acc')==ta[i]
                if h.get('acc')!=ta[i]:bad.append((k.split('/')[-1],'acc',ta[i],'→',h.get('acc'),{a:round(b,2) for a,b in (h.get('av') or {}).items()},round(h['x']),round(h['y'])))
            elif h.get('acc'):R['falseacc','n']+=1;bad.append((k.split('/')[-1],'falseacc',h.get('acc'),{a:round(b,2) for a,b in (h.get('av') or {}).items()},round(h['x']),round(h['y'])))
        R['acc','all']+=len(T['acc'])
    print(D0,ext,{f'{a}':f"{R[a,'ok']}/{R[a,'n']}" for a in('plain','beam','flag','acc')},'accAll',R['acc','all'],'falseacc',R['falseacc','n']);return bad
import sys
for e,d in(('pdf','ac'),('jpg','ac'),('pdf','.'),('jpg','.'),('jpg','hold/s11'),('jpg','hold/s12')):
    for b in run(e,d)[:60]:print('  ',*b)
