import * as THREE from 'three';
import {sss} from './world.js';
import {U} from './env.js';
const q=new THREE.Quaternion(),e=new THREE.Euler(),lp=(a,b,t)=>a+(b-a)*t;
export class Falcon{
 constructor(g,an){this.o=new THREE.Group();const m=g.scene;m.scale.setScalar(2.6);this.o.add(m);this.b={};
  m.traverse(o=>{if(o.isBone)this.b[o.name]=o;if(o.isMesh){o.frustumCulled=false;o.castShadow=true;o.receiveShadow=true;const x=o.material;x.side=THREE.DoubleSide;if(x.map){x.map.anisotropy=an;x.normalScale.set(.8,.8);x.roughness=.68;x.color.setRGB(1.45,1.36,1.28);sss(x,1.15,'smoothstep(.62,.66,vMapUv.y)+smoothstep(.372,.378,vMapUv.y)*.35')}else x.roughness=.28}});
  m.updateMatrixWorld(true);const inv=new THREE.Quaternion();m.getWorldQuaternion(inv).invert();
  for(const k in this.b){const b=this.b[k];b.L=b.quaternion.clone();b.P=inv.clone().multiply(b.parent.getWorldQuaternion(new THREE.Quaternion()));b.Pi=b.P.clone().invert()}
  this.ph=0;this.fold=0;this.perch=0;this.fl=0;this.tk=0}
 rot(n,x,y,z){const b=this.b[n];if(!b)return;q.setFromEuler(e.set(x,y,z,'YXZ'));b.quaternion.copy(b.Pi).multiply(q).multiply(b.P).multiply(b.L)}
 pose(dt,s){const k=(a,r)=>1-Math.exp(-dt*r);this.fold=lp(this.fold,s.fold,k(0,5));this.perch=lp(this.perch,s.perch,k(0,5));this.fl=lp(this.fl,s.flap,k(0,5));this.tk=lp(this.tk,s.turn,k(0,6));
  this.ph+=dt*lp(8,21,this.fl)*(s.perch?0:1);const w=Math.sin(this.ph),w2=Math.sin(this.ph-.75),A=this.fl*(1-this.fold),f=this.fold,p=this.perch,t=U.uT.value,gl=(1-A)*(1-f)*(1-p),tr=Math.sin(t*7.3)*.012+Math.sin(t*12.1)*.008;
  for(const S of[1,-1]){const n=S>0?'R':'L',tw=this.tk*S;
   const up=A*(w*.62+.10)+gl*(.13+tr+tw*.05)+f*-.02+p*-.35, bk=f*.62+p*1.02+A*Math.max(0,w)*.12, wr=A*(w2*.42-.02)+gl*(-.05+tr*2)+p*-.1;
   this.rot('w1'+n,A*w2*-.10+tw*-.06*gl-p*.25,-S*bk,S*up);
   this.rot('w2'+n,A*w2*-.12,S*(f*.50+p*1.0-A*Math.max(0,w)*.22),S*(wr*.35));
   this.rot('w3'+n,A*Math.cos(this.ph)*.22+tw*-.10*gl,-S*(f*1.12+p*1.62+A*Math.max(0,w)*.5+gl*.04),S*wr);
   this.rot('leg'+n,p*1.75-(1-p)*.12,0,0)}
  this.rot('tail',-this.tk*0+A*w*.05+p*-.55+s.brake*-.3,this.tk*.12,this.tk*.55*(1-p));
  this.rot('head',(s.look||0)*-.6+p*-.95+Math.sin(t*.7)*.04,-this.tk*.28+p*Math.sin(t*.45)*.9+gl*Math.sin(t*.31)*.12,-this.tk*.45*(1-p))}
}
