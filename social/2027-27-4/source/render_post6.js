const {chromium}=require('playwright');const path=require('path');const fs=require('fs');
const dir=process.argv[2],mode=process.argv[3]||'full',W=5,DUR=14.0;
(async()=>{const b=await chromium.launch();const out=path.join(dir,'ttf');fs.mkdirSync(out,{recursive:true});
 const N=Math.round(DUR*30),SUB=4;const jobs=[];for(let i=0;i<N;i++)for(let j=0;j<SUB;j++)jobs.push([i,j]);
 const prev=mode==='preview'?[0.9,2.6,3.9,5.6,7.5,8.45,8.75,9.4,10.2,13.5]:null;
 async function worker(w){const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>console.log('ERR',e.message));
  await p.goto('file://'+path.join(dir,'tt.html'));
  await p.evaluate(async()=>{await document.fonts.load('430px Arch');await document.fonts.load('900 40px Heb');await document.fonts.load('800 40px Heb');await document.fonts.load('italic 100px Serif');await document.fonts.load('800 20px Mono');await document.fonts.ready;dots=[];buildDots();});
  const el=await p.$('#scr');
  const go=async t=>{await p.evaluate(t=>TT(t),t);await p.evaluate(()=>{const i=document.getElementById('footimg');return i.complete?0:new Promise(r=>{i.onload=r;i.onerror=r;});});};
  if(prev){for(let q=w;q<prev.length;q+=W){const t=prev[q];await go(t);await el.screenshot({path:path.join(dir,`ttp_${t}.jpg`),type:'jpeg',quality:85});}return;}
  for(let q=w;q<jobs.length;q+=W){const [i,j]=jobs[q];await go(i/30+j/240);
   await el.screenshot({path:path.join(out,`f${String(i*SUB+j).padStart(5,'0')}.jpg`),type:'jpeg',quality:94});}}
 await Promise.all([...Array(W)].map((_,w)=>worker(w)));await b.close();})();
