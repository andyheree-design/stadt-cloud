// Ekipa gangsterska (fikcyjna, bez podobizn). Figurki ruszają się twardo: kiwanie głową, skrzyżowane ręce, rzucanie banknotów.
const A=require('./art.js');const {CAST,PROPS,rr,poly,circ,line,lt,dk,box}=A;const K='#0b0c12',G='#f2b632';
const chain=(g,w=1)=>{g.beginPath();g.moveTo(-12,-41);g.quadraticCurveTo(0,-14,12,-41);g.strokeStyle='#8a5a08';g.lineWidth=4.6*w;g.stroke();g.strokeStyle=G;g.lineWidth=3.1*w;g.setLineDash([3.4,1.4]);g.stroke();g.setLineDash([]);circ(g,0,-24,5,G,K,1);circ(g,-1,-25,1.7,'#fff3b8')};
const bill=(g,x,y,r)=>{g.save();g.translate(x,y);g.rotate(r);g.fillStyle='#3fa35c';g.fillRect(-7,-4,14,8);g.strokeStyle='#1d5c31';g.lineWidth=1;g.strokeRect(-7,-4,14,8);circ(g,0,0,2.4,'#e6f3d8');g.restore()};
function head(g,o){const s=o.skin;
  if(o.head==='mask'){box(g,-15,-26,30,27,'#14151b',5,.12);rr(g,-11,-18,22,8,4);g.fillStyle=s;g.fill()}
  else if(o.head==='hood'){g.beginPath();g.moveTo(-19,3);g.lineTo(-18.5,-20);g.quadraticCurveTo(-13,-34,0,-34);g.quadraticCurveTo(13,-34,18.5,-20);g.lineTo(19,3);g.closePath();g.fillStyle=o.top;g.fill();g.strokeStyle=K;g.lineWidth=1.3;g.stroke();box(g,-12.5,-24,25,24,s,4,0);g.fillStyle='rgba(0,0,0,.42)';g.fillRect(-12.5,-24,25,8)}
  else box(g,-15,-25,30,26,s,3,.13);
  // twarz: surowa
  if(o.glasses){g.fillStyle='#08080b';g.fillRect(-14,-17,28,2.2);rr(g,-12.5,-17,11,7,1.5);g.fill();rr(g,1.5,-17,11,7,1.5);g.fill();line(g,[[-10,-15.4],[-6.5,-12]],'rgba(255,255,255,.55)',1.3);line(g,[[4,-15.4],[7.5,-12]],'rgba(255,255,255,.55)',1.3)}
  else for(const m of[-1,1]){rr(g,6.2*m-3.4,-15.6,6.8,4.6,1.6);g.fillStyle='#fff';g.fill();circ(g,6*m,-13,1.9,'#111');line(g,[[2*m,-15.4],[10.6*m,-18.6]],'#17100c',2.6)}
  if(o.head!=='mask'){if(o.beard){g.beginPath();g.moveTo(-15,-12);g.lineTo(-11,-9);g.quadraticCurveTo(0,-12,11,-9);g.lineTo(15,-12);g.lineTo(14,2);g.quadraticCurveTo(0,10,-14,2);g.closePath();g.fillStyle=o.beard;g.fill()}
    line(g,[[-4.5,-4.6],[4.5,-5.4]],o.beard?'#c98f78':'#5a2b20',1.8);if(o.scar)line(g,[[8,-21],[11,-9]],'#9c4a3c',1.5)}
  if(o.head==='slick'){g.beginPath();g.moveTo(-16,-15);g.lineTo(-16,-25);g.quadraticCurveTo(-6,-35,16,-27);g.lineTo(16,-15);g.lineTo(13,-21);g.lineTo(-12,-21);g.closePath();g.fillStyle='#15100e';g.fill();line(g,[[-10,-27],[10,-26]],'#4a3d38',1.4)}
  if(o.head==='buzz'){rr(g,-15,-27,30,8,[5,5,0,0]);g.fillStyle='#241a16';g.fill()}
  if(o.head==='long'){g.beginPath();g.moveTo(-17,14);g.lineTo(-17,-22);g.quadraticCurveTo(0,-37,17,-22);g.lineTo(17,14);g.lineTo(11,12);g.lineTo(12,-19);g.quadraticCurveTo(0,-23,-12,-19);g.lineTo(-11,12);g.closePath();g.fillStyle='#17110f';g.fill();line(g,[[-3,-4.8],[3,-4.8]],'#c01f3c',2.8)}
  if(o.head==='beanie'){rr(g,-16,-32,32,12,[8,8,1,1]);g.fillStyle=o.cap||'#1b1c23';g.fill();g.strokeStyle=K;g.lineWidth=1.2;g.stroke();rr(g,-17,-23,34,5.4,2);g.fillStyle=lt(o.cap||'#1b1c23',.14);g.fill();g.stroke()}
  if(o.head==='cap'){rr(g,-16,-31,32,10,[7,7,0,0]);g.fillStyle=o.cap||'#111218';g.fill();g.strokeStyle=K;g.lineWidth=1.2;g.stroke();rr(g,-19,-23,30,4.6,2);g.fillStyle=dk(o.cap||'#111218',.2);g.fill();g.stroke();circ(g,0,-26.5,2.4,G)}
  if(o.phones){g.beginPath();g.arc(0,-14,18,Math.PI*1.02,-.06);g.strokeStyle=K;g.lineWidth=6.4;g.stroke();g.strokeStyle=G;g.lineWidth=3.8;g.stroke();for(const m of[-1,1]){rr(g,m*17.5-5,-21,10,16,4);g.fillStyle='#1b1c23';g.fill();g.strokeStyle=G;g.lineWidth=1.4;g.stroke()}}
  if(o.ear){line(g,[[14,-13],[17,-5],[14,2]],'#dfe6f2',1.5)}
}
function gang(o){return(g,p,st)=>{const ph=Math.sin(Math.PI*p),h=Math.pow(Math.abs(Math.cos(Math.PI*p)),3),W=o.w||23,z=o.z||1.1,t=g.__t||0;
  g.save();g.scale(z,z);g.save();g.scale(1,.2);circ(g,0,0,34,'rgba(0,0,0,.42)');g.restore();
  for(const m of[-1,1]){g.save();g.translate(10.5*m,-31);g.rotate(-.1*m);box(g,-9,-1,18,27,o.pants||'#15161c',1.6,.2);if(o.stripe)line(g,[[6.5*m,0],[6.5*m,24]],'#f2f2f4',1.8);box(g,-9.8,24.5,19.6,7.4,o.shoe||'#f0f1f4',2,.12);g.restore()}
  g.translate(1.6*ph,-31+2.4*h);g.rotate(.025*ph);
  const top=o.top,sl=o.sleeve||top,skin=o.hand||o.skin,arm=(m,a,b)=>{g.save();g.translate((W-1)*m,-36);g.rotate(-a*m);box(g,-7,-3,14,20,sl,3,.2);g.translate(0,15);g.rotate(-b*m);box(g,-6.2,0,12.4,o.tee?8:16,sl,2.4,.2);if(o.tee)box(g,-5.8,4,11.6,14,o.skin,2,.2);if(o.tee&&o.tat)for(let i=0;i<3;i++)line(g,[[-4,7+i*4],[4,5.5+i*4]],'rgba(20,30,60,.65)',1.5);box(g,-6,15,12,8.6,skin,2.4,.1);if(o.watch&&m>0)rr(g,-6.8,12,13.6,3.6,1),g.fillStyle=G,g.fill();g.restore()};
  const pose=o.pose;
  if(pose==='pocket'){arm(-1,.28,-.42);arm(1,.28,-.42)}
  if(pose==='cash'){arm(-1,.28,-.42)}
  if(pose==='point'){arm(-1,.3,-.4)}
  box(g,-W,-40,W*2,42,top,5,.14);
  if(o.puffer){for(let i=0;i<4;i++)line(g,[[-W+2,-31+i*9.6],[W-2,-31+i*9.6]],'rgba(0,0,0,.55)',2);for(let i=0;i<4;i++)line(g,[[-W+3,-36+i*9.6],[W-8,-36+i*9.6]],'rgba(255,255,255,.13)',2.4);line(g,[[0,-39],[0,1]],'#8d93a5',1.6)}
  if(o.suit){poly(g,[[-9,-40],[9,-40],[0,-8]],o.shirt||'#f3f3f6',K,1);poly(g,[[-9,-40],[-15,-30],[0,-6]],lt(top,.12),K,1);poly(g,[[9,-40],[15,-30],[0,-6]],lt(top,.12),K,1)}
  if(o.leather){poly(g,[[-10,-40],[10,-40],[5,1],[-5,1]],o.shirt||'#e9e9ee',K,1);line(g,[[-6,-38],[-4,0]],'#c9ccd6',1.5);line(g,[[6,-38],[4,0]],'#c9ccd6',1.5);line(g,[[-W+3,-34],[-12,-37]],'rgba(255,255,255,.35)',2)}
  if(o.stripe){line(g,[[0,-39],[0,1]],'#dfe2ea',1.6);for(const m of[-1,1])line(g,[[(W-5)*m,-38],[(W-5)*m,0]],'#f2f2f4',2)}
  if(o.fur){for(let i=0;i<9;i++)circ(g,-W+2+i*5.6,-38+3*Math.sin(i*2),6.4,i%2?'#d9cdbd':'#c4b5a2');for(let i=0;i<7;i++)circ(g,0,-32+i*5.4,4.6,i%2?'#d9cdbd':'#c4b5a2')}
  if(o.vest){poly(g,[[-10,-40],[10,-40],[0,-14]],'#fff',K,1);poly(g,[[-6,-38],[6,-38],[6,-32],[-6,-32]],'#15161c');for(let i=0;i<3;i++)circ(g,0,-11+i*5,1.3,G)}
  if(o.bag){line(g,[[-W+2,-38],[W-5,-12]],'#2c2f3b',4);box(g,3,-19,19,15,'#22242e',3);line(g,[[6,-14],[19,-14]],G,1.6)}
  if(o.chain)chain(g,o.chain);
  if(pose==='cross'){for(const m of[-1,1]){g.save();g.translate((W-2)*m,-36);g.rotate(.1*m);box(g,-7,-3,14,20,sl,3,.2);g.restore()}g.save();g.translate(0,-19);g.rotate(.08);box(g,-W-1,-6,W*2-3,11.5,o.tee?o.skin:sl,4,.1);box(g,W-10,-6.5,10,12,skin,3,0);g.restore();g.save();g.translate(0,-14);g.rotate(-.1);box(g,-W+4,-6,W*2-3,11.5,o.tee?o.skin:lt(sl,.07),4,.1);box(g,-W+1,-6.5,10,12,skin,3,0);if(o.watch)g.fillStyle=G,g.fillRect(-W+12,-6.5,4,12);g.restore()}
  if(pose==='cash'){arm(1,1.35+.25*ph,.7);for(let i=0;i<5;i++){const u=(t*1.1+i*.2)%1;bill(g,W+16+u*26+4*Math.sin(i*3),-54-52*u+60*u*u,t*4+i)}}
  if(pose==='point'){arm(1,1.2+.3*ph,.45)}
  if(pose==='tray'){arm(-1,.28,-.42);arm(1,2.0,.75);circ(g,W+17,-73,15,'#d6dae4',K,1,4);box(g,W+12,-90,9,15,'#8d1230',2)}
  if(pose==='tool'){arm(-1,.28,-.42);g.save();g.translate(W+8,-34);g.rotate(.5+.12*ph);line(g,[[0,8],[0,-30]],'#c9ccd6',5);circ(g,0,-34,7.5,'#c9ccd6',K,1);circ(g,0,-37,3.6,'#3a3d4a');g.restore();arm(1,.5,1.2)}
  g.translate(0,-40+1.8*h);g.rotate(.05*ph+(o.nod||.0));head(g,o);g.restore()}}
function hund(c){return(g,p)=>{const ph=Math.sin(Math.PI*p),h=Math.pow(Math.abs(Math.cos(Math.PI*p)),3);g.save();g.scale(1.12,1.12);g.save();g.scale(1,.2);circ(g,0,0,36,'rgba(0,0,0,.42)');g.restore();for(const x of[-22,-13,12,21])box(g,x-4.5,-26,9,26,x<0?c:dk(c,.15),2,.2);for(const x of[-22,-13,12,21])box(g,x-5,-6,10.5,6,'#a4602c',2,.1);box(g,-29,-48,58,27,c,8,.15);box(g,-13,-45,22,17,'#a4602c',6,0);line(g,[[27,-44],[36,-56+4*ph]],c,5);g.translate(-16,-50+2*h);g.rotate(.05*ph);box(g,-17,-26,33,28,c,7,.12);for(const m of[-1,1])poly(g,[[(m<0?-17:6),-22],[(m<0?-7:16),-24],[(m<0?-15:14),-42]],dk(c,.25),K,1.2);box(g,-13,-12,24,14,'#a4602c',5,0);circ(g,-1,-10,4.4,'#0b0b0e',0,0,3.2);for(const m of[-1,1]){circ(g,-1+8*m,-17,2.5,'#ffd23c');circ(g,-1+8*m,-17,1.2,'#111');line(g,[[-1+4*m,-20],[-1+12*m,-23]],'#0b0b0e',2)}line(g,[[-8,-3],[6,-3]],'#0b0b0e',1.6);poly(g,[[-6,-3],[-3,-3],[-4.5,2]],'#fff');poly(g,[[2,-3],[5,-3],[3.5,2]],'#fff');g.translate(-1,6);line(g,[[-14,-1],[13,-1]],'#8a5a08',6);line(g,[[-14,-1],[13,-1]],G,4);circ(g,0,5,4.4,G,K,1);g.restore()}}
const s1='#f0b98c',s2='#d9a074',s3='#a86f46',s4='#7a4e32';
Object.assign(CAST,{
 g_boss:[gang({skin:s2,top:'#e9e4d8',suit:1,pants:'#e9e4d8',shirt:'#16171e',head:'slick',beard:'#1c1512',glasses:1,chain:1,watch:1,pose:'cross',w:25,z:1.2}),0],
 g_puffer:[gang({skin:s1,top:'#7a1328',puffer:1,head:'beanie',beard:'#2b1d16',pose:'pocket',w:27,chain:1}),0],
 g_maske:[gang({skin:s2,top:'#1a1b22',head:'mask',pose:'cash',chain:1.1,w:23,hand:'#0f1015'}),0],
 g_leder:[gang({skin:s3,top:'#3a2418',leather:1,shirt:'#2a2c36',head:'buzz',beard:'#17100d',glasses:1,pose:'cross',watch:1,chain:1,w:24}),0],
 g_trainer:[gang({skin:s2,top:'#7d8494',stripe:1,pants:'#7d8494',head:'cap',bag:1,pose:'point',beard:'#2b1d16'}),0],
 g_hood:[gang({skin:s4,top:'#4a5062',head:'hood',pose:'pocket',chain:1.2,w:24}),0],
 g_tuer:[gang({skin:s1,top:'#0f1015',tee:1,tat:1,head:'bald',beard:'#3a261b',ear:1,glasses:1,pose:'cross',w:30,z:1.24}),0],
 g_dame:[gang({skin:s1,top:'#17181f',fur:1,head:'long',glasses:1,chain:.8,pose:'pocket',pants:'#0f1015',shoe:'#c01f3c',w:21}),0],
 g_kellner:[gang({skin:s3,top:'#f3f3f6',vest:1,head:'slick',pose:'tray',w:22,shoe:'#0c0d12'}),0],
 g_mech:[gang({skin:s2,top:'#c9ccd6',tee:1,tat:1,head:'cap',cap:'#7d1220',beard:'#1c1512',pose:'tool',chain:1,w:25}),0],
 g_prod:[gang({skin:s4,top:'#3d4a68',head:'bald',phones:1,beard:'#120d0b',glasses:1,chain:1.2,pose:'point',w:24}),0],
 g_prod2:[gang({skin:s1,top:'#8a6a2c',head:'hood',phones:1,pose:'pocket',chain:1,w:24}),0],
 g_hund:[hund('#17171c'),0],
});
Object.assign(PROPS,{
 tasche(g){box(g,-46,-38,92,38,'#1d1f28',12);line(g,[[-22,-38],[-14,-56],[14,-56],[22,-38]],'#3a3d4a',5);for(let i=0;i<5;i++)bill(g,-28+i*14,-41-(i%2)*5,(i-2)*.2);line(g,[[-40,-24],[40,-24]],G,2)},
 tresor(g){box(g,-46,-100,92,100,'#3a3e4b',4);box(g,-38,-92,76,84,'#0e0f14',2);for(let r=0;r<3;r++)for(let i=0;i<4-r;i++)poly(g,[[-34+i*17+r*8,-12-r*13],[-19+i*17+r*8,-12-r*13],[-21+i*17+r*8,-23-r*13],[-32+i*17+r*8,-23-r*13]],r%2?'#ffd95c':G,'#8a5a08',1);for(let i=0;i<4;i++)bill(g,-26+i*17,-66,(i-1.5)*.15);box(g,46,-98,16,96,'#565b6b',2);circ(g,54,-50,6,'#c9ccd6',K,1)},
 blaulicht(g){PROPS.suvM(g);const on=Math.floor((g.__t||0)*7)%2;for(const m of[-1,1]){const a=(m<0)===!!on,x=22*m,q=g.createRadialGradient(x,-104,2,x,-104,58);q.addColorStop(0,`rgba(60,130,255,${a?.95:.15})`);q.addColorStop(1,'rgba(40,90,255,0)');circ(g,x,-104,58,q);box(g,x-14,-110,28,12,a?'#7fb4ff':'#1b3f96',4,0)}g.fillStyle='#fff';g.font='13px Heavy';g.textAlign='center';g.fillText('POLIZEI',0,-51)},
});
A.CHAIN=chain;
