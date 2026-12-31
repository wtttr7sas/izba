// Worker: turns footprints and road lines into render-ready geometry, one 500 m tile at a time.
const CX=-500,CZ=-1000,H=20000,CS=1000;
let B,Bi,R,Ri;
const PAL=[[.90,.84,.74],[.93,.91,.86],[.84,.76,.64],[.78,.70,.60],[.95,.92,.84],[.88,.80,.70],[.74,.68,.60],[.86,.83,.78],[.92,.86,.72],[.80,.74,.68]].map(c=>c.map(v=>v**2.2));
const rnd=(s=>()=>{s=(s*1664525+1013904223)>>>0;return s/4294967296});
function index(buf){const h=new Int32Array(buf,0,1),n=h[0],a=new Int32Array(buf,4,n*4),m=new Map(),body=4+n*16;
  for(let i=0;i<n;i++)m.set(a[i*4]+a[i*4+1]*100,[a[i*4+2],a[i*4+3]]);return[new Int16Array(buf,body),m]}
class Mesh{constructor(){this.p=[];this.n=[];this.c=[];this.f=[];this.i=[];this.k=0}
  v(x,y,z,nx,ny,nz,c,u,w,t,s){this.p.push(x,y,z);this.n.push(nx*127,ny*127,nz*127,0);this.c.push(c[0]*255,c[1]*255,c[2]*255,255);this.f.push(u,w,t,s);return this.k++}
  quad(a,b,c,d,n,col,t=0,s=0){const k=this.k;for(const q of[a,b,c,d])this.v(q[0],q[1],q[2],n[0],n[1],n[2],col,0,0,t,s);this.i.push(k,k+1,k+2,k,k+2,k+3)}
  out(){return{p:new Float32Array(this.p),n:new Int8Array(this.n),c:new Uint8Array(this.c),f:new Float32Array(this.f),i:this.k>65535?new Uint32Array(this.i):new Uint16Array(this.i)}}}
const area=(a,b,c)=>(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]);
function ears(P){const n=P.length,o=[],id=[...Array(n).keys()];let g=0;
  while(id.length>3&&g++<900){let ok=false;
    for(let k=0;k<id.length;k++){const a=id[(k+id.length-1)%id.length],b=id[k],c=id[(k+1)%id.length];
      if(area(P[a],P[b],P[c])<=1e-4)continue;let hit=false;
      for(const q of id)if(q!==a&&q!==b&&q!==c&&area(P[a],P[b],P[q])>=0&&area(P[b],P[c],P[q])>=0&&area(P[c],P[a],P[q])>=0){hit=true;break}
      if(!hit){o.push(a,b,c);id.splice(k,1);ok=true;break}}
    if(!ok)id.splice(0,1)}
  if(id.length===3)o.push(...id);return o}
const inside=(P,x,z)=>{let r=false;for(let i=0,j=P.length-1;i<P.length;j=i++)if((P[i][1]>z)!==(P[j][1]>z)&&x<(P[j][0]-P[i][0])*(z-P[i][1])/(P[j][1]-P[i][1])+P[i][0])r=!r;return r};
function obox(m,x,z,y0,y1,w,d,a,col,t=0,s=0){const c=Math.cos(a),q=Math.sin(a),P=[[-w,-d],[w,-d],[w,d],[-w,d]].map(([u,v])=>[x+u*c-v*q,z+u*q+v*c]);
  for(let i=0;i<4;i++){const A=P[i],b=P[(i+1)%4],dx=b[0]-A[0],dz=b[1]-A[1],l=Math.hypot(dx,dz);m.quad([b[0],y0,b[1]],[A[0],y0,A[1]],[A[0],y1,A[1]],[b[0],y1,b[1]],[dz/l,0,-dx/l],col,t,s)}
  m.quad([P[3][0],y1,P[3][1]],[P[2][0],y1,P[2][1]],[P[1][0],y1,P[1][1]],[P[0][0],y1,P[0][1]],[0,1,0],col,20,s)}
function cyl(m,x,z,y0,y1,r,col,n=8){const k=m.k;for(let i=0;i<=n;i++){const a=i/n*6.2832,c=Math.cos(a),s=Math.sin(a);m.v(x+c*r,y0,z+s*r,c,0,s,col,0,0,0,0);m.v(x+c*r,y1,z+s*r,c,0,s,col,0,0,0,0)}
  for(let i=0;i<n;i++)m.i.push(k+i*2,k+i*2+1,k+i*2+3,k+i*2,k+i*2+3,k+i*2+2);
  const t=m.v(x,y1+r*.25,z,0,1,0,col,0,0,20,0);for(let i=0;i<=n;i++){const a=i/n*6.2832;m.v(x+Math.cos(a)*r,y1,z+Math.sin(a)*r,0,1,0,col,0,0,20,0)}for(let i=0;i<n;i++)m.i.push(t,t+i+2,t+i+1)}
const WH=[.8,.8,.78],BK=[.02,.02,.025],MT=[.45,.47,.48],BL=[.12,.25,.45];
function buildings(tx,tz,lod){const m=new Mesh(),ix=tx>>1,iz=tz>>1,e=Bi.get(ix+iz*100);if(!e)return null;
  const x0=CX-H+(ix+.5)*CS,z0=CZ-H+(iz+.5)*CS,ox=CX-H+(tx+.5)*500,oz=CZ-H+(tz+.5)*500;let o=e[1];
  for(let b=0;b<e[0];b++){const w=B[o]&65535,t=w&15,n=w>>4,h=(B[o+1]&65535)/10;o+=2;let sx=0,sz=0;const P=[];
    for(let i=0;i<n;i++){const x=B[o++]/10,z=B[o++]/10;sx+=x;sz+=z;P.push([x+x0-ox,z+z0-oz])}
    if(t===7)continue;if((sx/n>=0?1:0)!==(tx&1)||(sz/n>=0?1:0)!==(tz&1))continue;
    const seed=((Math.abs(sx*13.7+sz*7.3+b*3.1)*10|0)%9973)/9973,rr=rnd((seed*1e6|0)+b);let col=PAL[(seed*997|0)%PAL.length];
    if(t===2)col=rr()<.5?[.60,.63,.64]:[.72,.66,.55];if(t===5)col=[.62,.68,.72];if(t===1)col=[.84,.80,.70];
    const fl=Math.max(1,Math.round(h/3.5)),flat=t===3||h<3;
    let A=0;for(let i=0;i<n;i++){const a=P[i],c=P[(i+1)%n];A+=a[0]*c[1]-c[0]*a[1]}A=Math.abs(A/2);
    const par=lod===0&&!flat&&t!==2&&t!==7?.7+seed*.5:0;let best=0,ang=0;
    for(let i=0;i<n;i++){const a=P[i],c=P[(i+1)%n],dx=c[0]-a[0],dz=c[1]-a[1],l=Math.hypot(dx,dz);if(l<.05)continue;if(l>best){best=l;ang=Math.atan2(dz,dx)}
      const N=[dz/l,0,-dx/l],nb=l<2.4?0:Math.max(1,Math.round(l/4)),ty=flat||!nb?9:t,s=Math.floor(seed*500)+(i*17%97)/100,k=m.k;
      m.v(c[0],-2.5,c[1],...N,col,0,-2.5/3.5,ty,s);m.v(a[0],-2.5,a[1],...N,col,nb,-2.5/3.5,ty,s);m.v(a[0],h,a[1],...N,col,nb,fl,ty,s);m.v(c[0],h,c[1],...N,col,0,fl,ty,s);m.i.push(k,k+1,k+2,k,k+2,k+3);
      if(par){m.quad([c[0],h,c[1]],[a[0],h,a[1]],[a[0],h+par,a[1]],[c[0],h+par,c[1]],N,col,9,s)}}
    const rc=t===2?[.62,.64,.66]:[.62+seed*.16,.58+seed*.14,.50+seed*.12],k=m.k;for(const q of P)m.v(q[0],h,q[1],0,1,0,rc,0,0,t===2?21:20,seed);
    for(const q of(T=>{const r=[];for(let i=0;i<T.length;i+=3)r.push(T[i],T[i+2],T[i+1]);return r})(ears(P)))m.i.push(k+q);
    if(par&&n<60){ // parapet cap
      const I=P.map((p,i)=>{const a=P[(i+n-1)%n],c=P[(i+1)%n];let ax=p[0]-a[0],az=p[1]-a[1],bx=c[0]-p[0],bz=c[1]-p[1],la=Math.hypot(ax,az)||1,lb=Math.hypot(bx,bz)||1;
        let nx=-az/la-bz/lb,nz=ax/la+bx/lb;const l=Math.hypot(nx,nz)||1;nx/=l;nz/=l;const f=Math.min(2,1/Math.max(.35,nx*-az/la+nz*ax/la))*.22;return[p[0]+nx*f,p[1]+nz*f]});
      for(let i=0;i<n;i++){const a=P[i],c=P[(i+1)%n],d=I[(i+1)%n],e2=I[i],y=h+par;m.quad([c[0],y,c[1]],[a[0],y,a[1]],[e2[0],y,e2[1]],[d[0],y,d[1]],[0,1,0],col,20,seed);
        const dx=c[0]-a[0],dz=c[1]-a[1],l=Math.hypot(dx,dz)||1;m.quad([e2[0],h,e2[1]],[d[0],h,d[1]],[d[0],y,d[1]],[e2[0],y,e2[1]],[-dz/l,0,dx/l],col,9,seed)}}
    if(lod===0&&!flat&&A>55&&t!==1){let q=0,cx=0,cz=0;for(const p of P){cx+=p[0]/n;cz+=p[1]/n}const R0=Math.sqrt(A)*.36;
      const spot=()=>{for(let g=0;g<7;g++){const x=cx+(rr()*2-1)*R0,z=cz+(rr()*2-1)*R0;if(inside(P,x,z)&&inside(P,x+1.6,z)&&inside(P,x-1.6,z)&&inside(P,x,z+1.6)&&inside(P,x,z-1.6))return[x,z]}};
      if(t!==2){const s=A>90&&spot();if(s)obox(m,s[0],s[1],h,h+2.7,1.5,2.1,ang,col,9,seed);
        for(let c=0;c<Math.min(4,1+A/160);c++){const s=spot();if(s){const r=.62+rr()*.35;cyl(m,s[0],s[1],h+.25,h+1.9,r,rr()<.72?WH:BL)}}
        for(let c=0;c<Math.min(7,A/110);c++){const s=spot();if(s)obox(m,s[0],s[1],h+.15,h+1,.55,.45,ang,WH)}
        if(rr()<.6){const s=spot();if(s){cyl(m,s[0],s[1],h,h+1,.05,MT,4);const a=2.4,k=m.k;m.v(s[0],h+1.2,s[1],.5,.4,.76,WH,0,0,0,0);for(let i=0;i<=8;i++){const b=i/8*6.283,u=Math.cos(b)*.55,v=Math.sin(b)*.55;m.v(s[0]+u*.85-v*.25,h+1.2+v*.8+.05,s[1]+u*-.5-v*.4+.12,.5,.4,.76,WH,0,0,0,0)}for(let i=0;i<8;i++)m.i.push(k,k+1+i,k+2+i)}}}
      else for(let c=0;c<Math.min(14,A/170);c++){const s=spot();if(s)cyl(m,s[0],s[1],h,h+.7,.45,MT,7)}}
  }
  return m.k?m.out():null}
const Y=[.065,.055,.048,.038,.03,.075];
function roads(ix,iz){const e=Ri.get(ix+iz*100);if(!e)return null;let o=e[1];const m=new Mesh(),big=[],lamps=[],lyaw=[];const x0=CX-H+(ix+.5)*CS,z0=CZ-H+(iz+.5)*CS;
  for(let b=0;b<e[0];b++){const w=R[o]&65535,c=w&15,n=w>>4;let W=(R[o+1]&65535)/10;o+=2;const P=[];for(let i=0;i<n;i++)P.push([R[o++]/5,R[o++]/5]);
    if(c===3)W=Math.max(W,7);const pad=c===5?1:c>=4?.4:c===3?1.6:2.4,hw=W/2+pad;let s=0,L=0;for(let i=1;i<n;i++)L+=Math.hypot(P[i][0]-P[i-1][0],P[i][1]-P[i-1][1]);if(L<.5)continue;
    for(let i=0;i<n;i++){const a=P[Math.max(0,i-1)],q=P[i],d=P[Math.min(n-1,i+1)];let ax=q[0]-a[0],az=q[1]-a[1],bx=d[0]-q[0],bz=d[1]-q[1];const la=Math.hypot(ax,az),lb=Math.hypot(bx,bz);if(la){ax/=la;az/=la;s+=la}if(lb){bx/=lb;bz/=lb}
      let nx=-(az+bz),nz=ax+bx;const l=Math.hypot(nx,nz)||1;nx/=l;nz/=l;const f=Math.min(1.8,1/Math.max(.5,la&&lb?Math.abs(nx*-az+nz*ax):1)),g=hw*f,y=Y[c]+(b%7)*.0012,k=m.k,cl=[W/40,Math.min(1,s/12,(L-s)/12)*1,0];
      m.v(q[0]+nx*g,y,q[1]+nz*g,0,1,0,cl,-1,s,c,hw);m.v(q[0]-nx*g,y,q[1]-nz*g,0,1,0,cl,1,s,c,hw);if(i)m.i.push(k-2,k,k-1,k-1,k,k+1)}
    if(c<=2&&L>60)big.push([W,c,P.map(p=>[p[0]+x0,p[1]+z0])]);
    if(c<=1||c===3&&b%3===0){let d=c===3?14:18,a=0,sd=1;for(let i=1;i<n;i++){const p=P[i-1],q=P[i],l=Math.hypot(q[0]-p[0],q[1]-p[1]);while(d<a+l){const t=(d-a)/l,nx=-(q[1]-p[1])/l,nz=(q[0]-p[0])/l;{const k=c===3?1.2:1.95;lamps.push(p[0]+(q[0]-p[0])*t+nx*(W/2+.6-k)*sd,c===3?6.1:9.8,p[1]+(q[1]-p[1])*t+nz*(W/2+.6-k)*sd);lyaw.push(Math.atan2(nx*sd,nz*sd))}sd=-sd;d+=c===3?46:34}a+=l}}}
  if(!m.k)return null;const r=m.out();r.big=big;r.lamps=new Float32Array(lamps);r.lyaw=new Float32Array(lyaw);return r}
onmessage=({data:d})=>{if(d.B){[B,Bi]=index(d.B);[R,Ri]=index(d.R);return}
  const g=d.kind==='r'?roads(d.x,d.z):buildings(d.x,d.z,d.lod);postMessage({id:d.id,g},g?[g.p.buffer,g.n.buffer,g.c.buffer,g.f.buffer,g.i.buffer]:[])};
