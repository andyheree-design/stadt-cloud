// Świat piosenki „Y&Y (sag nochmal)” (Akim4t4): przeciwieństwa, toksyczna miłość. Postacie fikcyjne, bez podobizn artysty.
const A=require('./art.js');require('./oud.js');const {CAST,PROPS,rr,poly,circ,line,lt,dk,box}=A;const {THEMES}=require('./engine.js');
const K='#0b0c12',R='#c8102e',G='#f2b632',_0=0;let BT=60/121,PH=0;module.exports={phase:(p,b)=>{PH=p;if(b)BT=b}};
const beat=t=>Math.pow(1-((((t||0)-PH)/BT+99)%1),3),sin=Math.sin,PI=Math.PI;
function herz(g,x,y,s,c,st,lw=1.4,rot=0){g.save();g.translate(x,y);g.rotate(rot);g.scale(s,s);g.beginPath();g.moveTo(0,10);g.bezierCurveTo(-16,-1,-12,-13,-5.5,-13);g.bezierCurveTo(-2,-13,0,-10,0,-7.5);g.bezierCurveTo(0,-10,2,-13,5.5,-13);g.bezierCurveTo(12,-13,16,-1,0,10);g.closePath();if(c){g.fillStyle=c;g.fill()}if(st){g.strokeStyle=st;g.lineWidth=lw/s;g.lineJoin='round';g.stroke()}g.restore()}
function rose(g,x,y,r,c=R){circ(g,x,y,r,c,K,.8);circ(g,x-r*.2,y-r*.15,r*.68,lt(c,.18));circ(g,x+r*.1,y+r*.05,r*.42,dk(c,.2));circ(g,x,y,r*.18,lt(c,.35))}
function yy(g,r,a,d='#101118',w='#f6f6f8'){g.save();g.rotate(a);circ(g,0,0,r,w);g.beginPath();g.arc(0,0,r,PI/2,PI*1.5);g.arc(0,-r/2,r/2,-PI/2,PI/2);g.arc(0,r/2,r/2,-PI/2,PI/2,true);g.closePath();g.fillStyle=d;g.fill();circ(g,0,-r/2,r*.15,w);circ(g,0,r/2,r*.15,d);g.restore();circ(g,0,0,r,null,'#8f93a3',Math.max(1.2,r*.05))}
function glow(g,x,y,r,c,a){const q=g.createRadialGradient(x,y,r*.08,x,y,r);q.addColorStop(0,`rgba(${c},${a})`);q.addColorStop(1,`rgba(${c},0)`);circ(g,x,y,r,q)}
function glas(g,x,y,s=1){g.save();g.translate(x,y);g.scale(s,s);line(g,[[0,0],[0,-14]],'#e6ecf6',1.8);line(g,[[-6,0],[6,0]],'#e6ecf6',2);g.beginPath();g.moveTo(-8,-30);g.quadraticCurveTo(-9,-14,0,-14);g.quadraticCurveTo(9,-14,8,-30);g.closePath();g.fillStyle='rgba(255,255,255,.25)';g.fill();g.beginPath();g.moveTo(-8,-24);g.quadraticCurveTo(-8,-15,0,-15);g.quadraticCurveTo(8,-15,8,-24);g.closePath();g.fillStyle='#8d1230';g.fill();g.beginPath();g.moveTo(-8,-30);g.quadraticCurveTo(-9,-14,0,-14);g.quadraticCurveTo(9,-14,8,-30);g.strokeStyle='#e6ecf6';g.lineWidth=1.3;g.stroke();g.restore()}
// ---------- postacie
function kopf(g,o,ph,t){const s=o.skin,f=o.face||'smile';
  box(g,-15,-25,30,26,s,4,.12);
  for(const m of[-1,1]){if(f==='love')herz(g,6.6*m,-13.4,.42*(1+.18*beat(t)),'#ff2f55',K,.7);else if(f==='schlaf'){g.beginPath();g.arc(6.4*m,-14,3.4,.15,PI-.15);g.strokeStyle='#17100c';g.lineWidth=1.9;g.stroke()}else{circ(g,6.4*m,-13,3.9,'#fff',K,.7);circ(g,6.4*m+(o.look||0),-12.6,2.1,'#1a1210');circ(g,6.4*m+(o.look||0)-.7,-13.5,.7,'#fff')}
    if(o.w&&f!=='love')line(g,[[10*m,-15.4],[12.6*m,-18]],'#17100c',1.5);
    if(f==='sauer')line(g,[[2.6*m,-17],[10.4*m,-20.6]],'#17100c',2.5);else if(f!=='love')line(g,[[3.4*m,-19.6],[9.8*m,-19.8]],dk(o.hc||'#222222',.1),1.9);
    circ(g,10.4*m,-7.6,2.5,'rgba(255,90,110,.34)')}
  const lip=o.w?'#c8102e':'#6d2b22';if(f==='sauer')line(g,[[-4,-3.6],[0,-5.4],[4,-3.6]],lip,2.2);else if(f==='schlaf')circ(g,0,-4.6,2.2,'#6d2b22');else{g.beginPath();g.arc(0,-7.6,4.6,.25,PI-.25);g.strokeStyle=lip;g.lineWidth=o.w?2.5:1.9;g.stroke()}
  if(o.beard){g.beginPath();g.moveTo(-15,-9);g.lineTo(-15,-1);g.quadraticCurveTo(0,7,15,-1);g.lineTo(15,-9);g.quadraticCurveTo(11,-1.5,0,-1.2);g.quadraticCurveTo(-11,-1.5,-15,-9);g.closePath();g.fillStyle=o.beard;g.fill()}
  if(o.hair==='lang'){g.beginPath();g.moveTo(-17,-9);g.quadraticCurveTo(-19,-34,0,-34);g.quadraticCurveTo(19,-34,17,-9);g.quadraticCurveTo(13,-23,3,-24);g.quadraticCurveTo(-11,-22,-17,-9);g.closePath();g.fillStyle=o.hc;g.fill();g.strokeStyle=K;g.lineWidth=1;g.stroke();line(g,[[-9,-29],[6,-30]],lt(o.hc,.25),1.6)}
  if(o.hair==='kurz'){rr(g,-16,-33,32,12,[9,9,1,1]);g.fillStyle=o.hc;g.fill();g.strokeStyle=K;g.lineWidth=1.1;g.stroke();line(g,[[-9,-30],[8,-30.5]],lt(o.hc,.25),1.6);for(const m of[-1,1])box(g,15*m-2,-23,4,8,o.hc,1,0)}
  if(o.hair==='locken'){for(let i=0;i<8;i++)circ(g,-15+i*4.3,-26-4*sin(i/7*PI),6,i%2?o.hc:lt(o.hc,.12),K,.7)}
  if(o.hair==='hut'){box(g,-24,-27,48,4.5,o.hc,2,.1);rr(g,-14,-43,28,17,[5,5,0,0]);g.fillStyle=o.hc;g.fill();g.strokeStyle=K;g.lineWidth=1.1;g.stroke();g.fillStyle=R;g.fillRect(-14,-31,28,4)}
  if(o.alien){for(const m of[-1,1]){line(g,[[6*m,-32],[11*m,-46+2*ph]],s,2.6);circ(g,11*m,-47+2*ph,4.2,'#8dffea',K,1)}}
  if(o.ohr)for(const m of[-1,1])circ(g,15.5*m,-4,2.2,G)}
function fig(o){return(g,p)=>{const ph=sin(PI*p),h=Math.pow(Math.abs(Math.cos(PI*p)),3),W=o.b||21,t=g.__t||0,z=o.z||1.1;
  g.save();g.scale(z,z);g.save();g.scale(1,.2);circ(g,0,0,33,'rgba(0,0,0,.42)');g.restore();
  for(const m of[-1,1]){g.save();g.translate(9.5*m,-31);g.rotate(-.08*m);box(g,-8,-1,16,27,o.w?o.skin:o.pants,2,.16);box(g,-8.8,24.5,17.6,7.2,o.shoe||R,2,.1);g.restore()}
  g.translate(2.4*ph,-31+2.6*h);g.rotate(.04*ph);
  if(o.hair==='lang'){g.save();g.translate(0,-40+2*h);g.rotate(.07*ph+(o.neig||0));g.beginPath();g.moveTo(-19,24);g.quadraticCurveTo(-23,-10,-17,-25);g.quadraticCurveTo(0,-40,17,-25);g.quadraticCurveTo(23,-10,19+2*ph,24);g.closePath();g.fillStyle=dk(o.hc,.25);g.fill();g.strokeStyle=K;g.lineWidth=1.2;g.stroke();g.restore()}
  if(o.wings)for(const m of[-1,1]){const f=.25*sin(t*9);g.save();g.translate(14*m,-28);g.rotate(m*(-.35+f));for(let i=0;i<4;i++){g.beginPath();g.ellipse(m*(18+i*5),-6-i*7+i*i*2.4,24-i*3,8,m*(-.35+i*.24),0,7);g.fillStyle=i%2?'#e9ecf6':'#ffffff';g.fill();g.strokeStyle='#9aa0b4';g.lineWidth=1;g.stroke()}g.restore()}
  const sl=o.sleeve||o.top,hx=(m,a,b,len=1)=>{const x=(W-1)*m+m*15*sin(a)+m*19*len*sin(a+b),y=-36+15*Math.cos(a)+19*len*Math.cos(a+b);return[x,y]};
  const arm=(m,a,b)=>{g.save();g.translate((W-1)*m,-36);g.rotate(-a*m);box(g,-6.4,-3,12.8,20,sl,4,.14);g.translate(0,15);g.rotate(-b*m);box(g,-5.8,0,11.6,16,o.bare?o.skin:sl,3,.14);box(g,-5.6,14.5,11.2,8.4,o.skin,3,.06);g.restore();return hx(m,a,b)};
  const P=o.pose;
  if(P==='cross'||P==='bogen')0;else if(P==='herz'){arm(-1,2.35,.75);arm(1,2.35,.75)}else if(P==='tanz'){arm(-1,1.5+.55*ph,.9);arm(1,1.5-.55*ph,.9)}else arm(-1,.22,-.25);
  if(o.dress){g.beginPath();g.moveTo(-W+3,-8);g.lineTo(-W-9+3*ph,19);g.quadraticCurveTo(0,26,W+9+3*ph,19);g.lineTo(W-3,-8);g.closePath();g.fillStyle=dk(o.top,.08);g.fill();g.strokeStyle=K;g.lineWidth=1.3;g.stroke();for(const x of[-12,0,12])line(g,[[x*.7,-4],[x*1.25+2*ph,19]],dk(o.top,.28),1.6);box(g,-W+2,-40,W*2-4,36,o.top,6,.12);poly(g,[[-9,-40],[9,-40],[0,-29]],o.skin);g.fillStyle=o.belt||dk(o.top,.4);g.fillRect(-W+3,-11,W*2-6,4.5)}
  else{box(g,-W,-40,W*2,42,o.top,5,.13);
   if(o.hemd){poly(g,[[-8,-40],[8,-40],[0,-20]],o.skin);line(g,[[-8,-40],[0,-20],[8,-40]],lt(o.top,.3),2.4);line(g,[[0,-20],[0,1]],dk(o.top,.35),1.3)}
   if(o.sakko){poly(g,[[-9,-40],[9,-40],[0,-8]],o.sakko,K,1);poly(g,[[-9,-40],[-15,-30],[0,-6]],lt(o.top,.14),K,1);poly(g,[[9,-40],[15,-30],[0,-6]],lt(o.top,.14),K,1)}
   if(o.toga){poly(g,[[-W,-40],[-4,-40],[W,-6],[W,2],[-W,2]],'#ffffff','#b9bdca',1);for(let i=0;i<3;i++)line(g,[[-W+5+i*9,-34+i*3],[W-3,-4+i*2]],'#d4d8e4',1.4)}
   if(o.fliege){poly(g,[[-7,-39],[0,-36],[7,-39],[7,-32],[0,-35],[-7,-32]],R,K,.8)}
   if(o.herzT)herz(g,0,-18,.9*(1+.12*beat(t)),o.herzT,K,1)}
  if(o.schal){g.beginPath();g.moveTo(-10,-41);g.quadraticCurveTo(0,-33,10,-41);g.lineTo(10,-35);g.quadraticCurveTo(0,-27,-10,-35);g.closePath();g.fillStyle=o.schal;g.fill();g.strokeStyle=K;g.lineWidth=.9;g.stroke();const u=5*sin(t*5);poly(g,[[7,-36],[14,-35],[30+u,-18+u*.4],[24+u,-12]],o.schal,K,.9)}
  if(P==='cross'){const d=o.bare?o.skin:lt(sl,.08);for(const m of[-1,1]){g.save();g.translate((W-2)*m,-36);g.rotate(.1*m);box(g,-6.4,-3,12.8,20,sl,4,.14);g.restore()}g.save();g.translate(0,-20);g.rotate(.09);box(g,-W,-5.5,W*2-3,10.5,d,4,.08);g.restore();g.save();g.translate(0,-15.5);g.rotate(-.1);box(g,-W+3,-5.5,W*2-3,10.5,d,4,.08);box(g,-W,-6,9,11,o.skin,3,0);g.restore()}
  if(P==='rose'){const[x,y]=arm(1,1.35+.18*ph,.4);line(g,[[x,y+5],[x+5,y-17]],'#2f7a4c',2.6);rose(g,x+5,y-20,8.5,o.rc||R)}
  if(P==='glas'){const[x,y]=arm(1,1.25+.2*ph,.95);glas(g,x+1,y-2,1)}
  if(P==='handy'){const[x,y]=arm(1,.75,1.35);box(g,x-6,y-17,13,22,'#14151c',2.5,0);g.fillStyle='#bfe4ff';g.fillRect(x-4,y-14.5,9,16);herz(g,x+.5,y-6,.36,R)}
  if(P==='wink')arm(1,2.3+.4*sin(t*8),.3);
  if(P==='tray'){const[x,y]=arm(1,1.9,.6);circ(g,x+4,y-7,17,'#d6dae4',K,1,4);glas(g,x-5,y-8,.8);glas(g,x+12,y-8,.8)}
  if(P==='koffer'){const[x,y]=arm(1,.35,-.1);box(g,x-12,y+5,26,19,R,3,.14);line(g,[[x-4,y+5],[x-3,y],[x+5,y],[x+6,y+5]],K,2);herz(g,x+1,y+15,.45,'#fff')}
  if(P==='bogen'){g.save();g.translate(0,-22);const zg=4+6*((t/BT/2+.2)%1);arm0(g,o,sl,1,W);g.beginPath();g.arc(W+6,-6,26,-1.15,1.15);g.strokeStyle='#8a5a08';g.lineWidth=5.4;g.stroke();g.strokeStyle=G;g.lineWidth=3.2;g.stroke();const ex=W+6+26*Math.cos(1.15),ey=26*sin(1.15);line(g,[[ex,-6-ey],[2-zg,-6],[ex,-6+ey]],'#f4f6ff',1.3);line(g,[[2-zg,-6],[W+46-zg,-6]],'#f6e3b0',2.8);herz(g,W+48-zg,-6,.72,'#ff2f55',K,1,-PI/2);box(g,-4-zg,-11,11,10,o.skin,3,0);box(g,-W-3,-16,W+4-zg,10,sl,4,.1);g.restore()}
  g.translate(0,-40+2*h);g.rotate(.07*ph+(o.neig||0));kopf(g,o,ph,t);if(o.heil)g.save(),g.translate(0,-42),g.scale(1,.3),circ(g,0,0,14,null,'#ffe27a',5),g.restore();g.restore();
  if(P==='herz'){const y=-119*z;herz(g,2*ph,y,1.35*(1+.2*beat(t))*z,'#ff2f55',K,1.6)}
  if(o.zzz)for(let i=0;i<3;i++){const u=(t*.6+i/3)%1;g.fillStyle=`rgba(255,255,255,${1-u})`;g.font=(13+12*u)+'px Heavy';g.textAlign='center';g.fillText('Z',26+18*u,-112-34*u)}}}
function arm0(g,o,sl,m,W){box(g,W-6,-12,22,11.5,sl,4,.1);box(g,W+13,-12,10,11.5,o.skin,3,0)}
const s1='#f0b98c',s2='#d9a074',s3='#a86f46',BL='#15161d',WS='#f4f4f7';
const F={
 l_sieS:{w:1,skin:s1,top:BL,bare:1,dress:1,belt:R,hair:'lang',hc:'#1d1310',face:'sauer',pose:'cross',ohr:1,look:1.2},
 l_sieW:{w:1,skin:s2,top:WS,bare:1,dress:1,belt:BL,hair:'lang',hc:'#3a1f14',face:'smile',pose:'herz',ohr:1},
 l_erS:{skin:s2,top:BL,pants:BL,sakko:WS,hair:'kurz',hc:'#15100e',beard:'#221713',face:'love',pose:'rose',shoe:WS},
 l_erW:{skin:s3,top:WS,pants:WS,sakko:BL,hair:'kurz',hc:'#120d0b',beard:'#17100d',face:'smile',pose:'rose',shoe:BL,rc:'#f4f4f7'},
 l_rot:{w:1,skin:s1,top:R,bare:1,dress:1,belt:G,schal:'#ffe9ee',hair:'lang',hc:'#1d1310',face:'smile',pose:'glas',ohr:1,z:1.14},
 l_rotT:{w:1,skin:s1,top:R,bare:1,dress:1,belt:G,schal:'#ffe9ee',hair:'lang',hc:'#1d1310',face:'smile',pose:'tanz',ohr:1,z:1.14},
 l_rotZ:{w:1,skin:s1,top:R,bare:1,dress:1,belt:G,schal:'#ffe9ee',hair:'lang',hc:'#1d1310',face:'sauer',pose:'cross',ohr:1,z:1.14,look:-1.4},
 l_rotK:{w:1,skin:s1,top:R,bare:1,dress:1,belt:G,schal:'#ffe9ee',hair:'lang',hc:'#1d1310',face:'sauer',pose:'koffer',ohr:1,z:1.14},
 l_er:{skin:s2,top:'#2b3350',pants:BL,hemd:1,hair:'kurz',hc:'#15100e',beard:'#221713',face:'love',pose:'rose'},
 l_erG:{skin:s2,top:'#3b0d18',pants:BL,sakko:WS,hair:'kurz',hc:'#15100e',beard:'#221713',face:'smile',pose:'glas',fliege:1},
 l_erH:{skin:s2,top:'#2b3350',pants:BL,hemd:1,hair:'kurz',hc:'#15100e',beard:'#221713',face:'smile',pose:'handy',neig:.08},
 l_erZ:{skin:s2,top:'#3d4a68',pants:BL,hair:'kurz',hc:'#15100e',beard:'#221713',face:'schlaf',pose:'pocket',neig:.22,zzz:1},
 l_kellner:{skin:s3,top:WS,pants:BL,hair:'kurz',hc:'#120d0b',face:'smile',pose:'tray',fliege:1,shoe:BL},
 l_geiger:{skin:s1,top:BL,pants:BL,sakko:WS,hair:'hut',hc:'#1b1c23',beard:'#3a261b',face:'smile',pose:'rose',fliege:1,shoe:BL},
 l_amor:{skin:s2,top:'#ffffff',pants:WS,toga:1,sleeve:'#ffffff',wings:1,hair:'locken',hc:'#c98a2c',face:'smile',pose:'bogen',heil:1,shoe:G,z:1.12},
 l_amorW:{skin:s3,top:'#ffd9e0',pants:'#ffd9e0',toga:1,sleeve:'#ffd9e0',wings:1,hair:'locken',hc:'#2a1a14',face:'love',pose:'bogen',heil:1,shoe:R,z:1.12},
 l_alien:{w:1,skin:'#8f7bf0',top:'#1fb8a6',bare:1,dress:1,belt:'#8dffea',hair:'lang',hc:'#e8e4ff',face:'love',pose:'herz',alien:1,shoe:'#8dffea'},
 l_astro:{skin:s2,top:'#e9ecf5',pants:'#e9ecf5',hair:'kurz',hc:'#15100e',beard:'#221713',face:'love',pose:'rose',herzT:R,shoe:R},
 l_tag:{w:1,skin:s1,top:'#ffc02e',bare:1,dress:1,belt:'#ffffff',hair:'lang',hc:'#8a5220',face:'smile',pose:'tanz',ohr:1,shoe:'#ffffff'},
 l_nacht:{skin:s2,top:'#26336b',pants:'#161d40',hemd:1,hair:'kurz',hc:'#0e0d14',beard:'#1a1418',face:'sauer',pose:'cross',shoe:'#9db4ff'},
 l_tagM:{skin:s3,top:'#ff8a2e',pants:'#f4f4f7',hemd:1,hair:'kurz',hc:'#120d0b',face:'love',pose:'wink',shoe:'#ffffff'},
 l_nachtF:{w:1,skin:s2,top:'#4a5fc4',bare:1,dress:1,belt:'#dfe6ff',hair:'lang',hc:'#11131f',face:'sauer',pose:'cross',ohr:1,shoe:'#dfe6ff'},
};
let n=0;for(const k in F)CAST[k]=[fig(F[k]),n++%3];
// ---------- rekwizyty
function auto(g,c){const b=beat(g.__t)*1.2;g.save();g.translate(0,-b);g.beginPath();g.moveTo(-76,-14);g.lineTo(-76,-34);g.quadraticCurveTo(-58,-43,-40,-45);g.quadraticCurveTo(-22,-72,6,-72);g.quadraticCurveTo(38,-72,52,-45);g.quadraticCurveTo(72,-43,76,-32);g.lineTo(76,-14);g.closePath();const q=g.createLinearGradient(0,-72,0,-10);q.addColorStop(0,lt(c,.4));q.addColorStop(.5,c);q.addColorStop(1,dk(c,.45));g.fillStyle=q;g.fill();g.strokeStyle=K;g.lineWidth=1.6;g.stroke();
 poly(g,[[-31,-45],[-15,-65],[4,-66],[4,-45]],'#ffd98a',K,1.2);poly(g,[[9,-45],[9,-66],[28,-64],[43,-45]],'#3a3348',K,1.2);
 g.save();g.beginPath();g.moveTo(-31,-45);g.lineTo(-15,-65);g.lineTo(4,-66);g.lineTo(4,-45);g.closePath();g.clip();g.translate(-7,-44);g.rotate(-.42);g.scale(.62,.62);kopf(g,{...F.l_erZ},0,g.__t);g.restore();
 line(g,[[-70,-30],[72,-30]],'rgba(255,255,255,.35)',1.4);glow(g,-76,-31,30,'255,240,200',.55);rr(g,-78,-36,10,8,2);g.fillStyle='#fff6d8';g.fill();rr(g,69,-37,8,9,2);g.fillStyle='#ff2740';g.fill();g.restore();
 for(const x of[-46,47]){circ(g,x,-14,14,'#0e0f14',K,1);circ(g,x,-14,9,'#c9ccd6');circ(g,x,-14,3,R)}
 for(let i=0;i<3;i++){const u=((g.__t||0)*.55+i/3)%1;g.fillStyle=`rgba(255,255,255,${1-u})`;g.font=(16+18*u)+'px Heavy';g.textAlign='center';g.fillText('Z',-6+22*u,-82-50*u)}}
const erde=(g,x,y,r)=>{glow(g,x,y,r*1.55,'90,170,255',.5);g.save();g.beginPath();g.arc(x,y,r,0,7);g.clip();circ(g,x,y,r,'#2274d8');const a=((g.__t||0)*16)%(r*2.6);for(const k of[-1,0,1])for(const[dx,dy,w,h]of[[-.5,-.35,.42,.26],[-.3,.35,.24,.34],[.45,-.2,.34,.42],[.7,.45,.22,.16]]){g.beginPath();g.ellipse(x+dx*r+a+k*r*2.6-r*.3,y+dy*r,w*r,h*r,.3,0,7);g.fillStyle='#37b35f';g.fill()}circ(g,x+r*.5,y+r*.35,r*1.25,null,'rgba(4,10,40,.28)',r*.5);g.restore();circ(g,x,y,r,null,K,1.6)};
Object.assign(PROPS,{
 y_yy(g){const b=beat(g.__t);g.save();g.translate(0,-62);glow(g,0,0,82,'255,255,255',.28+.2*b);yy(g,46*(1+.06*b),(g.__t||0)*1.5);g.restore()},
 y_herz(g){const b=beat(g.__t);glow(g,0,-58,86,'255,50,90',.35+.3*b);herz(g,0,-56,4*(1+.14*b),'#e8173f',K,2);herz(g,-15,-74,.8,'rgba(255,255,255,.55)',null,0,-.5)},
 y_halb(g){const b=beat(g.__t),s=4*(1+.12*b);for(const[m,c]of[[-1,'#15161d'],[1,'#f6f6f8']]){g.save();g.beginPath();g.rect(m<0?-90:0,-150,90,150);g.clip();herz(g,0,-56,s,c,m<0?'#f6f6f8':'#15161d',2.4);g.restore()}line(g,[[0,-82],[-6,-66],[6,-50],[-4,-34],[0,-18]],R,3)},
 y_rosen(g){[[-34,-46],[-12,-68],[13,-62],[34,-44],[0,-40]].forEach(([x,y],i)=>{const s=2*sin((g.__t||0)*2+i);line(g,[[x*.3,0],[x+s,y]],'#2f7a4c',3);rose(g,x+s,y,13,i%2?'#7d0c22':R)});poly(g,[[-20,-26],[20,-26],[9,0],[-9,0]],'#f6e9ee',K,1.1);line(g,[[-15,-14],[15,-14]],R,4)},
 y_auto(g){auto(g,'#39456b')},
 y_haus(g){box(g,-58,-112,116,112,'#4b4a63',2,.16);poly(g,[[-68,-110],[0,-158],[68,-110]],'#6b2436',K,1.4);glow(g,24,-78,46,'255,214,130',.6);for(const[x,y]of[[-42,-98],[8,-98]]){box(g,x,y,34,36,'#ffd98a',1,0);line(g,[[x+17,y],[x+17,y+36]],'#4a3a2a',2)}circ(g,25,-82,6.5,'#3a1d22');poly(g,[[15,-62],[18,-75],[32,-75],[35,-62]],R);box(g,-14,-46,28,46,'#2a1c22',2);circ(g,8,-22,2.2,G);herz(g,0,-34,.6,R)},
 y_brief(g){const b=beat(g.__t);g.save();g.translate(0,-50-6*b);g.rotate(.08*sin((g.__t||0)*3));box(g,-46,-32,92,62,'#fff6ea',3,.05);line(g,[[-46,-32],[0,6],[46,-32]],'#c9a98c',2.4);circ(g,0,2,12,R,K,1);herz(g,0,3,.62,'#fff');g.restore()},
 y_handy(g){const b=beat(g.__t);g.save();g.translate(0,-64);g.rotate(.06*sin((g.__t||0)*16)*b);rr(g,-34,-62,68,124,10);g.fillStyle='#14151c';g.fill();g.strokeStyle='#8f93a3';g.lineWidth=2;g.stroke();rr(g,-29,-55,58,108,5);g.fillStyle='#22283e';g.fill();rr(g,-25,-44,40,22,7);g.fillStyle='#e9ecf5';g.fill();rr(g,-13,-16,38,22,7);g.fillStyle=R;g.fill();herz(g,-5,-32,.62,R);herz(g,6,-4,.62,'#fff');rr(g,-25,14,46,20,7);g.fillStyle='#e9ecf5';g.fill();for(let i=0;i<3;i++)circ(g,-14+i*12,24-2.6*Math.max(0,sin((g.__t||0)*7-i)),3,'#6b7086');g.restore()},
 y_wein(g){box(g,-40,-14,80,14,'#3a1018',3);const q=g.createLinearGradient(-34,0,-2,0);q.addColorStop(0,'#123322');q.addColorStop(.4,'#2f6a49');q.addColorStop(1,'#0d2418');rr(g,-34,-84,30,70,5);g.fillStyle=q;g.fill();g.strokeStyle=K;g.lineWidth=1.3;g.stroke();box(g,-25,-112,12,32,'#1d4a33',2);box(g,-26,-116,14,12,R,2);rr(g,-32,-62,26,28,2);g.fillStyle='#fff3dc';g.fill();herz(g,-19,-47,.72,R);glas(g,20,-14,2)},
 y_sofa(g){box(g,-60,-74,120,48,'#8e1029',14,.16);for(let i=0;i<4;i++)circ(g,-36+i*24,-52,2.8,G);box(g,-64,-36,128,24,'#b3142f',8,.14);for(const m of[-1,1]){box(g,m*58-11,-56,22,46,'#9c122c',9,.14);line(g,[[m*50,-10],[m*52,0]],G,5)}herz(g,0,-44,1.2,'#ff7d95',K,1)},
 y_vorhang(g){for(let i=0;i<5;i++){const x=-50+i*20+2*sin((g.__t||0)*2+i);const q=g.createLinearGradient(x,0,x+22,0);q.addColorStop(0,'#5c0717');q.addColorStop(.5,'#c8102e');q.addColorStop(1,'#5c0717');g.fillStyle=q;g.fillRect(x,-152,21,152)}box(g,-58,-162,116,13,G,4,.2);line(g,[[-50,-60],[50,-52]],G,4)},
 y_erde(g){const b=beat(g.__t);for(const m of[-1,1]){g.save();g.translate(19*m,-5);box(g,-13,-13,26,14,R,5,.12);g.fillStyle='#fff';g.fillRect(-13,-2,26,4);g.restore()}erde(g,0,-66,47*(1+.05*b))},
 y_planet(g){const b=beat(g.__t);glow(g,0,-70,80,'200,140,255',.35);circ(g,0,-70,36*(1+.04*b),'#9a5be0',K,1.5);g.save();g.beginPath();g.arc(0,-70,36,0,7);g.clip();for(const y of[-88,-72,-56])line(g,[[-40,y],[40,y+6]],'rgba(255,200,255,.35)',6);g.restore();g.save();g.translate(0,-70);g.rotate(-.3);g.scale(1,.26);g.beginPath();g.arc(0,0,60,-.25,PI+.25);g.strokeStyle='#ffd27a';g.lineWidth=11;g.stroke();g.restore()},
 y_rakete(g){const f=.7+.5*beat(g.__t)+.12*sin((g.__t||0)*30);g.save();g.translate(0,-22);poly(g,[[-11,-8],[11,-8],[4,8+22*f],[0,20+30*f],[-4,8+22*f]],'#ff7a1f');poly(g,[[-6,-8],[6,-8],[0,6+22*f]],'#ffe07a');for(const m of[-1,1])poly(g,[[16*m,-40],[32*m,-6],[14*m,-12]],R,K,1.3);g.beginPath();g.moveTo(0,-122);g.quadraticCurveTo(26,-88,17,-8);g.lineTo(-17,-8);g.quadraticCurveTo(-26,-88,0,-122);g.closePath();g.fillStyle='#f4f4f8';g.fill();g.strokeStyle=K;g.lineWidth=1.5;g.stroke();circ(g,0,-66,11,'#8fd0ff',K,2);herz(g,0,-64,.55,R);g.restore()},
 y_ufo(g){const y=-88+6*sin((g.__t||0)*3);poly(g,[[-16,y],[16,y],[38,0],[-38,0]],'rgba(141,255,234,.22)');g.beginPath();g.arc(0,y-6,22,PI,0);g.fillStyle='rgba(180,240,255,.75)';g.fill();g.strokeStyle=K;g.lineWidth=1.3;g.stroke();herz(g,0,y-14,.9,'#ff2f55');circ(g,0,y,50,'#7d86a8',K,1.4,13);for(let i=0;i<5;i++)circ(g,-34+i*17,y+2,3.6,(Math.floor((g.__t||0)*6)+i)%2?'#ffe27a':'#8dffea')},
 y_beton(g){const b=beat(g.__t);box(g,-30,-14,60,14,'#4d505c',2);herz(g,0,-58,4.1,'#8e929e',K,2.2);herz(g,-3,-61,3.3,'#a3a7b3');for(const[x,y,r]of[[-20,-76,3],[14,-80,2.2],[-8,-52,2.6],[20,-60,3],[2,-36,2]])circ(g,x,y,r,'#7c808c');line(g,[[2,-88],[-7,-72],[6,-60],[-5,-44],[1,-26]],`rgba(255,40,80,${.45+.55*b})`,3.4);line(g,[[6,-60],[22,-52]],`rgba(255,40,80,${.35+.5*b})`,2.4);g.save();g.translate(0,-60);g.rotate(-.5);line(g,[[18,0],[78,0]],'#f6e3b0',4.6);for(const d of[0,8,16])for(const m of[-1,1])line(g,[[58+d,0],[67+d,9*m]],R,3.4);g.restore()},
 y_pfeile(g){for(let i=0;i<3;i++){const u=((g.__t||0)*.9+i/3)%1;g.save();g.translate(-60+120*u,-34-i*32-16*sin(PI*u));g.rotate(-.35+.7*u);line(g,[[-28,0],[14,0]],'#f6e3b0',3.6);herz(g,20,0,.85,'#ff2f55',K,1.1,-PI/2);for(const m of[-1,1])line(g,[[-28,0],[-36,6*m]],'#fff',3);g.restore()}},
 y_ziel(g){const b=beat(g.__t);line(g,[[-22,0],[0,-40],[22,0]],'#6b3a22',6);for(const[r,c]of[[44,'#fff'],[35,R],[26,'#fff'],[17,R]])circ(g,0,-76,r*(1+.04*b),c,K,1);herz(g,0,-74,.95*(1+.2*b),'#ffd21f',K,1);line(g,[[3,-78],[46,-112]],'#f6e3b0',4);line(g,[[40,-116],[54,-118]],R,4);line(g,[[44,-106],[56,-112]],R,4)},
 y_sonne(g){const t=g.__t||0,b=beat(t);glow(g,0,-70,88,'255,205,70',.55);for(let i=0;i<12;i++){const a=i*PI/6+t*.6;line(g,[[40*Math.cos(a),-70+40*sin(a)],[(54+8*b)*Math.cos(a),-70+(54+8*b)*sin(a)]],'#ffb81f',7)}circ(g,0,-70,34,'#ffd23c',K,1.5);for(const m of[-1,1])circ(g,11*m,-74,3.4,K);g.beginPath();g.arc(0,-68,13,.3,PI-.3);g.strokeStyle=K;g.lineWidth=3;g.stroke()},
 y_mond(g){glow(g,0,-70,88,'150,180,255',.45);g.beginPath();g.arc(0,-70,40,.9,PI*2-.9);g.quadraticCurveTo(-4,-70,40*Math.cos(.9),-70+40*sin(.9));g.closePath();g.fillStyle='#eef1ff';g.fill();g.strokeStyle=K;g.lineWidth=1.5;g.stroke();g.beginPath();g.arc(-16,-76,4,.1,PI-.1);g.lineWidth=2.4;g.stroke();line(g,[[-16,-58],[-7,-56]],K,2.4);for(const[x,y]of[[24,-98],[34,-62],[16,-46]])circ(g,x,y,3+1.4*sin((g.__t||0)*6+x),'#fff3b8')},
});
// ---------- jezdnie, niebo, ozdoby bram
const poligon=(g,t,w,sAt,HZ,c,k,gap)=>{for(let i=Math.floor(t/gap)-1;i<t/gap+8;i++){const a=sAt(t,i*gap),b=sAt(t,i*gap+gap*.45);if(!a||a>2400||a<280)continue;for(const m of[-1,1])poly(g,[[540+m*k*a,HZ+a],[540+m*(k+.018)*a,HZ+a],[540+m*(k+.018)*b,HZ+b],[540+m*k*b,HZ+b]],typeof c==='string'?c:c[m<0?0:1])}};
const halb=(l,r)=>(g,a=420,b=1760)=>{const q=(c)=>{const x=g.createLinearGradient(0,a,0,b);c.forEach(([p,v])=>x.addColorStop(p,v));return x};g.fillStyle=q(l);g.fillRect(0,a,540,b-a);g.fillStyle=q(r);g.fillRect(540,a,540,b-a)};
const fall=(f,n,sp)=>(g,t,w,{rnd})=>{for(let i=0;i<n;i++){const y=((rnd(i+9)*1500+t*(sp+sp*rnd(i+5)))%1500)+330,x=(rnd(i)*1180-50)+40*sin(t*1.3+i*2);if(Math.abs(x-540)<.33*(y-132))continue;f(g,x,y,i,t,rnd)}};
const petal=(g,x,y,i,t)=>{g.save();g.translate(x,y);g.rotate(t*1.6+i);g.scale(1,.55+.35*sin(t*3+i));circ(g,0,0,9+4*(i%3),i%2?'rgba(200,16,46,.85)':'rgba(125,12,34,.9)');g.restore()};
const herzchen=(g,x,y,i,t)=>herz(g,x,2100-y,.8+.5*(i%3),i%2?'rgba(255,47,85,.8)':'rgba(255,150,170,.75)',null,0,.3*sin(t*2+i));
const sterne=(x0,x1)=>(g,t,rnd)=>{for(let i=0;i<40;i++)circ(g,x0+rnd(i+200)*(x1-x0),rnd(i+300)*620,1.2+1.6*rnd(i),`rgba(235,240,255,${.25+.55*Math.abs(sin(t*1.4+i))})`)};
const dYY=(g)=>yy(g,19,(g.__t||0)*2),dH=(g,i)=>herz(g,0,0,1.7*(1+.2*beat(g.__t)),i%2?R:'#ff8fa5',K,1.4),dR=(g,i)=>rose(g,0,0,17,i%2?R:'#7d0c22');
Object.assign(THEMES,{
 yinyang:{bg:'#101118',g1:'#1c1d26',g2:'#2a2b36',arch:'#f4f4f7',deco:dYY,road:(g,t,w,{sAt,HZ})=>{halb([[0,'#101118'],[.4,'#14151d'],[1,'#1b1c26']],[[0,'#101118'],[.12,'#6c6e7c'],[.35,'#c9cad3'],[1,'#dcdde4']])(g);poligon(g,t,w,sAt,HZ,['rgba(244,244,247,.85)','rgba(16,17,24,.85)'],.34,.25)},over:fall((g,x,y,i,t,rnd)=>circ(g,x,y,3+4*rnd(i+4),x<540?'rgba(244,244,247,.8)':'rgba(16,17,24,.7)'),34,70)},
 tagnacht:{bg:'#141a3c',g1:'#1d2756',g2:'#26336b',arch:'#ffc02e',deco:(g,i)=>{if(i%2){circ(g,0,0,15,'#ffd23c',K,1.3);for(let k=0;k<8;k++){const a=k*PI/4+(g.__t||0);line(g,[[18*Math.cos(a),18*sin(a)],[24*Math.cos(a),24*sin(a)]],'#ffb81f',3.4)}}else{circ(g,0,0,16,'#eef1ff',K,1.3);circ(g,-5,-4,3.4,'#c3cbea');circ(g,5,5,4.4,'#c3cbea')}},road:(g,t,w,{sAt,HZ})=>{halb([[0,'#141a3c'],[.4,'#16204a'],[1,'#1b2759']],[[0,'#141a3c'],[.14,'#c8643c'],[.3,'#f7a63f'],[.5,'#7cc06a'],[1,'#5fae58']])(g);poligon(g,t,w,sAt,HZ,['rgba(157,180,255,.8)','rgba(255,255,255,.9)'],.34,.25)},over:(g,t,w,{rnd})=>{sterne(0,500)(g,t,rnd);glow(g,120,140,120,'150,180,255',.4);circ(g,120,140,46,'#eef1ff');circ(g,140,126,40,'#141a3c');glow(g,960,140,170,'255,190,60',.6);for(let i=0;i<12;i++){const a=i*PI/6+t*.5;line(g,[[960+62*Math.cos(a),140+62*sin(a)],[960+82*Math.cos(a),140+82*sin(a)]],'#ffb81f',8)}circ(g,960,140,50,'#ffd23c')}},
 wagen:{bg:'#0d1126',g1:'#1a2140',g2:'#262e50',arch:'#ffd98a',sky:'crescent',rain:1,deco:(g,i)=>{if(i%2)herz(g,0,0,1.5,R,K,1.3);else{glow(g,0,0,38,'255,214,130',.7);box(g,-13,-15,26,30,'#ffd98a',2,0);line(g,[[0,-15],[0,15]],'#4a3a2a',2);line(g,[[-13,0],[13,0]],'#4a3a2a',2)}},road:(g,t,w,{sAt,HZ})=>poligon(g,t,w,sAt,HZ,'rgba(255,214,130,.55)',.34,.25)},
 private:{bg:'#1d050b',g1:'#4a0b18',g2:'#6e0f22',arch:'#ff3a5c',part:'#ffc4a0',deco:dR,road:(g,t,w,{sAt,HZ})=>poligon(g,t,w,sAt,HZ,'rgba(242,182,50,.6)',.335,.25),over:fall(petal,20,90)},
 planet:{bg:'#0b0722',g1:'#1f1250',g2:'#33207a',arch:'#8dffea',part:'#d9c8ff',deco:(g,i)=>{if(i%3===0)erde(g,0,0,17);else if(i%3===1)herz(g,0,0,1.6,'#ff2f55',K,1.3);else{circ(g,0,0,12,'#9a5be0',K,1.2);circ(g,0,0,21,null,'#ffd27a',3,6)}},road:(g,t,w,{sAt,HZ})=>poligon(g,t,w,sAt,HZ,'rgba(141,255,234,.6)',.335,.25),over:(g,t,w,{rnd})=>{sterne(0,1080)(g,t,rnd);g.__t=t;erde(g,940,140,62);circ(g,140,140,40,'#9a5be0');g.save();g.translate(140,140);g.rotate(-.3);g.scale(1,.28);g.beginPath();g.arc(0,0,68,-.2,PI+.2);g.strokeStyle='#ffd27a';g.lineWidth=12;g.stroke();g.restore()}},
 amor:{bg:'#2a0a24',g1:'#6b1f4c',g2:'#96335f',arch:'#ff8fa5',part:'#ffd9e0',deco:dH,road:(g,t,w,{sAt,HZ})=>poligon(g,t,w,sAt,HZ,'rgba(255,217,224,.7)',.335,.25),over:fall(herzchen,18,110)},
});
Object.assign(module.exports,{fig,herz,glow,beat});
