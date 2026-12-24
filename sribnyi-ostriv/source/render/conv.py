import cv2,numpy as np
def grade(i,c=1.10,s=1.06,vg=0):
    f=i.astype(np.float32)/255;f=np.clip((f-.5)*c+.485,0,1);h=cv2.cvtColor(f,cv2.COLOR_BGR2HSV);h[...,1]=np.clip(h[...,1]*s,0,1);f=cv2.cvtColor(h,cv2.COLOR_HSV2BGR)
    if vg:
        H,W=f.shape[:2];y,x=np.mgrid[0:H,0:W].astype(np.float32);r=((x/W-.5)**2+(y/H-.5)**2);f*=(1-vg*r)[...,None]
    return (np.clip(f,0,1)*255+.5).astype('uint8')
for n in('aladdin','krykhitko','dulska','obman','ekzamen','kaidash'):cv2.imwrite(f'../site/img/{n}.webp',grade(cv2.imread(f'{n}_900.png'),1.14,1.06,.55),[cv2.IMWRITE_WEBP_QUALITY,84])
cv2.imwrite('../site/img/hero.webp',cv2.resize(grade(cv2.imread('hero_1920.png'),1.08,1.05),(1760,1100),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_WEBP_QUALITY,86])
