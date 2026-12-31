import * as THREE from 'three';
export const CX=-500,CZ=-1000,HS=20000;
export const U={uT:{value:0},uSun:{value:new THREE.Vector3(.5,.5,.5)},uSunC:{value:new THREE.Color()},uZen:{value:new THREE.Color()},uHor:{value:new THREE.Color()},uGlow:{value:new THREE.Color()},uNight:{value:0},uFogD:{value:9e-5},uMap:{value:null},uData:{value:null},uDet:{value:null},uWat:{value:null},uCam:{value:new THREE.Vector3()}};
export const SKY=`uniform vec3 uSun,uSunC,uZen,uHor,uGlow;uniform float uNight,uT;uniform sampler2D uDet;
vec3 skyC(vec3 d){float h=max(d.y,0.);float s=max(dot(d,uSun),0.);vec3 c=mix(uHor,uZen,1.-exp(-h*3.6));
 float hz=exp(-h*7.);c+=uGlow*(pow(s,5.)*.35*(hz+.25)+pow(s,48.)*.5+pow(s,420.)*1.6);
 return mix(c,uHor*.86,smoothstep(0.,-.18,d.y)*.55);}`;
export const TERR=`uniform sampler2D uData;const vec2 MC=vec2(${CX.toFixed(1)},${CZ.toFixed(1)});vec2 muv(vec2 p){return(p-MC)/${(HS*2).toFixed(1)}+.5;}
float coast(vec2 p){return(texture(uData,muv(p)).r*255.-128.)/127.*300.;}
float duneS(vec2 p){float s=p.x*.0042+1.3*sin(p.y*.0031)+.7*sin(p.y*.0073+p.x*.0019);float t=fract(s);float r=t<.7?t/.7:(1.-t)/.3;r=r*r*(3.-2.*r);
 float s2=p.y*.0033+p.x*.0021+.9*sin(p.x*.0051);float t2=fract(s2);float r2=t2<.65?t2/.65:(1.-t2)/.35;r2=r2*r2*(3.-2.*r2);return r*(.55+.45*r2)+.25*r2;}
float duneH(vec2 p){float a=texture(uData,muv(p)).g;return a<.004?0.:a*46.*duneS(p);}`;
const TIMES={ // elevation, azimuth, sun, zenith, horizon, glow, light power, night, exposure, fog
 morning:{n:'الصباح',el:34,az:70,sun:[1,.93,.82],zen:[.10,.24,.52],hor:[.56,.68,.80],glow:[1.2,.95,.7],p:3.5,night:0,ex:1.08,fog:7e-5},
 asr:{n:'العصر',el:21,az:285,sun:[1,.80,.58],zen:[.09,.20,.44],hor:[.70,.64,.56],glow:[1.9,1.15,.6],p:3.7,night:0,ex:1.30,fog:8.5e-5},
 sunset:{n:'الغروب',el:5.5,az:296,sun:[1,.46,.20],zen:[.07,.10,.27],hor:[.66,.34,.24],glow:[1.5,.52,.16],p:3.4,night:.45,ex:1.35,fog:8e-5},
 night:{n:'الليل',el:42,az:140,sun:[.55,.68,1],zen:[.004,.008,.024],hor:[.045,.050,.080],glow:[.05,.06,.09],p:.62,night:1,ex:2.0,fog:7e-5}};
export {TIMES};
export class Env{
 constructor(scene,renderer){this.scene=scene;this.r=renderer;
  this.sun=new THREE.DirectionalLight(0xffffff,3);this.sun.castShadow=true;scene.add(this.sun,this.sun.target);
  this.hemi=new THREE.HemisphereLight(0xffffff,0x998866,.35);scene.add(this.hemi);
  const m=new THREE.ShaderMaterial({side:THREE.BackSide,depthWrite:false,depthTest:false,uniforms:{...U,uClouds:{value:1}},vertexShader:`varying vec3 d;void main(){d=position;vec4 p=projectionMatrix*vec4(mat3(modelViewMatrix)*position,1.);gl_Position=p.xyww;}`,
  fragmentShader:SKY+`varying vec3 d;uniform float uClouds;float hs(vec3 p){return fract(sin(dot(p,vec3(12.98,78.23,37.72)))*43758.5);}
  float n(vec2 p){return texture2D(uDet,p).b;}
  void main(){vec3 v=normalize(d);vec3 c=skyC(v);float s=max(dot(v,uSun),0.);
   if(uNight>.6){vec3 q=v*190.;vec3 i=floor(q);float h=hs(i);float st=step(.9972,h)*smoothstep(.55,.1,length(fract(q)-.5))*(.6+.4*sin(uT*2.+h*900.));c+=st*vec3(.8,.9,1.2)*smoothstep(.02,.3,v.y)*1.4*(h-.997)*330.;
    float md=smoothstep(.99955,.99968,s);vec3 mc=vec3(1.5,1.45,1.3)*(.75+.35*n(v.xz*2.3));c=mix(c,mc*2.2,md);}
   else c+=uSunC*smoothstep(.99986,.99994,s)*38.*smoothstep(-.02,.02,v.y);
   if(v.y>.015){vec2 p=v.xz/(v.y+.11);vec2 w=vec2(uT*.0007,uT*.0003);float a=n(p*.036+w)*.62+n(p*.09-w*1.7)*.26+n(p*.31+w*3.)*.14;float k=smoothstep(.505,.74,a)*smoothstep(.015,.16,v.y)*uClouds;
     float a2=n((p+uSun.xz*.35)*.036+w)*.6+n((p+uSun.xz*.35)*.09-w*1.7)*.26;float lit=clamp(.75+(a-a2-.12)*3.4,.25,1.3);
     vec3 cc=mix(uHor*.9+uZen*.7,uSunC*mix(.95,.10,step(.6,uNight))+uHor*.4,lit*.75)+uGlow*pow(s,9.)*.75*(1.-k*.6);c=mix(c,cc,k*.72);}
   gl_FragColor=vec4(c,1.);}`});
  this.dome=new THREE.Mesh(new THREE.SphereGeometry(1,48,24),m);this.dome.frustumCulled=false;this.dome.renderOrder=-10;scene.add(this.dome);
  this.pm=new THREE.PMREMGenerator(renderer);this.envScene=new THREE.Scene();this.envScene.add(new THREE.Mesh(this.dome.geometry,m))}
 set(k){const t=TIMES[k];this.key=k;this.t=t;const e=t.el*Math.PI/180,a=t.az*Math.PI/180;U.uSun.value.set(Math.sin(a)*Math.cos(e),Math.sin(e),-Math.cos(a)*Math.cos(e));
  U.uSunC.value.setRGB(...t.sun);U.uZen.value.setRGB(...t.zen);U.uHor.value.setRGB(...t.hor);U.uGlow.value.setRGB(...t.glow);U.uNight.value=t.night;U.uFogD.value=t.fog;
  this.sun.color.setRGB(...t.sun);this.sun.intensity=t.p;this.hemi.color.copy(U.uZen.value).lerp(U.uHor.value,.45);this.hemi.groundColor.setRGB(.42*t.sun[0],.34*t.sun[1],.24*t.sun[2]);this.hemi.intensity=t.night===1?1.1:.7;
  this.rt?.dispose();this.rt=this.pm.fromScene(this.envScene,0,.1,10);this.scene.environment=this.rt.texture;this.scene.environmentIntensity=t.night===1?1.:.8}
 shadow(size){const s=this.sun.shadow;s.mapSize.set(size,size);s.bias=-.0006;s.normalBias=.35;s.map?.dispose();s.map=null}
 follow(p,fwd,alt){const s=this.sun.shadow,c=s.camera,R=Math.min(620,95+alt*1.5),q=Math.round(R/40)*40+40;if(c.right!==q){c.left=c.bottom=-q;c.right=c.top=q;c.near=10;c.far=2600;c.updateProjectionMatrix();s.normalBias=q/s.mapSize.x*2.2}
  const tx=2*q/s.mapSize.x*4,L=U.uSun.value,t=this.sun.target.position;t.set(p.x+fwd.x*q*.6,0,p.z+fwd.z*q*.6);t.x=Math.round(t.x/tx)*tx;t.z=Math.round(t.z/tx)*tx;this.sun.position.copy(t).addScaledVector(L,1300);this.sun.target.updateMatrixWorld()}
}
// ---- ground
export function ground(){const R=96,A=128,p=[],ix=[];for(let i=0;i<=R;i++){const r=i?4*Math.pow(45000/4,(i/R)**.92):0;for(let j=0;j<A;j++){const a=j/A*Math.PI*2;p.push(Math.cos(a)*r,0,Math.sin(a)*r)}}
 for(let i=0;i<R;i++)for(let j=0;j<A;j++){const a=i*A+j,b=i*A+(j+1)%A;ix.push(a,b,a+A,b,b+A,a+A)}
 const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(p,3));g.setAttribute('normal',new THREE.Float32BufferAttribute(p.map((_,i)=>i%3===1?1:0),3));g.setIndex(ix);
 const m=new THREE.MeshStandardMaterial({roughness:.95,polygonOffset:true,polygonOffsetFactor:1.5,polygonOffsetUnits:6});
 m.onBeforeCompile=s=>{Object.assign(s.uniforms,U);
  s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\n'+TERR+'varying vec3 vW;').replace('#include <begin_vertex>',`vec3 transformed=position;vec2 q=(modelMatrix*vec4(position,1.)).xz;float cs=coast(q);transformed.y=duneH(q)-6.*smoothstep(8.,-30.,cs);`).replace('#include <worldpos_vertex>','vec4 worldPosition=modelMatrix*vec4(transformed,1.);vW=worldPosition.xyz;');
  s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\n'+TERR+'uniform sampler2D uMap,uDet;uniform vec3 uCam,uHor;uniform float uNight;varying vec3 vW;float cst;vec3 dt;float dn;float amp;')
  .replace('#include <map_fragment>',`cst=coast(vW.xz);if(cst<-26.)discard;dn=distance(vW,uCam);float nr=smoothstep(1500.,250.,dn);vec2 uv=muv(vW.xz);
   vec4 dd=texture(uData,uv);amp=dd.g;vec3 far=texture(uMap,uv).rgb;vec3 nearC=textureLod(uMap,uv,2.7).rgb;nearC=mix(nearC,vec3(.56,.43,.27),.40)*1.08;vec3 g=mix(far,nearC,nr);
   dt=texture(uDet,vW.xz*.11).xyz;float b1=texture(uDet,vW.xz*.021).b,b2=texture(uDet,vW.zx*.0041).b;float dfade=smoothstep(500.,40.,dn);
   g*=mix(1.,.72+.56*dt.b,dfade*.7);g*=.82+.36*mix(.5,b1,nr);g*=.88+.24*b2;
   float wet=smoothstep(7.,-3.,cst);g=mix(g,vec3(.36,.27,.17),wet*.7);
   g=mix(g,vec3(.62,.44,.25)*(.85+.3*b1),smoothstep(.03,.25,amp)*.75);diffuseColor.rgb=g;`)
  .replace('#include <roughnessmap_fragment>','float roughnessFactor=mix(.96,.35,smoothstep(3.,-4.,cst));')
  .replace('#include <normal_fragment_maps>',`{vec3 N=vec3(0.,1.,0.);if(amp>.004){float e=3.;float h0=duneH(vW.xz);N=normalize(vec3(h0-duneH(vW.xz+vec2(e,0.)),e,h0-duneH(vW.xz+vec2(0.,e))));}
   float k=smoothstep(260.,8.,dn)*(amp>.02?.9:.45);vec2 r=(dt.xy-.5)*k;N=normalize(N+vec3(r.x,0.,r.y));normal=normalize((viewMatrix*vec4(N,0.)).xyz);}`)
  .replace('#include <opaque_fragment>','#include <opaque_fragment>\ngl_FragColor.rgb=mix(gl_FragColor.rgb,uHor,smoothstep(9000.,18000.,dn));')
  .replace('#include <emissivemap_fragment>',`{float l=texture(uData,muv(vW.xz)).b;totalEmissiveRadiance+=vec3(1.,.56,.22)*uNight*(l*l*1.1*smoothstep(500.,2600.,dn)+l*.05);}`)};
 const o=new THREE.Mesh(g,m);o.frustumCulled=false;o.receiveShadow=true;return o}
// ---- sea with planar reflection
export class Sea{
 constructor(){this.rt=new THREE.WebGLRenderTarget(512,512,{type:THREE.HalfFloatType,samples:0});this.cam=new THREE.PerspectiveCamera();this.mat=new THREE.Matrix4();this.y=-.8;
  const g=new THREE.RingGeometry(0,46000,64,40);{const p=g.attributes.position;for(let i=0;i<p.count;i++){const x=p.getX(i),y=p.getY(i),r=Math.hypot(x,y)/46000,k=r>0?Math.pow(r,2.4)/r:0;p.setXYZ(i,x*k,0,-y*k)}}
  this.u={...U,uRef:{value:this.rt.texture},uRM:{value:this.mat},uRk:{value:0}};
  this.m=new THREE.ShaderMaterial({transparent:true,uniforms:this.u,vertexShader:`varying vec3 vW;varying vec4 vR;uniform mat4 uRM;void main(){vec4 w=modelMatrix*vec4(position,1.);vW=w.xyz;vR=uRM*w;gl_Position=projectionMatrix*viewMatrix*w;}`,
  fragmentShader:SKY+TERR+`uniform sampler2D uMap,uWat,uRef;uniform vec3 uCam;uniform float uRk;varying vec3 vW;varying vec4 vR;
  void main(){float c=coast(vW.xz);if(c>3.)discard;vec3 V=uCam-vW;float d=length(V);V/=d;vec2 p=vW.xz;
   float f1=smoothstep(700.,60.,d),f2=smoothstep(4500.,500.,d);
   vec3 a=texture(uWat,p*.0075+uT*vec2(.006,.004)).xyz-.5,b=texture(uWat,p.yx*.0031-uT*vec2(.0035,.0021)).xyz-.5,e=texture(uWat,p*.043+uT*vec2(-.022,.017)).xyz-.5,g=texture(uWat,p*.00061+uT*.0006).xyz-.5;
   vec2 n=a.xy*.62*f2+b.xy*.7+e.xy*.55*f1+g.xy*.35;float calm=smoothstep(-6.,-140.,c)*.75+.25;n*=calm*.62;vec3 N=normalize(vec3(n.x,1.,n.y));
   float nv=max(dot(N,V),.02);float F=.02+.98*pow(1.-nv,5.);F*=mix(.62,1.,f2);
   vec3 R=reflect(-V,N);R.y=abs(R.y);vec3 refl=skyC(normalize(R));
   if(uRk>0.){vec2 q=vR.xy/vR.w+n*vec2(.10,.16)*mix(.35,1.,f1);vec4 r=texture(uRef,clamp(q,.002,.998));refl=mix(refl,r.rgb,uRk*smoothstep(2600.,900.,d));}
   vec3 body=texture(uMap,muv(p)).rgb;float day=clamp(uSun.y*2.4+.12,0.,1.)*(1.-step(.99,uNight)*.975);
   float sh=smoothstep(-55.,0.,c);body=mix(body*.72,vec3(.16,.44,.40),sh*.55);vec3 col=body*(uSunC*day*.95+uHor*.45+uZen*.35);
   float crest=clamp((a.z+b.z+e.z*.6)*1.3,0.,1.);col+=vec3(.02,.30,.27)*crest*pow(max(dot(-V,uSun)*.5+.5,0.),3.)*uSunC*.55*day;
   vec3 Hh=normalize(V+uSun);float nh=max(dot(N,Hh),0.);float ro=mix(.16,.05,f1);float a2=ro*ro;float D=a2/(3.14*pow(nh*nh*(a2-1.)+1.,2.));vec3 spec=uSunC*min(D*.11,14.)*max(dot(N,uSun),0.)*(uNight>.9?.5:2.6)*(.1+F);
   vec3 o=mix(col,refl,F)+spec;
   float fo=texture(uWat,p*.028+vec2(uT*.012,0.)).z;float w1=sin(c*.42+uT*.9+fo*5.);float foam=smoothstep(-34.,-1.,c)*smoothstep(.62,1.25,w1*.5+fo+.35*smoothstep(-9.,-1.,c));foam+=smoothstep(.40,.62,e.z*.9+a.z*.75)*.45*f1*calm;
   o=mix(o,(uSunC*day*1.0+uHor*.55),clamp(foam,0.,1.)*.72);
   o=mix(o,uHor,smoothstep(12000.,24000.,d));gl_FragColor=vec4(o,smoothstep(3.,-9.,c+fo*2.)*.98);}`});
  this.mesh=new THREE.Mesh(g,this.m);this.mesh.frustumCulled=false;this.mesh.position.y=this.y;this.mesh.renderOrder=2}
 reflect(r,scene,cam,on,hide){this.u.uRk.value=on?1:0;if(!on)return;const v=this.cam,y=this.y;v.fov=cam.fov;v.aspect=cam.aspect;v.near=.5;v.far=9000;
  v.position.set(cam.position.x,2*y-cam.position.y,cam.position.z);const f=new THREE.Vector3(0,0,-1).applyQuaternion(cam.quaternion),u=new THREE.Vector3(0,1,0).applyQuaternion(cam.quaternion);f.y*=-1;u.y*=-1;v.up.copy(u).negate();v.lookAt(v.position.clone().add(f));v.updateMatrixWorld();v.updateProjectionMatrix();
  // oblique near plane keeps everything under the water out of the mirror
  const pl=new THREE.Plane(new THREE.Vector3(0,1,0),-y-.05).applyMatrix4(v.matrixWorldInverse),c=new THREE.Vector4(pl.normal.x,pl.normal.y,pl.normal.z,pl.constant),P=v.projectionMatrix,e=P.elements,q=new THREE.Vector4((Math.sign(c.x)+e[8])/e[0],(Math.sign(c.y)+e[9])/e[5],-1,(1+e[10])/e[14]);
  c.multiplyScalar(2/c.dot(q));e[2]=c.x;e[6]=c.y;e[10]=c.z+1;e[14]=c.w;v.projectionMatrixInverse.copy(P).invert();
  this.mat.set(.5,0,0,.5,0,.5,0,.5,0,0,.5,.5,0,0,0,1).multiply(P).multiply(v.matrixWorldInverse);
  hide.forEach(o=>{o._v=o.visible;o.visible=false});this.mesh.visible=false;const au=r.shadowMap.autoUpdate;r.shadowMap.autoUpdate=false;r.setRenderTarget(this.rt);r.clear();r.render(scene,v);r.setRenderTarget(null);r.shadowMap.autoUpdate=au;this.mesh.visible=true;hide.forEach(o=>o.visible=o._v)}
}
