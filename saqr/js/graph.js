import {CX,CZ,HS} from './env.js';
export class Graph{
 constructor(buf){const h=new Int32Array(buf,0,2),n=this.n=h[0],m=this.m=h[1];const p=new Int32Array(buf,8,n*2);this.x=new Float32Array(n);this.z=new Float32Array(n);for(let i=0;i<n;i++){this.x[i]=p[i*2]/5;this.z[i]=p[i*2+1]/5}
  this.e=new Int32Array(buf,8+n*8,m*2);const a=new Uint8Array(buf,8+n*8+m*8,m*2);this.c=new Uint8Array(m);this.w=new Float32Array(m);this.main=new Uint8Array(m);this.L=new Float32Array(m);const d=new Int32Array(n+1);
  for(let i=0;i<m;i++){this.c[i]=a[i*2]&7;this.main[i]=a[i*2]>>3;this.w[i]=a[i*2+1]/4;const u=this.e[i*2],v=this.e[i*2+1];this.L[i]=Math.hypot(this.x[u]-this.x[v],this.z[u]-this.z[v]);d[u+1]++;d[v+1]++}
  for(let i=0;i<n;i++)d[i+1]+=d[i];this.off=d;const f=d.slice(),A=this.adj=new Int32Array(m*2);for(let i=0;i<m;i++){A[f[this.e[i*2]]++]=i;A[f[this.e[i*2+1]]++]=i}
  this.G=100;this.grid=new Map();for(let i=0;i<m;i++){const u=this.e[i*2],v=this.e[i*2+1],s=Math.max(1,Math.ceil(this.L[i]/60));let l=-1;for(let k=0;k<=s;k++){const q=this.key(this.x[u]+(this.x[v]-this.x[u])*k/s,this.z[u]+(this.z[v]-this.z[u])*k/s);if(q!==l){l=q;let g=this.grid.get(q);if(!g)this.grid.set(q,g=[]);if(g[g.length-1]!==i)g.push(i)}}}
  this.gs=new Float32Array(n);this.from=new Int32Array(n);this.st=new Int32Array(n);this.run=0}
 key(x,z){return Math.floor((x-CX+HS)/this.G)+Math.floor((z-CZ+HS)/this.G)*1000}
 near(x,z,r){const o=new Set(),k=Math.ceil(r/this.G);for(let a=-k;a<=k;a++)for(let b=-k;b<=k;b++){const g=this.grid.get(this.key(x+a*this.G,z+b*this.G));if(g)for(const i of g)o.add(i)}return[...o]}
 other(e,n){return this.e[e*2]===n?this.e[e*2+1]:this.e[e*2]}
 pt(e,a,s){const b=this.other(e,a),t=s/this.L[e];return[this.x[a]+(this.x[b]-this.x[a])*t,this.z[a]+(this.z[b]-this.z[a])*t,(this.x[b]-this.x[a])/this.L[e],(this.z[b]-this.z[a])/this.L[e]]}
 onRoad(x,z,p=0){for(const e of this.near(x,z,20)){const u=this.e[e*2],v=this.e[e*2+1],dx=this.x[v]-this.x[u],dz=this.z[v]-this.z[u],t=Math.max(0,Math.min(1,((x-this.x[u])*dx+(z-this.z[u])*dz)/(dx*dx+dz*dz||1)));if(Math.hypot(this.x[u]+dx*t-x,this.z[u]+dz*t-z)<this.w[e]/2+p)return true}return false}
 snap(x,z,r=150,ok=()=>true){let b=null,bd=1e9;for(const e of this.near(x,z,r)){if(!this.main[e]||!ok(e))continue;const u=this.e[e*2],dx=this.x[this.e[e*2+1]]-this.x[u],dz=this.z[this.e[e*2+1]]-this.z[u],L=this.L[e];if(L<.5)continue;const s=Math.max(0,Math.min(1,((x-this.x[u])*dx+(z-this.z[u])*dz)/L/L)),d=Math.hypot(this.x[u]+dx*s-x,this.z[u]+dz*s-z);if(d<bd){bd=d;b={e,a:u,s:s*L,d}}}return b||(r<1600?this.snap(x,z,r*3,ok):null)}
 // A* ; returns points from start to goal
 route(x0,z0,x1,z1,cap=60000){const A=this.snap(x0,z0),B=this.snap(x1,z1);if(!A||!B)return null;const S=++this.run,g=this.gs,F=this.from,st=this.st,goal=[this.e[B.e*2],this.e[B.e*2+1]],hp=[];const h=n=>Math.hypot(this.x[n]-x1,this.z[n]-z1);
  const push=(f,n)=>{let i=hp.length;hp.push([f,n]);while(i){const p=i-1>>1;if(hp[p][0]<=f)break;hp[i]=hp[p];i=p}hp[i]=[f,n]},pop=()=>{const r=hp[0],l=hp.pop();if(hp.length){let i=0;for(;;){let c=i*2+1;if(c>=hp.length)break;if(c+1<hp.length&&hp[c+1][0]<hp[c][0])c++;if(hp[c][0]>=l[0])break;hp[i]=hp[c];i=c}hp[i]=l}return r};
  for(const n of[this.e[A.e*2],this.e[A.e*2+1]]){g[n]=Math.hypot(this.x[n]-x0,this.z[n]-z0);F[n]=-1;st[n]=S;push(g[n]+h(n),n)}
  let end=-1;while(hp.length&&cap--){const[f,n]=pop();if(f>g[n]+h(n)+.01)continue;if(n===goal[0]||n===goal[1]){end=n;break}for(let k=this.off[n];k<this.off[n+1];k++){const e=this.adj[k],o=this.other(e,n),c=this.c[e],w=this.L[e]*(c<=1?(this.e[e*2]===n?.9:2.6):c===4?1.5:1.05),d=g[n]+w;if(st[o]!==S||d<g[o]-.01){st[o]=S;g[o]=d;F[o]=n;push(d+h(o),o)}}}
  if(end<0)return null;const P=[[x1,z1]];for(let n=end;n>=0;n=F[n])P.push([this.x[n],this.z[n]]);P.push([x0,z0]);return P.reverse()}
}
export class Names{constructor(L){this.g=new Map();for(const[n,p]of L)for(let i=0;i<p.length-2;i+=2){const a=[p[i],p[i+1],p[i+2],p[i+3],n],L=Math.hypot(a[2]-a[0],a[3]-a[1]),s=Math.ceil(L/90);let l;for(let k=0;k<=s;k++){const q=Math.floor((a[0]+(a[2]-a[0])*k/s)/100)+Math.floor((a[1]+(a[3]-a[1])*k/s)/100)*1000;if(q===l)continue;l=q;if(!this.g.has(q))this.g.set(q,[]);this.g.get(q).push(a)}}}
 at(x,z,r=45){let b=null,bd=r;for(let i=-1;i<2;i++)for(let j=-1;j<2;j++)for(const a of this.g.get(Math.floor(x/100)+i+(Math.floor(z/100)+j)*1000)||[]){const dx=a[2]-a[0],dz=a[3]-a[1],t=Math.max(0,Math.min(1,((x-a[0])*dx+(z-a[1])*dz)/(dx*dx+dz*dz||1))),d=Math.hypot(a[0]+dx*t-x,a[1]+dz*t-z);if(d<bd){bd=d;b=a[4]}}return b}}
