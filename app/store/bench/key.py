import json,glob,os
T={'01':-1,'02':1,'03':-3,'04':2,'05':-1,'06':1,'07':0,'08':1,'09':2,'10':-2};ok=n=0
for f in sorted(glob.glob('*.jpg.det.json')+glob.glob('*.pdf.det.json')):
    d=json.load(open(f));k=d.get('km') or [];t=T[f[:2]];g=bool(k) and k[0]==t;ok+=g;n+=1
    if not g or any(x!=t for x in k):print(f[:-9],'truth',t,'got',k,d.get('ks'))
print('first-key ok',ok,'/',n)
