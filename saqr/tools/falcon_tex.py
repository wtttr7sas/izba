import numpy as np,sys
from PIL import Image
from scipy import ndimage as ndi
out=sys.argv[1];S=2048;r=np.random.default_rng(2)
col=np.zeros((S,S,3));hgt=np.zeros((S,S))
C=lambda *c:np.array(c,float)
mix=lambda a,b,t:a+(b-a)*np.clip(t,0,1)[...,None]
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def nz(h,w,s):
    return ndi.zoom(r.random((max(2,h//s+2),max(2,w//s+2))),(s,s),order=1)[:h,:w]
def scal(U,V,nu,nv):
    fv=V*nv;res=None
    k=np.floor(fv);best=np.zeros_like(U);ex=np.zeros_like(U);idv=np.zeros_like(U);done=np.zeros(U.shape,bool);ly=np.zeros_like(U)
    for back in(1,0):
        kk=k-back;y=fv-kk;fu=U*nu+(kk%2)*.5;iu=np.floor(fu);x=(fu-iu-.5)*2
        lim=1.85-.75*np.abs(x)**2.2;ins=(y<lim)&~done
        if back==0:ins=~done
        best[ins]=(lim-y)[ins];ex[ins]=x[ins];ly[ins]=(y/lim)[ins];idv[ins]=(np.sin(iu*12.9898+kk*78.233)*43758.5453%1)[ins];done|=ins
    return np.clip(best,0,2),ex,ly,idv
# --- body: v=0 beak .. 1 tail, u=.5 back
h,w=768,S;V,U=np.mgrid[0:h,0:w].astype(float);V/=h;U/=w
top=1-np.abs(U-.5)*2   # 1 back, 0 belly
e,x,ly,i=scal(U,V,58,56)
back=mix(C(104,78,56)+np.zeros((h,w,3)),C(78,57,42),i);back=mix(back,C(156,116,80),ss(.42,.05,e)*(.35+.5*i));back=mix(back,C(48,35,27),ss(.16,.02,np.abs(x))*.7)
belly=C(232,218,192)+np.zeros((h,w,3));belly=mix(belly,C(248,240,222),i*.7)
drop=ss(.42,.16,np.abs(x)+np.abs(ly-.62)*.75)*ss(.22,.36,V+.1*i)*(.45+.55*ss(.0,.35,top))
belly=mix(belly,C(84,58,40),drop);belly=mix(belly,C(200,180,150),ss(.12,.0,e)*.25)
b=mix(belly,back,ss(.40,.52,top+(i-.5)*.1))
# head (v<.3): pale crown with fine streaks, cream cheek, malar stripe, dark eye line
e2,x2,l2,i2=scal(U,V,90,95)
crown=mix(C(196,164,124)+np.zeros((h,w,3)),C(104,74,50),ss(.55,.1,np.abs(x2))*.8);cheek=C(240,228,206)+np.zeros((h,w,3))
hd=mix(cheek,crown,ss(.55,.68,top))
hd=mix(hd,C(66,46,34),ss(.035,.012,np.abs(top-(.60-.0*V)))*ss(.10,.14,V)*ss(.34,.24,V)*.9)
hd=mix(hd,C(70,48,36),ss(.045,.02,np.abs(top-.40+(V-.12)*.55))*ss(.09,.13,V)*ss(.31,.22,V)*.85)
b=mix(hd,b,ss(.24,.34,V+(i2-.5)*.05))
col[:h]=b;hgt[:h]=np.clip(e,0,.5)*1.0+ss(.1,0,np.abs(x))*.12+.12*np.sin((x*14+ly*30))*.3
# --- wing airfoil top / under : v=0 leading edge, u span
for k in(0,1):
    V,U=np.mgrid[0:512,0:1024].astype(float);V/=512;U/=1024
    e,x,ly,i=scal(U,V,30,9)
    if k==0:
        c=mix(C(100,74,53)+np.zeros((512,1024,3)),C(74,54,40),i);c=mix(c,C(186,142,98),ss(.36,.05,e));c=mix(c,C(46,34,26),ss(.13,.02,np.abs(x))*.75)
        c=mix(c,C(150,116,84),ss(.10,0,V)*.6)
    else:
        c=C(236,224,200)+np.zeros((512,1024,3));c=mix(c,C(92,64,46),ss(.45,.18,np.abs(x)+np.abs(ly-.65)*.7)*(.35+.65*i));c=mix(c,C(206,188,158),ss(.12,0,e)*.6)
    y0=768;x0=1024*k;col[y0:y0+512,x0:x0+1024]=c;hgt[y0:y0+512,x0:x0+1024]=np.clip(e,0,.5)+ss(.1,0,np.abs(x))*.12
# --- feather atlas: v=0 quill .. 1 tip ; prim top/under, sec top/under, covert top/under, tail top/under
def fea(base,bar,edge,tip,nb,barw,under):
    V,U=np.mgrid[0:768,0:256].astype(float);V/=768;U/=256;x=(U-.5)*2
    n=nz(768,256,24)
    c=np.zeros((768,256,3))+base;c=mix(c,np.array(base)*.78,n)
    vv=V*nb+np.abs(x)*.55*(1 if x is None else 1)
    band=ss(barw,barw*.6,np.abs((vv%1)-.5))*ss(.10,.3,np.abs(x))*ss(1.0,.72,np.abs(x) if not under else np.abs(x)*.9)*ss(1.0,.85,V)
    c=mix(c,C(*bar),band*.9);c=mix(c,C(*edge),ss(.86,.99,np.abs(x))*.9);c=mix(c,C(*tip),ss(.955,.985,V+np.abs(x)**2*.02))
    c=mix(c,C(44,32,25) if not under else C(214,200,176),ss(.045,.02,np.abs(x)))
    barb=np.sin((V*190+np.abs(x)*34)*np.pi*1.0)
    c*=(1+.055*barb+.05*(n-.5))[...,None]
    hh=(1-np.abs(x))*.5+ss(.07,.0,np.abs(x))*.5+.05*barb
    return c,hh
sp=[((70,53,42),(128,96,68),(150,116,84),(168,136,104),9,.20,0),((198,186,166),(118,96,78),(150,128,104),(110,88,70),9,.22,1),
((86,65,49),(142,106,74),(184,144,104),(206,172,132),7,.18,0),((222,210,186),(128,102,80),(190,172,146),(160,134,106),7,.2,1),
((94,70,51),(94,70,51),(190,146,102),(200,158,114),3,.01,0),((232,220,196),(104,76,56),(210,194,166),(220,204,178),3,.3,1),
((112,84,60),(206,176,136),(182,144,106),(232,212,180),9,.17,0),((226,212,186),(156,126,98),(200,180,150),(240,226,200),9,.18,1)]
for k,s in enumerate(sp):
    c,hh=fea(*s);col[1280:2048,k*256:k*256+256]=c;hgt[1280:2048,k*256:k*256+256]=hh
# beak/skin swatches live in vertex colours
hgt=ndi.gaussian_filter(hgt,.8);gx=ndi.sobel(hgt,1);gy=ndi.sobel(hgt,0);n=np.stack([-gx*1.1,gy*1.1,np.ones_like(gx)],-1);n/=np.linalg.norm(n,axis=-1,keepdims=True)
Image.fromarray(np.clip(col,0,255).astype(np.uint8)).save(out+'/fcol.png');Image.fromarray(((n*.5+.5)*255).astype(np.uint8)).resize((1024,1024),Image.LANCZOS).save(out+'/fnrm.png')
# palm frond (alpha)
W,Hh=512,128;im=np.zeros((Hh,W,4));Y,X=np.mgrid[0:Hh,0:W].astype(float);u=X/W;v=(Y/Hh-.5)*2
wid=np.sin(np.clip(u*1.02+.06,0,1)*np.pi)**.55
ph=(u*46-np.abs(v)*5.0);leaf=np.abs((ph%1)-.5)*2;a=(leaf<.78-.45*np.abs(v)/np.maximum(wid,.01))&(np.abs(v)<wid*(.86+.12*np.sin(np.floor(ph)*7)))
a|=np.abs(v)<.05*(1-u*.6)
g=mix(C(70,92,44)+np.zeros((Hh,W,3)),C(122,140,72),np.abs(v)*.8+.2*np.sin(np.floor(ph)*3.1));g=mix(g,C(150,132,78),(np.abs(v)<.06)*1.);im[...,:3]=g;im[...,3]=a*255
Image.fromarray(im.astype(np.uint8)).save(out+'/frond.png')
