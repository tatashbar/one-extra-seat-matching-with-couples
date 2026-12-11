'use strict';
const assert=require('node:assert/strict');
const roundCheck=(n,stop=true)=>{
const z=Array(n).fill(0), u=i=>z.map((_,j)=>i===j?1:0), add=(a,b)=>a.map((x,i)=>x+b[i]), sub=(a,b)=>a.map((x,i)=>x-b[i]);
const U=z.map((_,i)=>u(i)), P=[];for(let i=0;i<n;i++)for(let j=i;j<n;j++)P.push(add(U[i],U[j]))
function comb(a,k,p=[],out=[]){if(!k){out.push(p);return out};for(let i=0;i<=a.length-k;i++)comb(a.slice(i+1),k-1,[...p,a[i]],out);return out}
const F=Array.from({length:n+1},(_,d)=> d?[...comb([z,...U],d+1),...comb([z,...P],d+1)].map((r)=>({r,d,cols:r.slice(1).map(v=>sub(v,r[0]))})):[]);
const row=Array.from({length:n},(_,i)=>i), IC=Array.from({length:n+1},(_,d)=>comb(row,d));
function det(a){
 if(!a.length)return 1;if(a.length===1)return a[0][0];
 return a[0].reduce((s,x,i)=>s+(i%2?-1:1)*x*det(a.slice(1).map(r=>r.filter((_,j)=>j!==i))),0)
}
let trials=0,full=0,targets=0, none=null;
function test(p,d){
 trials++;const D=p.flatMap(x=>x.cols);
 let invert;
 for(const s of IC[d]) { const mat=s.map(h=>D.map(v=>v[h])); const p=det(mat);if(p){invert=[s,mat,p];break}}
 if(!invert)return;full++;
 const [s,mat,piv]=invert, den=Math.abs(piv);
 const adj=mat.map((_,i)=>mat.map((_,j)=>((i+j)%2?-1:1)*Math.sign(piv)*det(mat.filter((_,k)=>k!==j).map(r=>r.filter((_,k)=>k!==i)))));
 const lo=z.map((_,h)=>p.reduce((a,g)=>a+Math.min(...g.r.map(v=>v[h])),0));
 const hi=z.map((_,h)=>p.reduce((a,g)=>a+Math.max(...g.r.map(v=>v[h])),0));
 const base=p.reduce((a,g)=>add(a,g.r[0]),z);
 let alloc=[z];for(const g of p)alloc=alloc.flatMap(a=>g.r.map(b=>add(a,b)));
 function qgo(rhs){
   if(rhs.length<d){const h=s[rhs.length];for(let x=lo[h]+1;x<hi[h];x++){qgo([...rhs,x-base[h]]);if(stop&&none)return;}return;}
   const num=adj.map(r=>r.reduce((a,v,j)=>a+v*rhs[j],0));if(num.some(t=>t<=0))return;
   let b=0;for(const g of p){let x=0;for(let j=0;j<g.d;j++)x+=num[b+j];if(x>=den)return;b+=g.d;}
   const prod=z.map((_,h)=>D.reduce((a,c,j)=>a+c[h]*num[j],0));if(prod.some(x=>x%den))return;
   const q=add(base,prod.map(x=>x/den));targets++;
   if(!alloc.some(r=>r.every((x,h)=>Math.abs(x-q[h])<=1)))none={p:p.map(g=>g.r),q,num,den};
 }
 qgo([]);
}
const cat=F.flat();function go(p,d,start){if(d)test(p,d);if(d===n||(stop&&none))return;for(let i=start;i<cat.length;i++){const g=cat[i];if(g.d+d>n)continue;go([...p,g],d+g.d,i);if(stop&&none)return}}go([],0,0);return{n,trials,full,targets,none};};
for(const [n,trials,full,targets] of [[3,5187,2505,554],[4,1289398,455565,99933]]) {
 const r=roundCheck(n); assert.deepEqual(r,{n,trials,full,targets,none:null}); console.log(JSON.stringify(r));
}
