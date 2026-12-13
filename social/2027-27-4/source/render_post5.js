const {chromium}=require('playwright');const path=require('path');const fs=require('fs');
const dir=process.argv[2],mode=process.argv[3]||'full',W=5;
(async()=>{const b=await chromium.launch();const out=path.join(dir,'f2');fs.mkdirSync(out,{recursive:true});
 const N=450,SUB=4;const jobs=[];for(let i=0;i<N;i++)for(let j=0;j<SUB;j++)jobs.push([i,j]);
 const prev=mode==='preview'?[0.8,1.9,2.1,2.7,4.9,5.5,6.6,9.0,9.6,10.2,11.5,14.5]:null;
 async function worker(w){const p=await b.newPage({viewport:{width:1080,height:1620}});p.on('pageerror',e=>console.log('ERR',e.message));
  await p.goto('file://'+path.join(dir,'scene_v2.html'));await p.waitForFunction(()=>typeof RIG!=='undefined');await p.evaluate(()=>RIG.ready().then(()=>setT(0)));await p.evaluate(async()=>{await document.fonts.load('900 40px Heebo');await document.fonts.load('800 40px Heebo');await document.fonts.load('400 40px Heebo');await document.fonts.ready});await p.waitForTimeout(300);
  const el=await p.$('#stage');
  if(prev){for(let q=w;q<prev.length;q+=W){const t=prev[q];await p.evaluate(t=>setT(t),t);await el.screenshot({path:path.join(dir,`p2_${t}.jpg`),type:'jpeg',quality:85});}return;}
  for(let q=w;q<jobs.length;q+=W){const [i,j]=jobs[q];await p.evaluate(t=>setT(t),i/30+j/240);
   await el.screenshot({path:path.join(out,`f${String(i*SUB+j).padStart(5,'0')}.jpg`),type:'jpeg',quality:94});}}
 await Promise.all([...Array(W)].map((_,w)=>worker(w)));await b.close();})();
