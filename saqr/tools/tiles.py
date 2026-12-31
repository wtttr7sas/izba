import numpy as np;from PIL import Image
r=np.random.default_rng(1);S=512
c=np.asarray(Image.open('build/fac_col.png').convert('RGB'));Image.fromarray(c).save('web/assets/fac_col.webp',quality=86,method=6)
n=np.asarray(Image.open('build/fac_nrm.png').convert('RGB'));o=np.asarray(Image.open('build/fac_orm.png').convert('RGB'))
Image.fromarray(np.stack([n[...,0],n[...,1],o[...,0]],-1)).save('web/assets/fac_nro.webp',quality=92,method=6)
Y,X=np.mgrid[0:S,0:S]/S
def nrm(h,k):
    gx=(np.roll(h,-1,1)-np.roll(h,1,1))*k;gy=(np.roll(h,-1,0)-np.roll(h,1,0))*k;l=np.sqrt(gx**2+gy**2+1);return -gx/l,-gy/l
h=np.zeros((S,S))
for i in range(170):
    f=2**r.uniform(1,5.2);a=r.normal(0,1.0);kx,ky=round(f*np.cos(a)),round(f*np.sin(a))
    if kx or ky:h+=np.sin(2*np.pi*(kx*X+ky*Y)+r.random()*6.28)/np.hypot(kx,ky)**1.15
h=h/h.std();h=h-.18*np.abs(h)
a,b=nrm(h,3.2);Image.fromarray((np.stack([a,b,np.clip(h*.3,-1,1)],-1)*127+128).astype(np.uint8)).save('web/assets/water.webp',quality=92)
def fbm(lo,hi,p,sd):
    g=np.random.default_rng(sd).normal(size=(S,S));F=np.fft.fft2(g);k=np.hypot(np.fft.fftfreq(S)[:,None],np.fft.fftfreq(S)[None])*S
    m=np.where((k>=lo)&(k<=hi),1/np.maximum(k,1)**p,0);z=np.real(np.fft.ifft2(F*m));return z/z.std()
w=fbm(1,8,1.2,3);rip=np.sin(2*np.pi*(18*Y+5*X)+w*1.6);sd=rip*.5+fbm(20,200,.6,4)*.22
a,b=nrm(sd,2.2);g=fbm(2,240,.75,5)
Image.fromarray((np.stack([a,b,np.clip(g*.33,-1,1)],-1)*127+128).astype(np.uint8)).save('web/assets/detail.webp',quality=90)
