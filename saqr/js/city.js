import * as THREE from 'three';
import {U,CX,CZ,HS} from './env.js';
const T=[[6,1,9,11,0,1,0,1],[1,1,9,2,0,1,11,1],[9,9,1,9,9,9,1,9],[9,1,9,9,9,1,9,9],[8,10,8,8,10,8,11,8],[8,8,8,11,8,8,8,8],[0,0,0,0,0,0,0,0],[0,0,0,0,0,0,0,0],[4,4,5,4,5,4,4,5],[7,2,7,2,3,7,2,11],[4,7,7,4,7,7,4,7],[7,7,7,7,7,7,7,7],[4,5,1,5,0,4,11,6],[2,3,2,11,3,2,2,0],[0,8,0,8,0,8,0,8],[0,8,0,8,0,8,0,8],[2,2,0,2,6,2,2,1],[2,2,2,2,11,2,2,2],[0,0,0,0,0,0,0,0],[0,0,0,0,0,0,0,0]].flat();
async function layers(url,srgb,an){const im=await createImageBitmap(await(await fetch(url)).blob(),{colorSpaceConversion:'none'}),c=document.createElement('canvas');c.width=512;c.height=512*12;const x=c.getContext('2d',{willReadFrequently:true});x.drawImage(im,0,0);
 const t=new THREE.DataArrayTexture(new Uint8Array(x.getImageData(0,0,512,512*12).data.buffer),512,512,12);t.format=THREE.RGBAFormat;t.minFilter=THREE.LinearMipmapLinearFilter;t.magFilter=THREE.LinearFilter;t.generateMipmaps=true;t.anisotropy=an;if(srgb)t.colorSpace=THREE.SRGBColorSpace;t.needsUpdate=true;return t}
export async function materials(an){const[col,nro]=await Promise.all([layers('assets/fac_col.webp',1,an),layers('assets/fac_nro.webp',0,an)]);
 const b=new THREE.MeshStandardMaterial({vertexColors:true,side:THREE.DoubleSide,roughness:.9});
 b.onBeforeCompile=s=>{Object.assign(s.uniforms,U,{tF:{value:col},tN:{value:nro}});
  s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nattribute vec4 aF;varying vec4 vF;varying vec3 vWP,vWN;').replace('#include <begin_vertex>','#include <begin_vertex>\nvF=aF;vWP=(modelMatrix*vec4(position,1.)).xyz;vWN=normal.xyz;');
  s.fragmentShader=s.fragmentShader.replace('#include <common>',`#include <common>
   precision highp sampler2DArray;uniform sampler2DArray tF,tN;uniform sampler2D uDet;uniform float uNight;varying vec4 vF;varying vec3 vWP,vWN;const int TB[160]=int[160](${T.join(',')});
   float h1(float a){return fract(sin(a*12.9898)*43758.5453);}vec3 fN;float fR;vec3 fE;float fAO;float gls;`)
  .replace('#include <color_fragment>',`fN=vec3(0.,0.,1.);fR=.9;fE=vec3(0.);fAO=1.;gls=0.;int ty=int(vF.z+.5);vec3 tint=vColor.rgb;vec3 dtx=texture(uDet,(abs(vWN.y)>.5?vWP.xz:vec2(vWP.x+vWP.z,vWP.y))*.09).xyz;float grime=texture(uDet,(abs(vWN.y)>.5?vWP.xz:vec2(vWP.x+vWP.z,vWP.y*.35))*.013).b;
   if(ty>=20){float cr=1.;if(ty==21){float q=fract((vWP.x+vWP.z)*1.4);cr=.86+.14*smoothstep(0.,.25,q)*smoothstep(1.,.75,q);fR=.45;}else fR=.93;diffuseColor.rgb=tint*(.74+.36*grime)*(.88+.24*dtx.b)*cr;fN=normalize(vec3((dtx.xy-.5)*.25,1.));}
   else{bool pl=ty==9||!gl_FrontFacing;float bay=floor(vF.x),fl=floor(vF.y),wq=floor(vF.w*100.+.5),sb=floor((wq+.5)*.01),sd=mod(wq*.0137,17.)+mod(wq,97.)*.31;vec2 f=vec2(fract(vF.x),fract(vF.y));vec2 gx=dFdx(vF.xy),gy=dFdy(vF.xy);int L=0;float r=h1(bay+sd),rb=h1(sb*.71);
     if(!pl&&fl>=0.){int k=int((ty==4||ty==5?mix(rb,r,step(fl,.5)):fract(r*.7+rb*3.))*7.99);L=TB[ty*16+(fl>.5?8:0)+k];if(L==6&&bay>0.5)L=ty==0?1:5;if(ty==0&&fl<.5&&bay<.5&&r>.35)L=6;}
     vec3 uv=vec3(f.x,1.-f.y,float(L));vec3 g=textureGrad(tF,uv,gx,gy).rgb;vec4 n=textureGrad(tN,uv,gx,gy);
     if(L==4||L==5||L==10){float mx=max(g.r,max(g.g,g.b)),mn=min(g.r,min(g.g,g.b));if(mx-mn>.12){float q=h1(r*7.+bay);g=q<.25?g:q<.5?g.gbr:q<.75?g.brg:vec3(mx*.8,mx*.62,mn);}}
     fR=n.b;gls=step(n.b,.19)*step(.001,fl+1.);fN=normalize(vec3((n.xy*2.-1.)*vec2(1.,1.),max(n.b>2.?1.:sqrt(max(0.,1.-dot(n.xy*2.-1.,n.xy*2.-1.))),.05)));if(pl){fN=vec3(0.,0.,1.);fR=.9;gls=0.;}
     vec3 cc=g*mix(tint*1.12,vec3(1.),gls);cc*=mix(1.,.80+.36*grime,1.-gls)*(.93+.14*dtx.b);
     float yy=vF.y*3.5;fAO=mix(.58,1.,smoothstep(-.3,3.2,yy));if(!gl_FrontFacing)fAO=.72;
     if(gls>.5){float rr=h1(bay*3.1+fl*7.7+sd);cc=mix(vec3(.035,.05,.06),cc*.5,.5);cc=mix(cc,vec3(.30,.26,.20),step(.72,rr)*.45);float on=step(ty==5?.45:.60,fract(rr*5.7))*step(.02,uNight);if(L==4)on=step(.02,uNight);fE=mix(vec3(1.,.62,.30),vec3(.75,.88,1.),step(.78,fract(rr*9.1)))*on*uNight*(L==4?1.5:1.05)*(.6+.6*fract(rr*3.3));}
     if((L==4||L==5)&&f.y>.74&&!pl)fE+=g*uNight*1.1*step(.4,r);
     diffuseColor.rgb=cc;}
   diffuseColor.rgb*=fAO;`)
  .replace('#include <roughnessmap_fragment>','float roughnessFactor=clamp(fR,.05,1.);')
  .replace('#include <metalnessmap_fragment>','float metalnessFactor=gls*.35;')
  .replace('#include <normal_fragment_maps>',`{vec3 wn=normalize(vWN)*(gl_FrontFacing?1.:-1.);vec3 tt=abs(wn.y)>.5?vec3(1.,0.,0.):normalize(cross(vec3(0.,1.,0.),wn));vec3 bb=abs(wn.y)>.5?vec3(0.,0.,-1.):vec3(0.,1.,0.);normal=normalize((viewMatrix*vec4(tt*fN.x+bb*fN.y+wn*fN.z,0.)).xyz);}`)
  .replace('#include <emissivemap_fragment>','totalEmissiveRadiance+=fE;')
  .replace('#include <aomap_fragment>','reflectedLight.indirectDiffuse*=fAO;reflectedLight.indirectSpecular*=mix(fAO*.6,1.5,gls);')};
 const r=new THREE.MeshStandardMaterial({vertexColors:true,polygonOffset:true,polygonOffsetFactor:-1,polygonOffsetUnits:-4});
 r.onBeforeCompile=s=>{Object.assign(s.uniforms,U);
  s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nattribute vec4 aF;varying vec4 vF;varying vec3 vWP;').replace('#include <begin_vertex>','#include <begin_vertex>\nvF=aF;vWP=(modelMatrix*vec4(position,1.)).xyz;');
  s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nuniform sampler2D uDet;uniform float uNight;uniform vec3 uCam;varying vec4 vF;varying vec3 vWP;float rR;vec3 rE;float st(float a,float w,float x){float f=fwidth(x);return 1.-smoothstep(w,w+f+.02,abs(x-a));}')
  .replace('#include <color_fragment>',`float W=vColor.r*40.,hw=W*.5,x=vF.x*vF.w,ax=abs(x),s=vF.y;int c=int(vF.z+.5);float d=distance(vWP,uCam);vec3 a=texture(uDet,vWP.xz*.23).xyz;float b=texture(uDet,vWP.xz*.017).b;float ef=smoothstep(.5,.75,vColor.g);rR=.92;rE=vec3(0.);vec3 col;
   if(c==5){col=vec3(.24,.20,.16)*(.6+.8*a.b);col=mix(col,vec3(.13,.09,.06),step(.62,fract(s/.65))*step(ax,1.3)*smoothstep(160.,50.,d));float rl=st(.72,.05,ax);col=mix(col,vec3(.55,.5,.45),rl);rR=mix(.9,.3,rl);}
   else{col=vec3(.085,.081,.076)*(.72+.56*a.b)*(.75+.5*b);col=mix(col,col*1.35,st(hw*.5,.5,ax)*.4);if(c==4)col=vec3(.15,.14,.125)*(.7+.6*a.b);
    float ln=max(1.,floor(W/3.6+.5)),lw=W/ln,px=(x+hw)/lw,e=abs(fract(px+.5)-.5)*lw;float in_=step(.5,px)*step(px,ln-.5);float da=step(.5,fract(s/9.));float mk=0.;if(c<=2){mk=(1.-smoothstep(.07,.10+fwidth(x),e))*in_*da;mk=max(mk,st(hw-.35,.07,ax));}else if(c==3&&W>8.)mk=(1.-smoothstep(.05,.08+fwidth(x),abs(x)))*step(.6,fract(s/7.));
    col=mix(col,vec3(.62,.62,.58),mk*ef*(.55+.5*a.b)*smoothstep(900.,250.,d));
    if(ax>hw){float t=ax-hw;if(c<=3){vec2 q=fract(vWP.xz*2.6);float g=smoothstep(.0,.07,q.x)*smoothstep(0.,.07,q.y);col=mix(vec3(.34,.28,.22),vec3(.40,.35,.29),step(.5,fract(floor(vWP.x*2.6)*.5+floor(vWP.z*2.6)*.5)))*(.75+.4*a.b)*mix(.7,1.,mix(1.,g,smoothstep(90.,20.,d)));if(t<.32)col=mix(vec3(.62,.60,.55),mix(vec3(.05),vec3(.72,.50,.06),step(.5,fract(s/2.))),c<=2?.9*ef:.0)*(.8+.3*a.b);}else col=vec3(.42,.34,.24)*(.7+.6*a.b);}
    if(uNight>.02&&c<=3){float pr=c==3?46.:34.;float q=(fract((s-(c==3?14.:18.))/pr+.5)-.5)*pr;rE=vec3(1.,.58,.25)*exp(-(q*q)/(c==3?90.:150.)-ax*ax*.004)*uNight*(col+.03)*(c==3?1.3:2.6);}}
   diffuseColor.rgb=col;`)
  .replace('#include <roughnessmap_fragment>','float roughnessFactor=rR;').replace('#include <aomap_fragment>','reflectedLight.indirectDiffuse=mix(vec3(dot(reflectedLight.indirectDiffuse,vec3(.3,.59,.11))),reflectedLight.indirectDiffuse,.25)*vec3(1.05,1.,.95);reflectedLight.indirectSpecular*=.3;').replace('#include <emissivemap_fragment>','totalEmissiveRadiance+=rE;')};
 return{b,r}}
function idx(buf){const h=new Int32Array(buf,0,1),n=h[0],a=new Int32Array(buf,4,n*4);return{n,a,d:new Int16Array(buf,4+n*16)}}
export class City{
 constructor(scene,mats,bin,q){this.scene=scene;this.m=mats;this.tiles=new Map();this.busy=0;this.id=0;this.cb=new Map();this.q=q;this.big=new Map();this.bk=new Map();
  this.w=[0,1].map(()=>{const w=new Worker('js/citywork.js');w.postMessage({B:bin.b.slice(0),R:bin.r.slice(0)});w.onmessage=e=>{this.busy--;const f=this.cb.get(e.data.id);this.cb.delete(e.data.id);f(e.data.g)};return w});
  // collision index
  const{n,a,d}=idx(bin.b);this.bd=d;this.cell=new Map();
  for(let i=0;i<n;i++){const ix=a[i*4],iz=a[i*4+1],x0=CX-HS+(ix+.5)*1000,z0=CZ-HS+(iz+.5)*1000,L=[];let o=a[i*4+3];for(let k=0;k<a[i*4+2];k++){const w=d[o]&65535,m=w>>4,h=(d[o+1]&65535)/10,s=o+2;o+=2;let x1=1e9,x2=-1e9,z1=1e9,z2=-1e9;for(let j=0;j<m;j++){const x=d[o++]/10,z=d[o++]/10;x1=Math.min(x1,x);x2=Math.max(x2,x);z1=Math.min(z1,z);z2=Math.max(z2,z)}L.push({x1:x1+x0,x2:x2+x0,z1:z1+z0,z2:z2+z0,h,s,m,x0,z0,t:w&15})}this.cell.set(ix+iz*100,L)}
  this.lampG=new THREE.BufferGeometry();}
 // 100 m buckets of footprints for walking and driving into walls
 bucket(kx,kz){const k=kx+kz*1000;let b=this.bk.get(k);if(b)return b;b=[];const x0=kx*100+CX-HS,z0=kz*100+CZ-HS,ix=Math.floor(kx/10),iz=Math.floor(kz/10),d=this.bd;for(let a=-1;a<2;a++)for(let c=-1;c<2;c++){const L=this.cell.get(ix+a+(iz+c)*100);if(L)for(const q of L)if(q.t!==7&&q.t!==3&&q.x2>x0-3&&q.x1<x0+103&&q.z2>z0-3&&q.z1<z0+103){if(!q.p){q.p=[];for(let i=0;i<q.m;i++)q.p.push(d[q.s+i*2]/10+q.x0,d[q.s+i*2+1]/10+q.z0)}b.push(q)}}for(const q of this.extra||[])if(q.x2>x0-3&&q.x1<x0+103&&q.z2>z0-3&&q.z1<z0+103)b.push(q);this.bk.set(k,b);if(this.bk.size>900)this.bk.delete(this.bk.keys().next().value);return b}
 solid(p,h){let x1=1e9,x2=-1e9,z1=1e9,z2=-1e9;for(let i=0;i<p.length;i+=2){x1=Math.min(x1,p[i]);x2=Math.max(x2,p[i]);z1=Math.min(z1,p[i+1]);z2=Math.max(z2,p[i+1])}(this.extra||=[]).push({x1,x2,z1,z2,h,p,t:9})}
 // circle against footprints: returns [x,z,nx,nz] when it had to move
 push(x,z,r,y=0){let hit=null;for(let it=0;it<2;it++){let m=null;for(const q of this.bucket(Math.floor((x-CX+HS)/100),Math.floor((z-CZ+HS)/100))){if(q.h<y||x<q.x1-r||x>q.x2+r||z<q.z1-r||z>q.z2+r)continue;const p=q.p,n=p.length;let bd=1e9,bx=0,bz=0,ins=false;for(let i=0,j=n-2;i<n;j=i,i+=2){const ax=p[j],az=p[j+1],cx=p[i],cz=p[i+1],dx=cx-ax,dz=cz-az,t=Math.max(0,Math.min(1,((x-ax)*dx+(z-az)*dz)/(dx*dx+dz*dz||1))),ex=ax+dx*t,ez=az+dz*t,d=(ex-x)**2+(ez-z)**2;if(d<bd){bd=d;bx=ex;bz=ez}if((cz>z)!==(az>z)&&x<(ax-cx)*(z-cz)/(az-cz)+cx)ins=!ins}
   bd=Math.sqrt(bd);if(ins||bd<r){let nx=(x-bx)/(bd||1),nz=(z-bz)/(bd||1);if(ins){nx=-nx;nz=-nz}m=[bx+nx*(r+.01),bz+nz*(r+.01),nx,nz];x=m[0];z=m[1]}}if(!m)break;hit=m}return hit&&[x,z,hit[2],hit[3]]}
 roofAt(x,z,r=0){const ix=Math.floor((x-CX+HS)/1000),iz=Math.floor((z-CZ+HS)/1000);let best=null;for(let a=-1;a<2;a++)for(let b=-1;b<2;b++){const L=this.cell.get(ix+a+(iz+b)*100);if(!L)continue;if((a||b)){const cx=(ix+a+.5)*1000+CX-HS,cz=(iz+b+.5)*1000+CZ-HS;if(Math.abs(x-cx)>620||Math.abs(z-cz)>620)continue}
   for(const q of L)if(x>q.x1-r&&x<q.x2+r&&z>q.z1-r&&z<q.z2+r&&(!best||q.h>best.h)&&q.t!==7){let c=false;const d=this.bd;for(let i=0,j=q.m-1;i<q.m;j=i++){const xi=d[q.s+i*2]/10+q.x0,zi=d[q.s+i*2+1]/10+q.z0,xj=d[q.s+j*2]/10+q.x0,zj=d[q.s+j*2+1]/10+q.z0;if((zi>z)!==(zj>z)&&x<(xj-xi)*(z-zi)/(zj-zi)+xi)c=!c}if(c)best=q}}return best}
 ask(o,f){const id=++this.id;this.busy++;this.cb.set(id,f);this.w[id&1].postMessage({id,...o})}
 mesh(g,mat,x,z){const b=new THREE.BufferGeometry();b.setAttribute('position',new THREE.BufferAttribute(g.p,3));b.setAttribute('normal',new THREE.BufferAttribute(g.n,4,true));b.setAttribute('color',new THREE.BufferAttribute(g.c,4,true));b.setAttribute('aF',new THREE.BufferAttribute(g.f,4));b.setIndex(new THREE.BufferAttribute(g.i,1));b.computeBoundingSphere();const m=new THREE.Mesh(b,mat);m.position.set(x,0,z);m.matrixAutoUpdate=false;m.updateMatrix();m.receiveShadow=true;this.scene.add(m);return m}
 drop(k,t){if(t.m){this.scene.remove(t.m);t.m.geometry.dispose()}this.tiles.delete(k);if(t.r)this.big.delete(k)}
 update(p,f){const q=this.q,want=[];const S=500,tx=Math.floor((p.x-CX+HS)/S),tz=Math.floor((p.z-CZ+HS)/S),R=Math.ceil(q.far/S);
  for(let a=-R;a<=R;a++)for(let b=-R;b<=R;b++){const x=tx+a,z=tz+b;if(x<0||z<0||x>79||z>79)continue;const cx=CX-HS+(x+.5)*S,cz=CZ-HS+(z+.5)*S,dx=cx-p.x,dz=cz-p.z,d=Math.hypot(dx,dz);if(d>q.far)continue;const k='b'+x+','+z,t=this.tiles.get(k),lod=d<q.near?0:(t&&t.lod===0&&d<q.near+250?0:1);
   if((!t||t.lod!==lod)&&!(t&&t.w))want.push([d*(dx*f.x+dz*f.z>-300?1:2.5)+(t?250:0),k,'b',x,z,lod,cx,cz])}
  const rx=Math.floor((p.x-CX+HS)/1000),rz=Math.floor((p.z-CZ+HS)/1000),Q=Math.ceil(q.road/1000);for(let a=-Q;a<=Q;a++)for(let b=-Q;b<=Q;b++){const x=rx+a,z=rz+b;if(x<0||z<0||x>39||z>39)continue;const cx=CX-HS+(x+.5)*1000,cz=CZ-HS+(z+.5)*1000,d=Math.hypot(cx-p.x,cz-p.z);if(d>q.road+500)continue;const k='r'+x+','+z;if(!this.tiles.has(k))want.push([d-300,k,'r',x,z,0,cx,cz])}
  want.sort((a,b)=>a[0]-b[0]);
  for(const[,k,kind,x,z,lod,cx,cz]of want){if(this.busy>=6)break;const o=this.tiles.get(k)||{lod:-1};o.w=1;this.tiles.set(k,o);this.ask({kind,x,z,lod},g=>{if(this.tiles.get(k)!==o)return;o.w=0;o.lod=lod;o.x=cx;o.z=cz;o.r=kind==='r';const old=o.m;o.m=g?this.mesh(g,kind==='r'?this.m.r:this.m.b,cx,cz):null;if(o.m&&kind==='b')o.m.castShadow=lod===0;if(old){this.scene.remove(old);old.geometry.dispose()}if(g&&g.big){this.big.set(k,g);this.lampDirty=1}})}
  for(const[k,t]of this.tiles)if(t.x!==undefined&&!t.w&&Math.hypot(t.x-p.x,t.z-p.z)>(t.r?q.road+1200:q.far+700)){this.drop(k,t);if(t.r)this.lampDirty=1}
  this.pending=want.length+this.busy}
}
