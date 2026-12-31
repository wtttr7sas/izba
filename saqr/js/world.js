// Palms, mosques, port, dhows, cars, lamps, pigeons
import * as THREE from 'three';
import {U,CX,CZ,HS} from './env.js';
const M4=new THREE.Matrix4(),Q=new THREE.Quaternion(),P3=new THREE.Vector3(),S3=new THREE.Vector3(),UP=new THREE.Vector3(0,1,0);
const put=(o,i,x,y,z,a,s,sy=s)=>{o.setMatrixAt(i,M4.compose(P3.set(x,y,z),Q.setFromAxisAngle(UP,a),S3.set(s,sy,s)))};
export const sss=(m,k,mask='1.')=>{m.onBeforeCompile=s=>{Object.assign(s.uniforms,{uSun:U.uSun,uSunC:U.uSunC,uT:U.uT,uNight:U.uNight});s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nuniform vec3 uSun,uSunC;uniform float uNight;').replace('#include <lights_fragment_end>',`#include <lights_fragment_end>
 {vec3 L=normalize((viewMatrix*vec4(uSun,0.)).xyz);float b=max(dot(-normal,L),0.)*.8+.2*pow(max(dot(-normalize(vViewPosition),L),0.),6.);reflectedLight.directDiffuse+=diffuseColor.rgb*uSunC*b*float(${k})*(${mask})*(1.-.9*step(.9,uNight))+diffuseColor.rgb*vec3(.10,.12,.18)*step(.9,uNight);}`)};return m};
export class World{
 constructor(scene,props,bin,extra,sdf,r,q){Object.assign(this,{scene,sdf,q,t:0});const G=n=>props.getObjectByName(n),vc=new THREE.MeshStandardMaterial({vertexColors:true,roughness:.7,side:THREE.DoubleSide});this.vc=vc;
  const I=(g,m,n,sh=1)=>{const o=new THREE.InstancedMesh(g,m,n);o.count=0;o.frustumCulled=false;o.castShadow=!!sh;o.receiveShadow=true;scene.add(o);return o};
  // palms
  const pm=[];G('palm').traverse(o=>o.isMesh&&pm.push(o));const fr=pm.find(o=>o.material.map),tr=pm.find(o=>!o.material.map);const tex=fr.material.map;tex.anisotropy=4;
  const fm=sss(new THREE.MeshStandardMaterial({map:tex,alphaTest:.42,side:THREE.DoubleSide,roughness:.62}),.75);const N=q.palms;
  this.pa=[I(fr.geometry,fm,N),I(tr.geometry,vc,N)];
  // palm impostor rendered once from the Blender model
  const rt=new THREE.WebGLRenderTarget(256,256,{generateMipmaps:true,minFilter:THREE.LinearMipmapLinearFilter}),s=new THREE.Scene(),c=new THREE.OrthographicCamera(-5.5,5.5,12,-.2,.1,50);c.position.set(0,0,20);
  s.add(new THREE.Mesh(fr.geometry,new THREE.MeshBasicMaterial({map:tex,alphaTest:.3,side:THREE.DoubleSide})),new THREE.Mesh(tr.geometry,new THREE.MeshBasicMaterial({vertexColors:true})));r.setClearColor(0x3d4f24,0);r.setRenderTarget(rt);r.clear();r.render(s,c);r.setRenderTarget(null);
  const g=new THREE.BufferGeometry(),v=[],uv=[],nn=[];for(const a of[0,1.05,2.1]){const x=Math.cos(a)*5.5,z=Math.sin(a)*5.5;v.push(-x,-.2,-z,x,-.2,z,x,12,z,-x,-.2,-z,x,12,z,-x,12,-z);uv.push(0,0,1,0,1,1,0,0,1,1,0,1);for(let i=0;i<6;i++)nn.push(0,1,0)}
  g.setAttribute('position',new THREE.Float32BufferAttribute(v,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(uv,2));g.setAttribute('normal',new THREE.Float32BufferAttribute(nn,3));
  this.pf=I(g,(m=>{m.color.setRGB(1.5,1.5,1.4);m.onBeforeCompile=s=>{s.uniforms.uSun=U.uSun;s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nuniform vec3 uSun;').replace('#include <normal_fragment_begin>','vec3 normal=normalize((viewMatrix*vec4(uSun*.7+vec3(0.,.7,0.),0.)).xyz);vec3 nonPerturbedNormal=normal;')};return m})(new THREE.MeshLambertMaterial({map:rt.texture,alphaTest:.35,side:THREE.DoubleSide})),q.palmFar,0);
  const h=new Int32Array(bin.p,0,1)[0],ix=new Int32Array(bin.p,4,h*4),d=new Int16Array(bin.p,4+h*16);this.pc=new Map();for(let i=0;i<h;i++)this.pc.set(ix[i*4]+ix[i*4+1]*100,[ix[i*4+2],ix[i*4+3]]);this.pd=d;
  // mosques
  this.mos=extra.mosques;this.dm=I(G('dome').geometry,vc,60);this.mn=I(G('minaret').geometry,vc,60);
  // port
  const add=(n,x,y,z,a,sc=1)=>{const o=new THREE.Mesh(G(n).geometry,vc);o.position.set(x,y,z);o.rotation.y=a;o.scale.setScalar(sc);o.castShadow=o.receiveShadow=true;scene.add(o);return o};this.add=add;
  for(const[x,z,a]of extra.cranes||[])add('crane',x,0,z,a);for(const[x,z,a]of extra.ships||[])add('ship',x,-1.2,z,a);
  this.dh=(extra.dhows||[]).map(([x,z,r],i)=>({o:add('dhow',x,-.8,z,0,1.25),x,z,r,a:i*2.1}));
  // stadium bowls
  this.bowls=[];
  // cars
  this.car=I(G('car').geometry,new THREE.MeshStandardMaterial({vertexColors:true,roughness:.28,metalness:.35}),q.cars);this.cs=[];const CC=[0xf4f4f2,0xf4f4f2,0xe8e4da,0xb9bdc2,0x2a2c30,0x7b1f1c,0x24405f,0x8d8f92];for(let i=0;i<q.cars;i++){this.cs.push({});this.car.setColorAt(i,new THREE.Color(CC[i*7%CC.length]))}
  // lamps glow
  this.lg=new THREE.BufferGeometry();this.lg.setAttribute('position',new THREE.BufferAttribute(new Float32Array(3),3));this.lamps=new THREE.Points(this.lg,new THREE.ShaderMaterial({transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,uniforms:{uNight:U.uNight},vertexShader:'varying float a;void main(){vec4 p=modelViewMatrix*vec4(position,1.);gl_Position=projectionMatrix*p;gl_PointSize=clamp(900./-p.z,1.6,46.);a=clamp(-p.z/60.,.25,1.)*smoothstep(4200.,1500.,-p.z);}',fragmentShader:'varying float a;uniform float uNight;void main(){float r=length(gl_PointCoord-.5)*2.;float g=pow(max(0.,1.-r),2.6);gl_FragColor=vec4(vec3(1.,.62,.28)*g*3.2*a*uNight,1.);}'}));this.lamps.frustumCulled=false;this.lamps.renderOrder=5;scene.add(this.lamps);
  // pigeons
  const pg=G('pigeon').geometry,bm=new THREE.MeshStandardMaterial({vertexColors:true,side:THREE.DoubleSide,roughness:.7});bm.onBeforeCompile=s=>{s.uniforms.uT=U.uT;s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nuniform float uT;').replace('#include <begin_vertex>','vec3 transformed=position;float ph=uT*32.+float(gl_InstanceID)*1.7;float wx=max(abs(position.x)-.05,0.);transformed.y+=sin(ph)*wx*1.15+cos(ph)*wx*wx*.8;')};
  this.bird=I(pg,bm,q.flocks*9);this.fl=[];for(let i=0;i<q.flocks;i++){const f={p:new THREE.Vector3(1e6,40,0),a:0,b:[]};for(let j=0;j<9;j++)f.b.push({o:new THREE.Vector3((j%3-1)*3.6+Math.sin(j*9)*1.5,Math.sin(j*5)*1.8,(j/3|0)*3.4+Math.cos(j*7)),dead:0,p:new THREE.Vector3});this.fl.push(f)}
  this.last=new THREE.Vector3(1e9,0,0)}
 stadia(city,ex){const T=[];for(const L of city.cell.values())for(const q of L)if(q.t===7&&(q.x2-q.x1)*(q.z2-q.z1)>5000){const p=[];for(let i=0;i<q.m;i++)p.push([city.bd[q.s+i*2]/10+q.x0,city.bd[q.s+i*2+1]/10+q.z0]);p.push(p[0]);T.push(p)}for(const s of ex.stadiums){let x=0,z=0;for(const q of s.p){x+=q[0]/s.p.length;z+=q[1]/s.p.length}if(!T.some(p=>Math.hypot(p[0][0]-x,p[0][1]-z)<260))T.push(s.p)}for(const p of T)this.bowl(p)}
 bowl(p){const n=p.length-1;let cx=0,cz=0;for(let i=0;i<n;i++){cx+=p[i][0]/n;cz+=p[i][1]/n}let hx=0,ax=0,m=0;for(let i=0;i<n;i++){const a=p[i],b=p[(i+1)%n],l=Math.hypot(b[0]-a[0],b[1]-a[1]);if(l>m){m=l;ax=Math.atan2(b[1]-a[1],b[0]-a[0])}}
  let L=0,W=0;const c=Math.cos(ax),s=Math.sin(ax);for(const q of p){const x=q[0]-cx,z=q[1]-cz;L=Math.max(L,Math.abs(x*c+z*s));W=Math.max(W,Math.abs(-x*s+z*c))}
  L=Math.min(L,125);W=Math.min(W,95);const V=[],C=[],I=[],A=96,rows=[[.66,.6,1.2],[.68,.62,2],[.80,.77,7],[.80,.77,8.2],[.99,.985,17],[1.03,1.03,17],[1.03,1.03,0],[.92,.9,20.5],[1.05,1.05,21.5]];const sup=(t,e)=>{const c=Math.cos(t),s=Math.sin(t);return[Math.sign(c)*Math.abs(c)**e,Math.sign(s)*Math.abs(s)**e]};
  rows.forEach((r,k)=>{for(let i=0;i<=A;i++){const[u,v]=sup(i/A*6.2832,.62),x=u*L*r[0],z=v*W*r[1];V.push(cx+x*c-z*s,r[2],cz+x*s+z*c);const q=k<2?[.6,.6,.58]:k<5?(Math.floor(i/6)%2?[.08,.30,.18]:[.75,.75,.70]):k<7?[.70,.62,.50]:[.86,.87,.86];C.push(...q)}});
  for(let k=0;k<8;k++){if(k===6)continue;for(let i=0;i<A;i++){const a=k*(A+1)+i,b=a+A+1;I.push(a,b,a+1,b,b+1,a+1)}}
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(V,3));g.setAttribute('color',new THREE.Float32BufferAttribute(C,3));g.setIndex(I);g.computeVertexNormals();const o=new THREE.Mesh(g,this.vc);o.castShadow=o.receiveShadow=true;this.scene.add(o);
  const cv=document.createElement('canvas');cv.width=512;cv.height=340;const x=cv.getContext('2d');for(let i=0;i<14;i++){x.fillStyle=i%2?'#3f7a35':'#4b8a3e';x.fillRect(i*36.6,0,37,340)}x.strokeStyle='#f0f0ea';x.lineWidth=3;x.strokeRect(36,24,440,292);x.beginPath();x.moveTo(256,24);x.lineTo(256,316);x.stroke();x.beginPath();x.arc(256,170,42,0,7);x.stroke();x.strokeRect(36,90,68,160);x.strokeRect(408,90,68,160);const tx=new THREE.CanvasTexture(cv);tx.colorSpace=THREE.SRGBColorSpace;tx.anisotropy=8;
  const f=new THREE.Mesh(new THREE.PlaneGeometry(L*1.36,W*1.3).rotateX(-Math.PI/2),new THREE.MeshStandardMaterial({map:tx,roughness:1}));f.position.set(cx,.5,cz);f.rotation.y=-ax;f.receiveShadow=true;this.scene.add(f)}
 plants(p){const near=[],far=[],R=this.q.palmR,ix=Math.floor((p.x-CX+HS)/1000),iz=Math.floor((p.z-CZ+HS)/1000);for(let a=-3;a<4;a++)for(let b=-3;b<4;b++){const e=this.pc.get(ix+a+(iz+b)*100);if(!e)continue;const x0=CX-HS+(ix+a+.5)*1000,z0=CZ-HS+(iz+b+.5)*1000;for(let i=0;i<e[0];i++){const x=this.pd[e[1]+i*2]/10+x0,z=this.pd[e[1]+i*2+1]/10+z0,d=(x-p.x)**2+(z-p.z)**2;(d<R*R?near:far).push([d,x,z])}}
  near.sort((a,b)=>a[0]-b[0]);const N=Math.min(near.length,this.q.palms);for(let i=N;i<near.length;i++)far.push(near[i]);far.sort((a,b)=>a[0]-b[0]);
  for(let i=0;i<N;i++){const[,x,z]=near[i],h=Math.abs(Math.sin(x*3.3+z*1.7)),s=.75+h*.5;for(const o of this.pa)put(o,i,x,0,z,h*40,s,s*(.85+h*.35))}const F=Math.min(far.length,this.q.palmFar);for(let i=0;i<F;i++){const[,x,z]=far[i],h=Math.abs(Math.sin(x*3.3+z*1.7)),s=.75+h*.5;put(this.pf,i,x,0,z,h*40,s,s*(.85+h*.35))}
  for(const o of this.pa){o.count=N;o.instanceMatrix.needsUpdate=true}this.pf.count=F;this.pf.instanceMatrix.needsUpdate=true;
  const L=this.mos.map(m=>[Math.hypot(m[0]-p.x,m[1]-p.z),m]).filter(m=>m[0]<(this.high?6500:1700)).sort((a,b)=>a[0]-b[0]).slice(0,60);L.forEach(([,m],i)=>{const s=Math.min(9,Math.max(2.6,m[3]*.24));put(this.dm,i,m[0],m[2],m[1],-m[4],s);put(this.mn,i,m[5],0,m[6],-m[4],Math.min(1.25,.62+m[3]*.012))});for(const o of[this.dm,this.mn]){o.count=L.length;o.instanceMatrix.needsUpdate=true}this.last.copy(p);this.ps=near.slice(0,60).map(a=>[a[1],a[2],.3])}
 light(city){let n=0;for(const g of city.big.values())n+=g.lamps.length;const a=new Float32Array(Math.max(3,n));let o=0;for(const[k,g]of city.big){const[x,z]=k.slice(1).split(',').map(Number),X=CX-HS+(x+.5)*1000,Z=CZ-HS+(z+.5)*1000;for(let i=0;i<g.lamps.length;i+=3){a[o++]=g.lamps[i]+X;a[o++]=g.lamps[i+1];a[o++]=g.lamps[i+2]+Z}}this.lg.dispose();this.lg.setAttribute('position',new THREE.BufferAttribute(a,3));city.lampDirty=0;this.lines=[...city.big.values()].flatMap(g=>g.big)}
 update(dt,p,city,bird){this.t+=dt;this.lamps.visible=U.uNight.value>.02;if(this.last.distanceToSquared(p)>70*70)this.plants(p);if(city.lampDirty)this.light(city);
  for(const d of this.dh){const a=this.t*2.2/d.r+d.a;d.o.position.set(d.x+Math.cos(a)*d.r,-.75+Math.sin(this.t*1.1+d.a)*.16,d.z+Math.sin(a)*d.r);d.o.rotation.set(Math.sin(this.t*.8+d.a)*.04,-a+Math.PI,Math.sin(this.t+d.a)*.05)}
  // cars
  let k=0;if(this.high&&this.lines?.length)for(const c of this.cs){if(!c.l||c.s>c.L||c.far){const l=this.lines[Math.random()*this.lines.length|0],q=l[2],m=q[q.length>>1];if(Math.hypot(m[0]-p.x,m[1]-p.z)>1300){c.far=1;c.l=null;continue}c.l=q;c.w=l[0];c.s=c.fresh?0:Math.random()*60;c.far=0;c.v=(l[1]?13:24)*(.8+Math.random()*.4);c.o=Math.random();c.L=0;for(let i=1;i<q.length;i++)c.L+=Math.hypot(q[i][0]-q[i-1][0],q[i][1]-q[i-1][1])}
    c.s+=c.v*dt;let s=c.s,i=1;const q=c.l;for(;i<q.length;i++){const L=Math.hypot(q[i][0]-q[i-1][0],q[i][1]-q[i-1][1]);if(s<=L||i===q.length-1){const t=Math.min(1,s/L),dx=(q[i][0]-q[i-1][0])/L,dz=(q[i][1]-q[i-1][1])/L,n=Math.max(1,Math.round(c.w/3.6)),off=((Math.floor(c.o*n)+.5)/n-.5)*c.w,x=q[i-1][0]+dx*t*L-dz*off,z=q[i-1][1]+dz*t*L+dx*off;if(Math.hypot(x-p.x,z-p.z)>1500)c.far=1;put(this.car,k,x,.25,z,Math.atan2(-dx,-dz),1);k++;break}s-=L}}
  this.car.count=k;this.car.instanceMatrix.needsUpdate=true;
  // pigeons flee when the falcon is close
  let j=0,near=1e9;const cat=[];for(const f of this.fl){const d=f.p.distanceTo(p);if(d>1100||f.b.every(b=>b.dead)){const a=Math.atan2(bird.f.x,-bird.f.z)+(Math.random()-.5)*2.2,r=330+Math.random()*480;f.p.set(p.x+Math.sin(a)*r,30+Math.random()*75,p.z-Math.cos(a)*r);f.a=Math.random()*6.28;f.b.forEach(b=>b.dead=0)}
   const fear=Math.max(0,1-d/110);f.a+=dt*(.12*Math.sin(this.t*.3+f.p.y)+fear*.5*Math.sin(this.t*1.7));const v=12+fear*9;f.p.x+=Math.sin(f.a)*v*dt;f.p.z-=Math.cos(f.a)*v*dt;f.p.y=Math.max(26,f.p.y+Math.sin(this.t*.4+f.a)*dt*2);const c=Math.cos(f.a),s=Math.sin(f.a);
   for(const b of f.b){if(b.dead){put(this.bird,j++,0,-999,0,0,.01);continue}const w=1+fear*1.4,x=b.o.x*w+Math.sin(this.t*1.3+j)*.7,z=b.o.z*w,y=b.o.y*w+Math.sin(this.t*1.9+j*2)*.5;b.p.set(f.p.x+x*c-z*s,f.p.y+y,f.p.z+x*s+z*c);const e=b.p.distanceTo(p);if(e<near){near=e;this.prey=b.p}if(e<3.4)cat.push(b);put(this.bird,j++,b.p.x,b.p.y,b.p.z,-f.a,2)}}
  this.bird.count=j;this.bird.instanceMatrix.needsUpdate=true;this.nearD=near;return cat}
}
