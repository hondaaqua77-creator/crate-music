import json,glob,numpy as np,cv2,sys
def ev(k,ext):
    T=json.load(open(k+'.truth.json'));D=json.load(open(f'{k}.{ext}.det.json'));P=np.float32([[h['x'],h['y']] for h in T['h']]);hol=['E0A4' not in h['g'] for h in T['h']]
    if ext=='jpg':
        M=np.array(json.load(open(k+'.M.json')));s=250/72;Q=cv2.perspectiveTransform((P*s)[None].astype(np.float32),M)[0];im=cv2.imread(k+'.jpg',0);
        if D.get('wp'):
            A,B=D['wp'];h,w=im.shape;u=Q[:,0]-w/2;Q[:,1]=(Q[:,1]-(A-.5*B)*u)/(1+B*u/h)
        P=Q*np.float32([595.28/im.shape[1],841.61/im.shape[0]])
    H=[(h['x'],h['y']) for h in D['h']];used=set();miss=0;tw=0
    best=None
    for i,p in enumerate(P):
        c=[(np.hypot(p[0]-a,(p[1]-b)),j) for j,(a,b) in enumerate(H) if j not in used]
        if c and min(c)[0]<2.3:
            j=min(c)[1];used.add(j);tw+=(D['h'][j]['t'] in('h','w'))!=hol[i]
        else:miss+=1
    return len(P),len(P)-miss,len(H)-len(used),tw
tot={}
for f in sorted(glob.glob('*.truth.json'),key=lambda s:int(''.join(c for c in s.split('_')[0] if c.isdigit())) if '_' in s else 9):
    k=f[:-11];r=[k]
    for e in('pdf','jpg'):
        n,ok,ex,tw=ev(k,e);t=tot.setdefault(e,[0,0,0,0]);
        for i,v in enumerate((n,ok,ex,tw)):t[i]+=v
        r.append(f'{e}: {ok}/{n}={ok/n:.0%} 余計{ex} 白黒違い{tw}')
    print(' | '.join(r))
print(tot,{e:t[1]/t[0] for e,t in tot.items()})
