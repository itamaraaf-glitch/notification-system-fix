const {chromium}=require('playwright');const path=require('path');const fs=require('fs');
const dir=process.argv[2],mode=process.argv[3]||'full',W=+(process.argv[4]||4);
(async()=>{const b=await chromium.launch();const out=path.join(dir,'v2f');fs.mkdirSync(out,{recursive:true});
 const N=450,SUB=4;const jobs=[];for(let i=0;i<N;i++)for(let j=0;j<SUB;j++)jobs.push([i,j]);
 const prev=mode==='preview'?[0.2,1.25,1.4,2.5,3.9,5.6,6.5,7.4,8.6,9.8,10.3,10.85,12.5]:null;
 async function worker(w){const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>console.log('ERR',e.message));
  await p.goto('file://'+path.join(dir,'screen_v2.html'));
  await p.evaluate(async()=>{await document.fonts.load('430px Arch');await document.fonts.load('800 40px Heb');await document.fonts.load('900 40px Heb');await document.fonts.load('italic 100px Serif');await document.fonts.load('800 20px Mono');await document.fonts.ready;dots=[];buildDots();});
  const el=await p.$('#scr');
  if(prev){for(let q=w;q<prev.length;q+=W){const t=prev[q];await p.evaluate(t=>setT(t),t);await el.screenshot({path:path.join(dir,`v2pv_${t}.jpg`),type:'jpeg',quality:85});}return;}
  for(let q=w;q<jobs.length;q+=W){const [i,j]=jobs[q];const t=i/30+j/240;await p.evaluate(t=>setT(t),t);
   await el.screenshot({path:path.join(out,`f${String(i*SUB+j).padStart(5,'0')}.jpg`),type:'jpeg',quality:94});}}
 await Promise.all([...Array(W)].map((_,w)=>worker(w)));await b.close();})();
