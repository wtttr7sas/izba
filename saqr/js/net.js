// Play together: private rooms, device to device (WebRTC). One player hosts, everyone else connects to him.
// Only positions, vehicles and a few fixed phrases travel; every value that arrives is checked before use.
const PRE='sharqiya-v1-',ABC='ABCDEFGHJKMNPQRSTUVWXYZ23456789',MAX=8,HZ=80;
const num=(v,a,b,d=0)=>typeof v==='number'&&isFinite(v)?Math.max(a,Math.min(b,v)):d,ang=a=>Math.atan2(Math.sin(a),Math.cos(a));
export const COLORS=['#ff5a36','#2b9df0','#29b765','#f2b01e','#b05cf0','#ef4f9b','#19b7b0','#a0785a'];
export class Net{
 constructor(h){this.h=h;this.R=new Map();this.state='off';this.code='';this.id=0;this.conns=new Map();this.last=new Map();this.seen=new Map()}
 get on(){return this.state==='on'}
 lib(){return this._l||=new Promise((ok,no)=>{const s=document.createElement('script');s.src='lib/peerjs.min.js';s.onload=ok;s.onerror=()=>{this._l=null;no(Error('lib'))};document.head.append(s)})}
 opt(){const p=new URLSearchParams(location.search).get('ps');return location.hostname==='localhost'&&p?{host:'localhost',port:+p,path:'/',secure:false}:{}}
 set(s,m=''){this.state=s;this.h.status(s,m)}
 async create(code){this.stop(1);const c=this.code=code||Array.from(crypto.getRandomValues(new Uint8Array(5)),v=>ABC[v%ABC.length]).join('');this.set('wait','ينشئ الغرفة…');try{await this.lib()}catch{return this.set('off','تعذّر تحميل ملف الاتصال')}
  return new Promise(ok=>{const p=this.peer=new Peer(PRE+c,this.opt());let done=0;const fin=v=>{if(!done){done=1;clearTimeout(t);ok(v)}},t=setTimeout(()=>{if(!done){this.fail('الخدمة ما ردت. تأكد من الإنترنت وجرّب مرة ثانية');fin(false)}},15000);
   p.on('open',()=>{this.host=true;this.id=0;this.nid=1;this.begin();fin(true)});p.on('connection',c=>this.accept(c));p.on('disconnected',()=>{if(this.peer===p&&!p.destroyed)setTimeout(()=>{try{p.reconnect()}catch{}},1500)});
   p.on('error',e=>{if(this.peer!==p)return;if(!done){fin(false);if(!this.rec)this.fail(e.type==='unavailable-id'?'الرمز مستخدم، جرّب مرة ثانية':'تعذّر الاتصال: '+this.why(e))}})})}
 why(e){return{'browser-incompatible':'المتصفح ما يدعمه',network:'الإنترنت',"peer-unavailable":'ما فيه غرفة بهذا الرمز','server-error':'الخدمة مشغولة','socket-error':'الإنترنت'}[e.type]||'جرّب مرة ثانية'}
 async join(code){this.stop(1);code=(code||'').toUpperCase().replace(/[^A-Z0-9]/g,'').slice(0,5);if(code.length!==5)return this.set('off','الرمز 5 خانات');this.code=code;this.set('wait','يدخل الغرفة…');try{await this.lib()}catch{return this.set('off','تعذّر تحميل ملف الاتصال')}
  return new Promise(ok=>{const p=this.peer=new Peer(this.opt());let done=0;const fin=v=>{if(!done){done=1;clearTimeout(t);ok(v)}},t=setTimeout(()=>{if(!done){if(!this.rec)this.fail('ما قدر يوصل للغرفة. جرّبوا شبكة ثانية (واي فاي بدل البيانات أو العكس)');fin(false)}},20000);
   p.on('error',e=>{if(this.peer!==p||done)return;fin(false);if(!this.rec)this.fail(this.why(e))});
   p.on('open',()=>{const c=this.up=p.connect(PRE+code,{reliable:true,serialization:'json'});c.on('data',m=>{if(this.peer!==p||!m||typeof m!=='object')return;this.heard=performance.now();if(m.t==='hi'){this.host=false;this.id=num(m.id,1,999);this.first=!this.rec;this.begin();fin(true)}else if(m.t==='full'){fin(false);this.fail('الغرفة مليانة (8 لاعبين)')}else if(m.t==='s')this.snap(m.P);else if(m.t==='e')this.event(m)});c.on('close',()=>{if(this.peer===p&&this.on)this.lost()})})})}
 fail(m){this.stop(1);this.set('off',m)}
 begin(){this.rec=0;this.heard=performance.now();clearInterval(this.tm);this.tm=setInterval(()=>this.pulse(),HZ);this.set('on')}
 accept(c){c.on('open',()=>{if(this.conns.size>=MAX-1){c.send({t:'full'});return setTimeout(()=>c.close(),400)}const id=this.nid++;this.conns.set(id,c);this.seen.set(id,performance.now());c.send({t:'hi',id});c.on('data',m=>{if(!m||typeof m!=='object')return;this.seen.set(id,performance.now());if(m.t==='u')this.last.set(id,m.s);else if(m.t==='e'){m.f=id;this.event(m);this.cast(m,id)}});c.on('close',()=>this.drop(id));c.on('error',()=>this.drop(id))})}
 drop(id){const c=this.conns.get(id);if(!c)return;this.conns.delete(id);this.last.delete(id);this.seen.delete(id);try{c.close()}catch{}this.gone(id)}
 cast(m,not){for(const[id,c]of this.conns)if(id!==not&&c.open)c.send(m)}
 send(m){if(!this.on)return;m.t='e';if(this.host){m.f=0;this.cast(m)}else if(this.up?.open)this.up.send(m)}
 pulse(){const me=this.h.me(),now=performance.now();if(this.host){for(const[id,t]of this.seen)if(now-t>15000)this.drop(id);if(!this.conns.size)return;const P={0:me};for(const[id,s]of this.last)P[id]=s;this.cast({t:'s',P});this.snap(P)}else{if(this.up?.open&&!(this.up.bufferSize>20))this.up.send({t:'u',s:me});if(now-this.heard>12000)this.lost()}}
 // host left: the first one in line opens the same room again, the rest come back to it
 async lost(){if(this.rec)return;const code=this.code,ids=[...this.R.keys()].filter(i=>i!==0).concat(this.id).sort((a,b)=>a-b),rank=ids.indexOf(this.id);this.clear();clearInterval(this.tm);this.rec=1;this.set('wait','صاحب الغرفة طلع، يعيد الاتصال…');const tok=this.tok=(this.tok||0)+1;for(let k=0;k<7;k++){await new Promise(r=>setTimeout(r,rank===0?900+k*900:2600+rank*500));if(this.tok!==tok)return;this.rec=1;const ok=rank===0||k>3?await this.create(code):await this.join(code);if(this.tok!==tok)return;if(ok)return;this.rec=1}this.rec=0;this.fail('انتهت الغرفة')}
 stop(q){if(!this.rec)this.tok=(this.tok||0)+1;clearInterval(this.tm);const p=this.peer;this.peer=null;this.up=null;for(const c of this.conns.values())try{c.close()}catch{}this.conns.clear();this.last.clear();this.seen.clear();try{p?.destroy()}catch{}this.clear();this.host=false;if(!q){this.rec=0;this.code='';this.set('off')}}
 clear(){for(const id of[...this.R.keys()])this.gone(id)}
 gone(id){const r=this.R.get(id);if(!r)return;this.R.delete(id);if(r.o)this.h.unveh(r);this.h.left(r)}
 snap(P){if(!P||typeof P!=='object')return;const now=performance.now();let n=0;for(const k of Object.keys(P)){const id=+k,s=P[k];if(!Number.isInteger(id)||id===this.id||!s||typeof s!=='object'||++n>MAX)continue;let r=this.R.get(id);const x=num(s.x,-25000,25000),y=num(s.y,-5,1300),z=num(s.z,-25000,25000);if(!r){r={id,x,y,z,yaw:num(s.a,-1e4,1e4),ct:0,c:'idle',col:COLORS[id%8],pi:0,ro:0};this.R.set(id,r);r.n=String(s.n||'لاعب').slice(0,12);this.h.came(r)}
   r.n=String(s.n||'لاعب').slice(0,12);r.tx=x;r.ty=y;r.tz=z;r.ta=num(s.a,-1e4,1e4);r.v=num(s.v,-130,130);r.sl=num(s.l,-60,60);r.k=num(s.k,0,8)|0;r.at=now;if(this.h.clip(s.c)&&s.c!==r.c){r.c=s.c;r.ct=num(s.ct,0,60)}r.hp=num(s.h,0,100,100);r.ps=Number.isInteger(s.q)?s.q:-1;const w=s.w;if(w&&typeof w==='object'&&this.h.type(w.t)){r.w={t:w.t,c:num(w.c,0,0xffffff,0xffffff)|0,p:num(w.p,-1.6,1.6),r:num(w.r,-1.6,1.6),s:num(w.s,-1,1),k:num(w.k,0,1),d:w.d?1:0}}else r.w=null}
  for(const[id,r]of this.R)if(!(id in P))this.gone(id);if(this.first&&this.R.has(0)){this.first=0;this.h.arrive(this.R.get(0))}}
 event(m){const f=this.R.get(num(m.f??0,0,999)|0);if(!f)return;const now=performance.now();f.ev=(f.ev||[]).filter(t=>now-t<2000);if(f.ev.length>12)return;f.ev.push(now);this.h.event(f,m)}
 update(dt){for(const r of this.R.values()){const age=Math.min(.35,(performance.now()-r.at)/1000),fx=Math.sin(r.ta),fz=-Math.cos(r.ta),x=r.tx+(fx*r.v-fz*r.sl)*age,z=r.tz+(fz*r.v+fx*r.sl)*age,k=1-Math.exp(-dt*11);if(Math.hypot(x-r.x,z-r.z)>45){r.x=x;r.y=r.ty;r.z=z;r.yaw=r.ta}r.x+=(x-r.x)*k;r.y+=(r.ty-r.y)*k;r.z+=(z-r.z)*k;r.yaw+=ang(r.ta-r.yaw)*k;this.h.show(r,dt)}}
}
