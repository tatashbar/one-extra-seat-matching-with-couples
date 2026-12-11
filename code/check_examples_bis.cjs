'use strict';
const assert=require('node:assert/strict');
const {small,disjoint}=require('./instances.json');
const verify=(I,d,cut=true)=>{const {q,H,C,S}=I;
const D=[...C.map(c=>[c.c,c.o.map(p=>p.slice())]),...S.map(s=>[[s.d],s.o.map(h=>[h])])];
const hs=H.length;
const ranks=H.map(row=>Object.fromEntries(row.map((p,t)=>[p,t])));
const better=(h,a,b)=>ranks[h][a]<ranks[h][b];
const out={};
function check(cap){
 let examined=0, stable=[], hits={}, feasible=0;
 function leaf(ch){
  examined++; const at=Array.from({length:hs},()=>[]), loc={};
  for (let t=0;t<D.length;t++) if (ch[t]<D[t][1].length) for(let j=0;j<D[t][0].length;j++){const p=D[t][0][j],h=D[t][1][ch[t]][j];loc[p]=h;at[h].push(p)}
  if(at.some((row,h)=>row.length>cap[h])) return;
  feasible++;
  const vacancy=cap.map((v,h)=>v-at[h].length);
  const accept=(a,h)=>loc[a]===h||vacancy[h]>0||at[h].some(b=>better(h,a,b));
  for(let t=0;t<D.length;t++)for(let o=0;o<ch[t];o++){
   const [P,O]=D[t], [a,b]=P, [h,g]=O[o];
   let hit=false, kind;
   if(P.length===1){hit=accept(a,h);kind='S1'}
   else if(h!==g){hit=accept(a,h)&&accept(b,g);kind='S2'}
   else{const lower=at[h].filter(z=>better(h,a,z)&&better(h,b,z));
        const incumbent=loc[a]===h||loc[b]===h;
        const paired=lower.some(z=>C.some(c=>c.c.includes(z)&&c.c.every(p=>loc[p]===h)));
        hit=vacancy[h]>=2||(vacancy[h]===1&&(incumbent||lower.length>=1))||
           (vacancy[h]===0&&((incumbent&&lower.length>=1)||paired||lower.length>=2));kind='S3';}
   if(hit){hits[kind]=(hits[kind]??0)+1;return}
  }
  stable.push(ch.slice());
 }
 function go(ch){if(ch.length===D.length)return leaf(ch);for(let o=0;o<=D[ch.length][1].length;o++)go([...ch,o]);}
 go([]);out[cap.join(',')]={examined,feasible,stable,hits};
}
function cs(cap){if(cap.length===q.length)return check(cap);const h=cap.length;for(let x=Math.max(0,q[h]-(cut?d:0));x<=q[h]+d;x++)cs([...cap,x]);}cs([]);return out;};
for (const [name,I,counts] of [['small',small,[10,13,15,20]],['disjoint',disjoint,[11,16,16,23,16,22,23,33,16,23,22,33,23,33,33,49]]]) {
 const r=verify(I,1,false); assert.deepEqual(Object.values(r).map(x=>x.feasible),counts); assert.ok(Object.values(r).every(x=>!x.stable.length)); console.log(name+': '+counts.length+' quotas; '+counts.reduce((a,b)=>a+b,0)+' feasible assignments and zero stable');
}
assert.ok(verify(small,2,false)['2,4'].stable.some(x=>x.join(',')==='1,1,1'));
assert.ok(verify(small,1,true)['3,1'].stable.some(x=>x.join(',')==='0,0,2'));
assert.ok(verify(disjoint,2,false)['1,1,1,3'].stable.some(x=>x.join(',')==='0,0,0,2'));
assert.ok(verify(disjoint,1,true)['0,1,1,2'].stable.some(x=>x.join(',')==='2,2,1,2'));
console.log('four positive controls passed');
