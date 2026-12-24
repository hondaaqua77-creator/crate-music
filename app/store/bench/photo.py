import cv2,numpy as np,glob,subprocess,json
rng=np.random.default_rng(7)
for f in sorted(glob.glob('*.pdf')):
    k=f[:-4];subprocess.run(['pdftoppm','-r','250','-gray','-png','-singlefile',f,k+'.ras'],check=True)
    im=cv2.imread(k+'.ras.png',0);h,w=im.shape;W,H=w,h
    j=lambda:rng.uniform(.01,.03)
    src=np.float32([[0,0],[w,0],[w,h],[0,h]]);dst=np.float32([[W*j(),H*j()],[W*(1-j()),H*j()],[W*(1-j()),H*(1-j())],[W*j(),H*(1-j())]])
    M=cv2.getPerspectiveTransform(src,dst);o=cv2.warpPerspective(im,M,(W,H),flags=cv2.INTER_AREA,borderValue=120).astype(np.float32)
    yy,xx=np.mgrid[0:H,0:W];sh=.72+.28*np.clip(1-((xx/W-.35)**2+(yy/H-.3)**2),0,1)
    o=30+o*.85*sh;o=cv2.GaussianBlur(o,(0,0),1.3)+rng.normal(0,4,o.shape)
    cv2.imwrite(k+'.jpg',np.clip(o,0,255).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,85])
    json.dump(M.tolist(),open(k+'.M.json','w'))
