import * as THREE from 'three';
import {U,SKY} from './env.js';
const V=`varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}`;
export class Post{
 constructor(r){this.r=r;this.cam=new THREE.OrthographicCamera(-1,1,1,-1,0,1);this.q=new THREE.Mesh(new THREE.PlaneGeometry(2,2));this.q.frustumCulled=false;this.s=new THREE.Scene();this.s.add(this.q);this.prev=new THREE.Matrix4();this.vp=new THREE.Matrix4();this.inv=new THREE.Matrix4();
  const M=(f,u)=>new THREE.ShaderMaterial({vertexShader:V,fragmentShader:f,uniforms:u,depthTest:false,depthWrite:false});
  const g=this.g={tC:{value:null},tD:{value:null},tB:{value:null},tA:{value:null},tG:{value:null},uInv:{value:this.inv},uPrev:{value:this.prev},uRes:{value:new THREE.Vector2()},uSP:{value:new THREE.Vector3()},uMB:{value:1},uEx:{value:1},uAO:{value:0},uDir:{value:new THREE.Vector2()},uNF:{value:new THREE.Vector2(.5,40000)},uDive:{value:0},uSat:{value:1.12},uGr:{value:1},uLut:{value:0},uPl:{value:new THREE.Vector4(0,0,0,3)},uP:{value:new THREE.Matrix4()},...U};
  this.bright=M(`varying vec2 v;uniform sampler2D tC,tD;void main(){vec3 c=texture2D(tC,v).rgb;c=min(c,vec3(30.));float l=max(c.r,max(c.g,c.b));float sky=step(.9999998,texture2D(tD,v).r);gl_FragColor=vec4(c*smoothstep(.9,2.4,l),sky*min(l,3.));}`,g);
  this.blur=M(`varying vec2 v;uniform sampler2D tB;uniform vec2 uDir;void main(){vec4 s=texture2D(tB,v)*.2;float w[4];w[0]=.17;w[1]=.12;w[2]=.07;w[3]=.04;for(int i=0;i<4;i++){vec2 o=uDir*(float(i)*1.7+1.3);s+=(texture2D(tB,v+o)+texture2D(tB,v-o))*w[i];}gl_FragColor=s;}`,g);
  this.rays=M(`varying vec2 v;uniform sampler2D tB;uniform vec3 uSP;float h(vec2 p){return fract(sin(dot(p,vec2(12.99,78.2)))*43758.5);}void main(){vec2 d=(uSP.xy-v)/26.;vec2 p=v+d*h(gl_FragCoord.xy);float s=0.,w=1.;for(int i=0;i<24;i++){s+=texture2D(tB,p).a*w;w*=.955;p+=d;if(p.x<0.||p.x>1.||p.y<0.||p.y>1.)break;}gl_FragColor=vec4(s/24.*uSP.z);}`,g);
  this.ao=M(`varying vec2 v;uniform sampler2D tD;uniform mat4 uInv;uniform vec2 uRes;uniform vec3 uCam;uniform vec2 uNF;
   vec3 P(vec2 u){vec4 p=uInv*vec4(vec3(u,texture2D(tD,u).r)*2.-1.,1.);return p.xyz/p.w-uCam;}
   void main(){vec3 p=P(v);float d=length(p);if(d>650.){gl_FragColor=vec4(1.);return;}vec3 n=normalize(cross(dFdx(p),dFdy(p)));float a=fract(52.98*fract(dot(gl_FragCoord.xy,vec2(.0671,.00584))))*6.283,o=0.;float R=clamp(d*.035,.10,5.);float s=min(R/d*.75,.12);
    for(int i=0;i<9;i++){float r=(float(i)+.6)/9.;a+=2.39996;vec3 q=P(v+vec2(cos(a),sin(a)*uRes.x/uRes.y)*r*s)-p;float l=length(q);o+=max(dot(n,q)/(l+1e-4)-.12,0.)*smoothstep(R*1.6,R*.2,l);}
    gl_FragColor=vec4(clamp(1.-o/9.*2.1,0.,1.));}`,g);
  this.fin=M(SKY+`varying vec2 v;uniform sampler2D tC,tD,tB,tA,tG;uniform mat4 uInv,uPrev;uniform vec2 uRes;uniform vec3 uCam,uSP;uniform vec4 uPl;uniform float uMB,uEx,uAO,uFogD,uDive,uSat,uGr;uniform int uLut;
   vec3 aces(vec3 x){mat3 a=mat3(.59719,.076,.0284,.35458,.90834,.13383,.04823,.01566,.83777),b=mat3(1.60475,-.10208,-.00327,-.53108,1.10813,-.07276,-.07367,-.00605,1.07602);x=a*x;x=(x*(x+.0245786)-.000090537)/(x*(.983729*x+.432951)+.238081);return clamp(b*x,0.,1.);}
   void main(){float z=texture2D(tD,v).r;vec4 w4=uInv*vec4(vec3(v,z)*2.-1.,1.);vec3 w=w4.xyz/w4.w;vec3 rel=w-uCam;float d=length(rel);vec3 dir=rel/d;bool sky=z>=.9999998;
    vec4 pp=uPrev*vec4(w,1.);vec2 vel=(v-(pp.xy/pp.w*.5+.5))*uMB;float vl=length(vel);vel*=min(1.,.045/max(vl,1e-5));if(distance(w,uPl.xyz)<uPl.w)vel*=0.;
    vec3 c=texture2D(tC,v).rgb;
    if(dot(vel,vel)>1e-7){float j=fract(52.98*fract(dot(gl_FragCoord.xy,vec2(.0671,.00584))))-.5;float n=1.;for(int i=0;i<6;i++){vec2 q=v+vel*((float(i)+.5+j)/6.-.5);float zz=texture2D(tD,q).r;float k=step(.93,zz);c+=min(texture2D(tC,q).rgb,vec3(12.))*k;n+=k;}c/=n;}
    if(uAO>0.){vec2 e=1.6/uRes;float a=(texture2D(tA,v+e).r+texture2D(tA,v-e).r+texture2D(tA,v+vec2(e.x,-e.y)).r+texture2D(tA,v+vec2(-e.x,e.y)).r)*.25;c*=mix(1.,a,uAO*smoothstep(650.,300.,d));}
    if(!sky){float hy=max(uCam.y,0.),dy=dir.y;float H=420.;float t=abs(dy)>1e-4?H/dy*(1.-exp(-d*dy/H)):d;float od=uFogD*exp(-hy/H)*t;od+=uFogD*.30*d;float f=1.-exp(-pow(max(od,0.),1.15));vec3 fd=normalize(vec3(dir.x,max(dir.y,.015),dir.z));c=mix(c,skyC(fd),max(clamp(f,0.,1.),smoothstep(8000.,20000.,d)));}
    c+=texture2D(tB,v).rgb*.16;c+=uSunC*uGlow*texture2D(tG,v).r*.15;
    c*=uEx;vec2 q=v-.5;c*=1.-dot(q,q)*(.55+.5*uDive);
    c=aces(c*1.25);float l=dot(c,vec3(.2126,.7152,.0722));c=mix(vec3(l),c,uSat);vec3 sh=uLut==0?vec3(.92,.98,1.05):uLut==1?vec3(1.,1.,1.):uLut==2?vec3(1.04,.96,.88):vec3(.92,.94,1.02),hi=uLut==0?vec3(1.08,1.01,.91):uLut==1?vec3(1.):uLut==2?vec3(1.12,1.01,.84):vec3(1.,.99,.97);
    c=mix(c,c*mix(sh,hi,smoothstep(.04,.62,l)),uLut==1?.0:.85);if(uLut==3)c=mix(c,vec3(dot(c,vec3(.3,.6,.1))),.45);c=mix(c,c*c*(3.-2.*c),uLut==1?.15:.36);
    c=mix(c*12.92,1.055*pow(max(c,1e-5),vec3(1./2.4))-.055,step(.0031308,c));c+=(fract(sin(dot(gl_FragCoord.xy,vec2(12.98,78.2)))*43758.5)-.5)/255.;gl_FragColor=vec4(c,1.);}`,g)}
 size(w,h,q){for(const k of['A','B1','B2','G','O'])this[k]?.dispose();const o={type:THREE.HalfFloatType,depthBuffer:false};
  this.A=new THREE.WebGLRenderTarget(w,h,{type:THREE.HalfFloatType,samples:q.msaa});this.A.depthTexture=new THREE.DepthTexture(w,h,THREE.UnsignedIntType);
  const a=Math.max(2,w>>2),b=Math.max(2,h>>2);this.B1=new THREE.WebGLRenderTarget(a,b,o);this.B2=new THREE.WebGLRenderTarget(a,b,o);this.G=new THREE.WebGLRenderTarget(a,b,o);this.O=new THREE.WebGLRenderTarget(q.ao?w>>1:2,q.ao?h>>1:2,{depthBuffer:false});this.qk=q;this.g.uRes.value.set(w,h)}
 pass(m,t){this.q.material=m;this.r.setRenderTarget(t);this.r.render(this.s,this.cam)}
 render(scene,cam,dt){const g=this.g,r=this.r;r.setRenderTarget(this.A);r.clear();r.render(scene,cam);
  this.vp.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse);this.inv.copy(this.vp).invert();if(!this.ok){this.prev.copy(this.vp);this.ok=1}
  const s=U.uSun.value.clone().multiplyScalar(1000).add(cam.position).project(cam),f=new THREE.Vector3(0,0,-1).applyQuaternion(cam.quaternion).dot(U.uSun.value);g.uSP.value.set(s.x*.5+.5,s.y*.5+.5,Math.max(0,f)**2*(U.uNight.value>.9?.15:1));
  g.tC.value=this.A.texture;g.tD.value=this.A.depthTexture;g.uMB.value=this.qk.mb?Math.min(1.8,.0125/Math.max(dt,.004))*(this.mbk??1):0;
  if(this.qk.ao){this.pass(this.ao,this.O);g.tA.value=this.O.texture;g.uAO.value=.85}else g.uAO.value=0;
  this.pass(this.bright,this.B1);g.tB.value=this.B1.texture;this.pass(this.rays,this.G);
  g.uDir.value.set(1/this.B1.width,0);this.pass(this.blur,this.B2);g.tB.value=this.B2.texture;g.uDir.value.set(0,1/this.B1.height);this.pass(this.blur,this.B1);g.tB.value=this.B1.texture;g.tG.value=this.G.texture;
  this.pass(this.fin,null);this.prev.copy(this.vp)}
}
