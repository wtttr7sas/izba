import * as THREE from 'three';
import {GLTFLoader} from '../lib/GLTFLoader.js';
import {U,Env,TIMES,ground,Sea,CX,CZ,HS} from './env.js';
import {City,materials} from './city.js';
import {World} from './world.js';
import {Falcon} from './falcon.js';
import {Post} from './post.js';
import {$,Input,MapUI,Snd,store} from './ui.js';
const QS={low:{n:'خفيفة',far:2600,near:380,road:1500,palms:130,palmR:260,palmFar:1500,cars:40,flocks:3,sh:1024,msaa:0,ao:0,mb:1,ref:0,px:1},med:{n:'متوسطة',far:4200,near:560,road:2200,palms:260,palmR:380,palmFar:3500,cars:90,flocks:4,sh:2048,msaa:4,ao:0,mb:1,ref:384,px:1.4},high:{n:'عالية',far:6800,near:850,road:3200,palms:520,palmR:560,palmFar:7000,cars:160,flocks:5,sh:3072,msaa:4,ao:1,mb:1,ref:768,px:1.75}};
const qp=new URLSearchParams(location.search),mob=/Android|iPhone|iPad|Mobile/i.test(navigator.userAgent)||navigator.maxTouchPoints>1;
let qk=qp.get('q')||store.get('q',mob?'med':'high');if(!QS[qk])qk='med';const q=QS[qk];
const fail=m=>{$('load').hidden=false;$('go').hidden=true;$('bar').hidden=true;$('lt').textContent=m};
async function get(u,t,on){const r=await fetch(u);if(!r.ok)throw Error(u);const s=r.body.getReader(),a=[];let n=0;for(;;){const{done,value}=await s.read();if(done)break;a.push(value);n+=value.length;on(value.length)}const o=new Uint8Array(n);let k=0;for(const v of a){o.set(v,k);k+=v.length}return t==='buf'?o.buffer:JSON.parse(new TextDecoder().decode(o))}
async function boot(){
 const c=$('c');let r;try{r=new THREE.WebGLRenderer({canvas:c,antialias:false,powerPreference:'high-performance'})}catch{return fail('المتصفح لا يدعم WebGL2. جرّب Chrome أو Safari محدّث.')}
 r.toneMapping=THREE.NoToneMapping;r.outputColorSpace=THREE.LinearSRGBColorSpace;r.shadowMap.enabled=true;r.shadowMap.type=THREE.PCFSoftShadowMap;r.info.autoReset=false;const an=Math.min(qk==='low'?2:8,r.capabilities.getMaxAnisotropy());
 let got=0;const TOT=11.9e6,on=n=>{got+=n;$('bf').style.width=Math.min(100,got/TOT*100)+'%'};
 const tl=new THREE.TextureLoader(),tx=(u,s,w)=>tl.loadAsync(u).then(t=>{t.flipY=false;t.anisotropy=an;if(s)t.colorSpace=THREE.SRGBColorSpace;if(w)t.wrapS=t.wrapT=THREE.RepeatWrapping;t.needsUpdate=true;on(s?2.4e6:3e5);return t});
 const gl=new GLTFLoader(),gb=u=>get(u,'buf',on).then(b=>gl.parseAsync(b,''));
 const[bB,bR,bP,ex,gF,gP,tM,tD,tW,tDt,mats]=await Promise.all([get('data/buildings.bin','buf',on),get('data/roads.bin','buf',on),get('data/palms.bin','buf',on),get('data/extra.json','json',on),gb('assets/falcon.glb'),gb('assets/props.glb'),tx('data/ground.webp',1),tx('data/data.png',0),tx('assets/water.webp',0,1),tx('assets/detail.webp',0,1),materials(an)]);
 tD.generateMipmaps=false;tD.minFilter=THREE.LinearFilter;tD.anisotropy=1;U.uMap.value=tM;U.uData.value=tD;U.uDet.value=tDt;U.uWat.value=tW;
 // CPU copy of the coast / dune map
 const DN=1024,dc=document.createElement('canvas');dc.width=dc.height=DN;const dx=dc.getContext('2d',{willReadFrequently:true});dx.drawImage(tD.image,0,0,DN,DN);const dd=dx.getImageData(0,0,DN,DN).data;
 const smp=(x,z,k)=>{const u=Math.max(0,Math.min(DN-1.01,(x-CX+HS)/HS/2*DN-.5)),v=Math.max(0,Math.min(DN-1.01,(z-CZ+HS)/HS/2*DN-.5)),a=u|0,b=v|0,f=u-a,g=v-b,o=(b*DN+a)*4+k,D=DN*4;return(dd[o]*(1-f)+dd[o+4]*f)*(1-g)+(dd[o+D]*(1-f)+dd[o+D+4]*f)*g};
 const coast=(x,z)=>(smp(x,z,0)-128)/127*300,fr=v=>v-Math.floor(v),sm=r=>r*r*(3-2*r);
 const land=(x,z)=>{const a=smp(x,z,1)/255;if(a<.004)return 0;const t=fr(x*.0042+1.3*Math.sin(z*.0031)+.7*Math.sin(z*.0073+x*.0019)),t2=fr(z*.0033+x*.0021+.9*Math.sin(x*.0051)),r1=sm(t<.7?t/.7:(1-t)/.3),r2=sm(t2<.65?t2/.65:(1-t2)/.35);return a*46*(r1*(.55+.45*r2)+.25*r2)};
 const scene=new THREE.Scene(),cam=new THREE.PerspectiveCamera(64,1,.5,40000),env=new Env(scene,r);env.shadow(Math.min(q.sh,r.capabilities.maxTextureSize));
 const gr=ground();scene.add(gr);const sea=new Sea();scene.add(sea.mesh);if(q.ref)sea.rt.setSize(q.ref,q.ref);
 const city=new City(scene,mats,{b:bB,r:bR},q),world=new World(scene,gP.scene,{p:bP},ex,coast,r,q),fal=new Falcon(gF,an);scene.add(fal.o);world.stadia(city,ex);const post=new Post(r);
 const inp=new Input,snd=new Snd;
 // state
 const S={p:new THREE.Vector3(250,120,-5650),yaw:.15,pit:-.02,rol:0,v:34,st:1,perch:0,score:store.get('score',0),f:new THREE.Vector3(0,0,-1),tk:0,t:0};
 let tk=store.get('time','asr');if(!TIMES[tk])tk='asr';let mute=store.get('mute',false),inv=store.get('inv',false);
 const setT=k=>{tk=k;env.set(k);post.g.uEx.value=TIMES[k].ex;$('timeL').textContent=TIMES[k].n;store.set('time',k)};
 const toast=(a,b,l=3800)=>{$('tA').textContent=a;$('tB').textContent=b;$('toast').classList.add('on');clearTimeout(toast.t);toast.t=setTimeout(()=>$('toast').classList.remove('on'),l)};
 const cp=new THREE.Vector3(),cq=new THREE.Vector3();let snap=1;
 const fly=p=>{S.p.set(p[1],Math.max(150,land(p[1],p[2])+110),p[2]+(p[3]>800?0:260));S.yaw=0;S.pit=-.12;S.rol=0;S.v=36;S.perch=0;snap=1;post.ok=0};
 const map=new MapUI(ex.poi,fly);map.p=S.p;map.hd=0;
 // particles: dust in the air, spray, feathers
 const PN=420,pp=new Float32Array(PN*3),pc=new Float32Array(PN*4),pv=[];for(let i=0;i<PN;i++)pv.push({l:0,v:new THREE.Vector3});let pi=0;
 const pg=new THREE.BufferGeometry();pg.setAttribute('position',new THREE.BufferAttribute(pp,3));pg.setAttribute('c',new THREE.BufferAttribute(pc,4));
 const pts=new THREE.Points(pg,new THREE.ShaderMaterial({transparent:true,depthWrite:false,uniforms:{...U,uH:{value:900}},vertexShader:'attribute vec4 c;varying vec4 k;uniform float uH;void main(){k=c;vec4 p=modelViewMatrix*vec4(position,1.);gl_Position=projectionMatrix*p;gl_PointSize=clamp(fract(c.a)*uH/-p.z,1.,60.);}',fragmentShader:'varying vec4 k;uniform vec3 uSunC,uHor;void main(){float r=length(gl_PointCoord-.5)*2.;float a=smoothstep(1.,.2,r)*floor(k.a)/100.;gl_FragColor=vec4(k.rgb*(uSunC*.8+uHor*.6),a);}'}));pts.frustumCulled=false;pts.renderOrder=6;scene.add(pts);
 const emit=(x,y,z,vx,vy,vz,l,s,a,c,g=0)=>{const i=pi++%PN,o=pv[i];pp[i*3]=x;pp[i*3+1]=y;pp[i*3+2]=z;o.v.set(vx,vy,vz);o.l=o.m=l;o.s=s;o.a=a;o.g=g;pc[i*4]=c[0];pc[i*4+1]=c[1];pc[i*4+2]=c[2]},R=()=>Math.random()-.5;
 // sizing + automatic resolution
 let pr=Math.min(q.px,devicePixelRatio||1),W=0,H=0;const size=()=>{W=innerWidth;H=innerHeight;r.setPixelRatio(pr);r.setSize(W,H,false);const a=Math.round(W*pr),b=Math.round(H*pr);post.size(a,b,q);cam.aspect=W/H;cam.updateProjectionMatrix();pts.material.uniforms.uH.value=b;post.ok=0};addEventListener('resize',size);size();setT(tk);
 const next=()=>{const k=Object.keys(TIMES);setT(k[(k.indexOf(tk)+1)%k.length])};$('timeBtn').onclick=next;
 $('setBtn').onclick=()=>{$('set').hidden=false;paintSet()};$('setX').onclick=()=>$('set').hidden=true;
 const paintSet=()=>{for(const b of document.querySelectorAll('[data-q]'))b.setAttribute('aria-pressed',b.dataset.q===qk);$('sMute').setAttribute('aria-pressed',!mute);$('sInv').setAttribute('aria-pressed',inv)};
 for(const b of document.querySelectorAll('[data-q]'))b.onclick=()=>{store.set('q',b.dataset.q);map.dirty=1;map.save();const u=new URL(location.href);u.searchParams.delete('q');location.href=u.href};
 $('sMute').onclick=()=>{mute=!mute;store.set('mute',mute);paintSet()};$('sInv').onclick=()=>{inv=!inv;store.set('inv',inv);paintSet()};
 addEventListener('keydown',e=>{if(e.code==='KeyM')map.on?map.close():map.open();if(e.code==='KeyT')next();if(e.code==='Escape'){map.close();$('set').hidden=true}});
 const tr=new THREE.Vector3(),qa=new THREE.Quaternion(),eu=new THREE.Euler(),lk=new THREE.Vector3;let started=0,intro=0;
 function step(dt){const i=started?inp.read(inv):{x:Math.sin(S.t*.25)*.25,y:0,flap:0,dive:0};const k=a=>1-Math.exp(-dt*a);
  if(S.perch){S.v=0;S.pit+=(0-S.pit)*k(5);S.rol+=(0-S.rol)*k(5);if(i.flap||i.dive){S.perch=0;S.v=20;S.pit=.55;S.p.y+=1;S.free=.9;snd.cry()}}
  else{const dive=i.dive&&S.p.y>4,up=i.flap&&S.st>.02;
   S.tk+=(i.x-S.tk)*k(3.6);S.rol+=(S.tk*1.18-S.rol)*k(4);S.yaw+=S.tk*dt*(dive?.75:1.25)*(1-Math.min(.45,S.v/260));
   const pt=dive?Math.min(-.75,-1.12+i.y*.5):i.y*.82+(up&&Math.abs(i.y)<.15?.26:0);S.pit+=(pt-S.pit)*k(dive?2.4:2.6);
   const cr=up?58:32;S.v+=(-Math.sin(S.pit)*(dive?46:15)-(S.v-cr)*(dive?.10:S.v>cr?.34:.75)+(up?6:0))*dt;S.v=Math.max(15,Math.min(118,S.v));
   S.st=Math.max(0,Math.min(1,S.st+dt*(up?-.055:.085)));if(S.v<18&&S.pit>.1)S.pit-=dt*.5}
  S.f.set(Math.sin(S.yaw)*Math.cos(S.pit),Math.sin(S.pit),-Math.cos(S.yaw)*Math.cos(S.pit));
  if(!S.perch){const n=Math.ceil(S.v*dt/1.2);S.free=Math.max(0,(S.free||0)-dt);for(let j=0;j<n;j++){const ox=S.p.x,oy=S.p.y,oz=S.p.z;S.p.addScaledVector(S.f,S.v*dt/n);
    const b=S.p.y<190?city.roofAt(S.p.x,S.p.z):null;if(b&&S.p.y<b.h+.9){if(oy>=b.h+.3){if(S.v<64&&!S.free){S.p.y=b.h+.42;S.perch=1;S.pit=0;toast('هبط الصقر على السطح','اضغط «رفرفة» للإقلاع',2600);break}S.p.y=b.h+.95;S.pit=Math.max(S.pit,.12)}
      else{S.p.set(ox,oy,oz);S.yaw+=1.9*(S.tk>=0?1:-1);S.v*=.45;S.pit=.3;for(let e=0;e<8;e++)emit(ox,oy,oz,R()*6,R()*4,R()*6,1.6,.10,75,[.55,.42,.3],-1.5);break}}}
   const c=coast(S.p.x,S.p.z),g=c>0?land(S.p.x,S.p.z):-.8;if(S.p.y<g+1.1){if(c>0&&S.v<44&&!S.free&&!i.dive){S.p.y=g+.45;S.perch=1;S.pit=0;toast('هبط الصقر على الأرض','اضغط «رفرفة» للإقلاع',2600)}else{S.p.y=g+1.1;S.pit=Math.max(.04,S.pit);S.v*=1-dt*.2}}
   if(c<-4&&S.p.y<5&&S.v>24)for(let e=0;e<2;e++)emit(S.p.x+R()*2.4,-.6,S.p.z+R()*2.4,S.f.x*S.v*.3+R()*3,2+Math.random()*3.5,S.f.z*S.v*.3+R()*3,.7,.22,45,[.9,.96,1],-9);
   if(S.p.y>1400)S.pit=Math.min(S.pit,0);const lx=HS-350;if(Math.abs(S.p.x-CX)>lx||Math.abs(S.p.z-CZ)>lx){const w=Math.atan2(CX-S.p.x,-(CZ-S.p.z));let d=w-S.yaw;d=Math.atan2(Math.sin(d),Math.cos(d));S.yaw+=d*k(1.6);if(!S.edge){S.edge=1;toast('هنا حدود الخريطة','الصقر يعود إلى المنطقة',2600)}}else S.edge=0}
  // body
  fal.o.position.copy(S.p);fal.o.rotation.set(S.pit+(S.perch?.62:0),-S.yaw,-S.rol,'YXZ');
  const flp=S.perch?0:i.flap&&S.st>.02&&!i.dive?1:S.pit>.18?.8:(Math.sin(S.t*.42)>.45||S.v<26?.42:0);const pw=Math.sin(fal.ph);fal.pose(dt,{fold:i.dive&&!S.perch?1:0,perch:S.perch?1:0,flap:flp,turn:S.tk,look:S.pit*.3,brake:0});if(pw<.6&&Math.sin(fal.ph)>=.6&&flp>.5&&fal.fold<.4)snd.flap(flp);S.dive=i.dive&&!S.perch;return i}
 function camera(dt){const k=a=>snap?1:1-Math.exp(-dt*a);if(inp.free()&&!S.perch){inp.ox*=Math.exp(-dt*1.6);inp.oy*=Math.exp(-dt*1.6)}if(!started)inp.ox=Math.sin(S.t*.13)*1.1+.7;
  S.cy=snap||S.cy===undefined?S.yaw:S.cy+Math.atan2(Math.sin(S.yaw-S.cy),Math.cos(S.yaw-S.cy))*k(4.2);S.cpt=(S.cpt||0)+((S.perch?0:S.pit*.72)-(S.cpt||0))*k(3.2);const a=S.cy+inp.ox,b=S.cpt-.20-inp.oy,D=(S.perch?3.6:4.7)+S.v*.012+(W<H?.7:0);
  cq.set(Math.sin(a)*Math.cos(b),Math.sin(b),-Math.cos(a)*Math.cos(b));cp.copy(S.p).addScaledVector(cq,-D);cp.y+=.35;let g=coast(cp.x,cp.z)>0?land(cp.x,cp.z):-.8;const rf=city.roofAt(cp.x,cp.z);if(rf&&S.p.y>rf.h-1)g=Math.max(g,rf.h);cp.y=Math.max(cp.y,g+.9);cam.position.copy(cp);
  lk.copy(S.p).addScaledVector(cq,9);lk.y+=.55;cam.up.set(0,1,0);cam.lookAt(lk);cam.rotateZ(-S.rol*.20);const sh=Math.max(0,S.v-62)*.00004;cam.rotateX(R()*sh);cam.rotateY(R()*sh);
  const fv=(W<H?74:60)+Math.min(24,Math.max(0,S.v-32)*.34);S.fv=S.fv?S.fv+(fv-S.fv)*k(3):fv;if(Math.abs(cam.fov-S.fv)>.02){cam.fov=S.fv;cam.updateProjectionMatrix()}cam.updateMatrixWorld();post.g.uDive.value+=((S.dive?1:0)-post.g.uDive.value)*k(3);snap=0}
 let lt=0,acc=0,fr_=0,uiT=0,sv=0,rf=0,slow=0;const hud={sp:$('sp'),al:$('al'),st:$('stf'),sc:$('sc'),nx:$('nx'),nd:$('nd'),ar:$('ar'),pr:$('prey'),pa:$('pa')};
 function frame(now){requestAnimationFrame(frame);if(document.hidden)return;let dt=Math.min(.05,(now-lt)/1000||.016);lt=now;if(map.on||!$('set').hidden){snd.wind(0,true);return}
  tickTime(dt);r.info.reset();draw(dt);
  if(started){fr_++;acc+=dt;if(acc>2.5){const f=fr_/acc;fr_=acc=0;if(f<27)slow++;else slow=0;if(slow>=4&&qk!=='low'&&!S.hint){S.hint=1;toast('اللعبة بطيئة على جهازك؟','اختر «خفيفة» من الإعدادات',5000)}if(slow>=2&&pr>.62){pr=Math.max(.62,pr*.84);slow=S.hint?0:slow>3?0:slow;if(slow>8)slow=0;size()}else if(f>56&&pr<Math.min(q.px,devicePixelRatio)*.95){pr=Math.min(q.px,devicePixelRatio,pr*1.08);size()}}}}
 function tickTime(dt){S.t+=dt;U.uT.value=S.t;const i=step(dt);camera(dt);
  const ca=world.update(dt,S.p,city,S);if(started)for(const b of ca)if(S.v>30){b.dead=1;S.score++;store.set('score',S.score);S.st=Math.min(1,S.st+.35);snd.cry();for(let e=0;e<34;e++)emit(b.p.x,b.p.y,b.p.z,S.f.x*S.v*.4+R()*7,R()*6+1,S.f.z*S.v*.4+R()*7,1.4+Math.random()*1.6,.05+Math.random()*.08,95,Math.random()<.5?[.8,.82,.86]:[.42,.45,.5],-1.6);toast(S.v>70?'انقضاض صائد!':'صيدة موفقة',`حمامة رقم ${S.score} · ${Math.round(S.v*3.6)} كم/س`,2200)}
  if(!S.perch)for(let e=0;e<2;e++){const a=20+S.v*.7;emit(cam.position.x+S.f.x*a+R()*34,cam.position.y+S.f.y*a+R()*20,cam.position.z+S.f.z*a+R()*34,R(),R()*.6,R(),1.7,.035,22,[1,.92,.8])}
  for(let j=0;j<PN;j++){const o=pv[j];if(o.l<=0){pc[j*4+3]=0;continue}o.l-=dt;o.v.y+=o.g*dt;if(o.g>-3)o.v.multiplyScalar(1-dt*1.1);pp[j*3]+=o.v.x*dt;pp[j*3+1]+=o.v.y*dt;pp[j*3+2]+=o.v.z*dt;const f=Math.min(1,o.l/o.m*2.5)*Math.min(1,(o.m-o.l)*5);pc[j*4+3]=Math.floor(o.a*f)+o.s}pg.attributes.position.needsUpdate=pg.attributes.c.needsUpdate=true;
  city.update(S.p,S.f);snd.wind(S.perch?4:S.v,mute);map.hd=S.yaw;
  if(started&&(uiT+=dt)>.12){uiT=0;hud.sp.textContent=Math.round(S.v*3.6);hud.al.textContent=Math.max(0,Math.round(S.p.y));hud.st.style.width=S.st*100+'%';hud.sc.textContent=S.score;const n=map.next(S.p);if(n){const a=Math.atan2(n[0][1]-S.p.x,-(n[0][2]-S.p.z))-S.cy;hud.ar.style.transform=`rotate(${a}rad)`;hud.nx.textContent=map.fog[Math.floor((n[0][2]-CZ+HS)/HS/2*80)*80+Math.floor((n[0][1]-CX+HS)/HS/2*80)]?n[0][0]:'معلم مجهول';hud.nd.textContent=n[1]>1000?(n[1]/1000).toFixed(1)+' كم':Math.round(n[1]/10)*10+' م'}else{hud.nx.textContent='اكتشفت كل المعالم';hud.nd.textContent=''}
   const f=map.see(S.p);if(f){snd.bell();toast(f[0],`معلم جديد · ${map.found.size} من ${ex.poi.length}`,4600);map.sv=1}if((sv+=.12)>6){sv=0;map.save()}}
  // marker over the nearest pigeon
  if(started&&world.prey&&world.nearD<420&&!S.perch){tr.copy(world.prey).project(cam);const s=tr.z<1&&Math.abs(tr.x)<1&&Math.abs(tr.y)<1;hud.pr.hidden=!s;if(s){hud.pr.style.transform=`translate(${(tr.x*.5+.5)*W}px,${(-tr.y*.5+.5)*H}px)`;hud.pa.textContent=Math.round(world.nearD)+' م'}}else hud.pr.hidden=true}
 function draw(dt){U.uCam.value.copy(cam.position);env.dome.position.copy(cam.position);const g=8;gr.position.set(Math.round(cam.position.x/g)*g,0,Math.round(cam.position.z/g)*g);gr.updateMatrixWorld();sea.mesh.position.set(cam.position.x,sea.y,cam.position.z);sea.mesh.updateMatrixWorld();env.follow(S.p,S.f,cam.position.y);
  let c=-999;for(let j=0;j<9;j++)c=Math.max(c,-coast(cam.position.x+(j%3-1)*420,cam.position.z+((j/3|0)-1)*420));const on=q.ref&&cam.position.y<240&&c>-40;if(!on||rf++%2===0||!sea.u.uRk.value)sea.reflect(r,scene,cam,on,[pts,world.lamps]);
  post.render(scene,cam,dt)}
 // first tiles before showing the start button
 step(.016);camera(.016);for(let n=0;n<400;n++){city.update(S.p,S.f);if(city.pending<(qp.has('t')?1:12)&&n>3)break;$('lt').textContent='يبني المدينة حول الصقر…';await new Promise(f=>setTimeout(f,40))}
 $('bar').hidden=true;$('lt').textContent='';$('go').hidden=false;$('load').classList.add('ready');lt=performance.now();
 $('go').onclick=()=>{started=1;inp.ox=inp.oy=0;$('load').hidden=true;$('hud').hidden=false;try{snd.start()}catch{}snd.cry();toast('حلّق واكتشف المنطقة','عصا التحكم يسار · «رفرفة» للسرعة · «انقضاض» للصيد',5200)};
 window.G={S,cam,setT,TIMES,fly,ex,city,world,sea,post,env,r,U,map,inp,fal,q,snap:()=>{snap=1;post.ok=0},
  shot(dt=.016){tickTime(dt);r.info.reset();draw(dt)},begin(){$('go').onclick()}};
 if(!qp.has('t'))requestAnimationFrame(frame)}
boot().catch(e=>{console.error(e);fail('تعذّر تحميل اللعبة. تأكد من الاتصال وحدّث الصفحة.')});
