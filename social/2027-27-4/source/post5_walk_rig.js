// Vector-leg walk rig for man.png (1024x1536 image space). Pants are near-black, so legs are drawn as
// smooth tapered limbs driven by a gait cycle; the shoe is the real cut-out from the photo.
const RIG=(()=>{
 const D=Math.PI/180,HIP=[500,880],GROUND=1238,LT=188,LS=178;
 const SHOE={ank:[668,1176],p0:-15,heel:[630,1238],toe:[776,1200]};
 const img={};const ready=Promise.all(['upper','F_foot'].map(n=>new Promise(r=>{const i=new Image();i.onload=r;i.src='rig/'+n+'.png';img[n]=i;})));
 const sm=x=>.5-.5*Math.cos(Math.PI*x);
 function key(ks,p){p=((p%1)+1)%1;for(let i=0;i<ks.length-1;i++){const[a,va]=ks[i],[b,vb]=ks[i+1];if(p>=a&&p<=b)return va+(vb-va)*sm((p-a)/(b-a));}return ks.at(-1)[1];}
 const AF=23,AB=21;
 const theta=p=>{p=((p%1)+1)%1;return p<.6?AF-(AF+AB)*(p/.6):-AB+(AF+AB)*(1-Math.pow(1-(p-.6)/.4,2.2));};
 const KNEE=[[0,3],[.12,13],[.38,4],[.58,32],[.68,52],[.8,36],[.95,4],[1,3]];
 const FOOT=[[0,-16],[.09,0],[.42,0],[.6,30],[.7,10],[.86,-10],[1,-16]];
 const rot=(pt,c,a)=>{const s=Math.sin(a),co=Math.cos(a),x=pt[0]-c[0],y=pt[1]-c[1];return[c[0]+x*co-y*s,c[1]+x*s+y*co];};
 function fk(p){const th=theta(p)*D,k=key(KNEE,p)*D,pit=key(FOOT,p)*D;
   const knee=[HIP[0]+LT*Math.sin(th),HIP[1]+LT*Math.cos(th)];const sa=th-k;const ank=[knee[0]+LS*Math.sin(sa),knee[1]+LS*Math.cos(sa)];
   const fr=pit-SHOE.p0*D; // rotation applied to shoe image about its ankle, then moved to ank
   const place=q=>{const r=rot(q,SHOE.ank,fr);return[r[0]-SHOE.ank[0]+ank[0],r[1]-SHOE.ank[1]+ank[1]];};
   return{th,sa,knee,ank,fr,sole:Math.max(place(SHOE.heel)[1],place(SHOE.toe)[1])};}
 function limb(ctx,a,b,wa,wb,ang){const nx=Math.cos(ang),ny=-Math.sin(ang);
   ctx.beginPath();ctx.moveTo(a[0]-nx*wa,a[1]-ny*wa);ctx.lineTo(b[0]-nx*wb,b[1]-ny*wb);ctx.lineTo(b[0]+nx*wb,b[1]+ny*wb);ctx.lineTo(a[0]+nx*wa,a[1]+ny*wa);ctx.closePath();}
 function drawLeg(ctx,L,shade){
   const col=`rgb(${2+shade},${5+shade},${7+shade})`;ctx.fillStyle=col;
   limb(ctx,HIP,L.knee,56,37,L.th);ctx.fill();limb(ctx,L.knee,L.ank,37,31,L.sa);ctx.fill();
   ctx.beginPath();ctx.arc(L.knee[0],L.knee[1],37,0,7);ctx.fill();
   // warm rim light on the back edge (light comes from behind-left, as in the photo)
   ctx.save();ctx.strokeStyle='rgba(255,120,45,.10)';ctx.lineWidth=2;ctx.beginPath();
   const e=(p,w,a)=>[p[0]-Math.cos(a)*w,p[1]+Math.sin(a)*w];const k1=e(L.knee,37,L.th),k2=e(L.knee,37,L.sa);
   ctx.moveTo(...e([HIP[0]+.6*(L.knee[0]-HIP[0]),HIP[1]+.6*(L.knee[1]-HIP[1])],37+.4*(56-37),L.th));ctx.lineTo(...k1);ctx.lineTo(...k2);ctx.lineTo(...e(L.ank,31,L.sa));ctx.stroke();ctx.restore();
   ctx.save();ctx.translate(L.ank[0],L.ank[1]);ctx.rotate(L.fr);ctx.translate(-SHOE.ank[0],-SHOE.ank[1]);ctx.drawImage(img.F_foot,0,0);ctx.restore();}
 function draw(ctx,phase){const F=fk(phase),B=fk(phase+.5);const dy=GROUND-Math.max(F.sole,B.sole);
   ctx.save();const sg=ctx.createRadialGradient(0,0,0,0,0,1);sg.addColorStop(0,'rgba(0,0,0,.55)');sg.addColorStop(1,'rgba(0,0,0,0)');ctx.translate(510,GROUND+4);ctx.scale(230,18);ctx.fillStyle=sg;ctx.beginPath();ctx.arc(0,0,1,0,7);ctx.fill();ctx.restore();
   ctx.save();ctx.translate(0,dy);drawLeg(ctx,B,0);drawLeg(ctx,F,3);
   ctx.save();ctx.translate(HIP[0],HIP[1]);ctx.rotate(0.7*D*Math.sin(4*Math.PI*phase));ctx.translate(-HIP[0],-HIP[1]);ctx.drawImage(img.upper,0,0);ctx.restore();
   ctx.restore();return dy;}
 return{ready:()=>ready,draw};})();
