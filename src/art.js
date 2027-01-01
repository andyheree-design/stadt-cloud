// Postacie i rekwizyty. Jednostka: 100 = wysokość ludzika; (0,0) = punkt między stopami, y w górę ujemne.
const INK='#15161c';
const hex=c=>[1,3,5].map(i=>parseInt(c.slice(i,i+2),16));
const mix=(a,b,t)=>{const A=hex(a),B=hex(b);return '#'+A.map((v,i)=>Math.round(v+(B[i]-v)*t).toString(16).padStart(2,'0')).join('')};
const lt=(c,t)=>mix(c,'#ffffff',t), dk=(c,t)=>mix(c,'#000000',t);
function rr(g,x,y,w,h,r){g.beginPath();g.roundRect(x,y,w,h,r)}
function box(g,x,y,w,h,c,r=1.6,side=.16){
  const q=g.createLinearGradient(x,y,x+w*.3,y+h);q.addColorStop(0,lt(c,.13));q.addColorStop(.5,c);q.addColorStop(1,dk(c,.13));
  rr(g,x,y,w,h,r);g.fillStyle=q;g.fill();
  if(side){g.save();g.clip();g.fillStyle='rgba(0,0,0,.2)';g.fillRect(x+w*(1-side),y,w*side,h);g.fillStyle='rgba(255,255,255,.12)';g.fillRect(x,y,w,h*.07);g.restore()}
  rr(g,x,y,w,h,r);g.lineWidth=1.1;g.strokeStyle=INK;g.stroke();
}
function poly(g,p,f,s,lw=1){g.beginPath();p.forEach((a,i)=>i?g.lineTo(a[0],a[1]):g.moveTo(a[0],a[1]));g.closePath();if(f){g.fillStyle=f;g.fill()}if(s){g.lineWidth=lw;g.strokeStyle=s;g.lineJoin='round';g.stroke()}}
function circ(g,x,y,r,f,s,lw=1,ry){g.beginPath();g.ellipse(x,y,r,ry||r,0,0,7);if(f){g.fillStyle=f;g.fill()}if(s){g.lineWidth=lw;g.strokeStyle=s;g.stroke()}}
function line(g,p,c,w){g.beginPath();p.forEach((a,i)=>i?g.lineTo(a[0],a[1]):g.moveTo(a[0],a[1]));g.strokeStyle=c;g.lineWidth=w;g.lineCap='round';g.lineJoin='round';g.stroke()}

// taniec: p = faza w uderzeniach
function pose(style,p){
  const s=Math.sin(Math.PI*p),c=Math.cos(Math.PI*p),h=Math.abs(s),e=x=>Math.sign(x)*Math.pow(Math.abs(x),.6);
  const S=e(s),C=e(c);
  switch(style%5){
    case 0:return{aL:[.5+.25*S,.3],aR:[2.45+.35*S,.35*C],lL:.12+.12*S,lR:-.38*Math.max(0,S)-.08,bob:4*h,tilt:.07*S,sway:3*S};
    case 1:return{aL:[2.5+.3*S,.3],aR:[2.5-.3*S,.3],lL:.35*Math.max(0,S),lR:.35*Math.max(0,-S),bob:5*h,tilt:.05*S,sway:2*S};
    case 2:return{aL:[1.0+.9*S,.5],aR:[1.0-.9*S,.5],lL:.28*Math.max(0,S),lR:.42*Math.max(0,-S),bob:4*h,tilt:-.08*S,sway:4*S};
    case 3:return{aL:[1.6+.5*S,.7],aR:[.55-.2*S,.4],lL:.05,lR:.55*Math.max(0,C),bob:4*h,tilt:.1*C,sway:3*C};
    default:return{aL:[.45+.2*S,.15],aR:[.45-.2*S,.15],lL:.14*Math.max(0,S),lR:.14*Math.max(0,-S),bob:3*h,tilt:.05*S,sway:2*S};
  }
}
function shadow(g,w){g.save();g.scale(1,.2);circ(g,0,0,w,'rgba(0,0,0,.33)');circ(g,0,0,w*.75,'rgba(0,0,0,.25)');g.restore()}

const FACES={
  smile(g){eye2(g,'#111',2.2,3.2);g.beginPath();g.arc(0,-9.5,6,.25,Math.PI-.25);g.strokeStyle='#111';g.lineWidth=1.5;g.lineCap='round';g.stroke()},
  happy(g){eye2(g,'#111',2.2,3);g.beginPath();g.moveTo(-6,-8.5);g.quadraticCurveTo(0,-7.6,6,-8.5);g.quadraticCurveTo(4,-1.6,0,-1.6);g.quadraticCurveTo(-4,-1.6,-6,-8.5);g.fillStyle='#7c1620';g.fill();g.strokeStyle='#111';g.lineWidth=.8;g.stroke();g.fillStyle='#fff';g.fillRect(-4.3,-8,8.6,1.6)},
  shock(g){eye2(g,'#111',2.6,3.3);circ(g,0,-5.4,3.6,'#6e1218','#111',.9,3.1);line(g,[[-10,-19],[-5,-20.5]],'#111',1.1);line(g,[[10,-19],[5,-20.5]],'#111',1.1)},
  cool(g){g.fillStyle='#0c0c0f';g.fillRect(-13,-17,26,2);rr(g,-11.5,-17,10,5.6,1);g.fill();rr(g,1.5,-17,10,5.6,1);g.fill();line(g,[[-9,-15.4],[-6.4,-15.4]],'#666',.8);line(g,[[-4,-5.4],[4.5,-6.4]],'#111',1.3)},
  sleepy(g){eye2(g,'#111',2.2,3);g.strokeStyle='#111';g.lineWidth=1.3;for(const x of[-6,6]){circ(g,x*1.45,-8,2,'rgba(255,120,120,.4)')}g.beginPath();g.arc(0,-8.6,3,.2,Math.PI-.2);g.stroke()},
  angry(g){for(const m of[-1,1]){circ(g,6*m,-12.5,2.7,'#fff','#111',.7);circ(g,5.6*m,-12.2,1.4,'#111');line(g,[[2.6*m,-15],[10.5*m,-18.6]],'#111',1.9)}rr(g,-6,-7.6,12,5,1);g.fillStyle='#fff';g.fill();g.strokeStyle='#111';g.lineWidth=.9;g.stroke();for(let i=-3;i<=3;i+=2)line(g,[[i,-7.6],[i,-2.6]],'#111',.7);line(g,[[-6,-5.1],[6,-5.1]],'#111',.7)},
  skull(g){for(const m of[-1,1]){circ(g,6*m,-13,3.7,'#0a0a0c');circ(g,6*m,-13,1.2,'#ff8b2a')}line(g,[[-7,-5.4],[7,-5.4]],'#0a0a0c',1.2);for(let i=-6;i<=6;i+=3)line(g,[[i,-7.4],[i,-3.4]],'#0a0a0c',1)},
  zombie(g){for(const m of[-1,1]){circ(g,6*m,-13,3.4,'#fff','#111',.8);circ(g,6*m,-12.4,1.2,'#c22')}g.beginPath();g.moveTo(-6,-5);g.quadraticCurveTo(-3,-8,0,-5);g.quadraticCurveTo(3,-2.6,6,-5.6);g.strokeStyle='#111';g.lineWidth=1.4;g.stroke()},
  demon(g){for(const m of[-1,1]){poly(g,[[3*m,-11.5],[11*m,-15.5],[9*m,-10]],'#ffd21f','#111',.7)}g.beginPath();g.moveTo(-8,-7.5);g.quadraticCurveTo(0,-4,8,-7.5);g.quadraticCurveTo(0,.4,-8,-7.5);g.fillStyle='#ffb21f';g.fill()},
  ghost(g){circ(g,-5.6,-14,2.7,'#16161c',0,0,3.8);circ(g,5.6,-14,2.7,'#16161c',0,0,3.8);circ(g,0,-5.8,3,'#16161c',0,0,4)},
  hood(g){rr(g,-11,-19,22,16,4);g.fillStyle='#07060c';g.fill();for(const m of[-1,1])circ(g,4.8*m,-11.5,2,'#ffd45a',0,0,2.7)}
};
function eye2(g,c,rx,ry){for(const m of[-1,1]){circ(g,6.2*m,-13,rx,c,0,0,ry);circ(g,6.2*m+.8,-14.2,.85,'#fff')}}
const HATS={
  cap(g,c='#2360d8'){rr(g,-15.6,-29,31.2,8,3);const k=c;g.fillStyle=k;g.fill();g.strokeStyle=INK;g.lineWidth=1;g.stroke();rr(g,-18.5,-22.6,21,3,1.4);g.fillStyle=dk(k,.2);g.fill();g.stroke()},
  beanie(g,c='#e08a1e'){rr(g,-15.6,-31,31.2,11,[6,6,1,1]);g.fillStyle=c;g.fill();g.strokeStyle=INK;g.lineWidth=1;g.stroke();rr(g,-16.6,-23,33.2,4.6,1.6);g.fillStyle=dk(c,.12);g.fill();g.stroke()},
  hair(g,c='#6b3a22'){g.beginPath();g.moveTo(-16.5,-2);g.lineTo(-16.5,-23);g.quadraticCurveTo(-15,-29,0,-29);g.quadraticCurveTo(15,-29,16.5,-23);g.lineTo(16.5,-2);g.lineTo(12.6,-2);g.lineTo(12.4,-19);g.quadraticCurveTo(0,-17,-12.4,-20);g.lineTo(-12.6,-2);g.closePath();g.fillStyle=c;g.fill();g.strokeStyle=INK;g.lineWidth=1;g.stroke()},
  party(g,c='#e4482f'){poly(g,[[-8,-24],[8,-24],[0,-43]],c,INK,1);line(g,[[-4.6,-30],[5.4,-28]],'#ffd23c',2);line(g,[[-2.4,-36],[2.8,-35]],'#ffd23c',1.7);circ(g,0,-43.5,2.8,'#fff',INK,.8)},
  sleep(g,c='#6f93c9'){g.beginPath();g.moveTo(-16,-21);g.quadraticCurveTo(-12,-40,3,-42);g.quadraticCurveTo(20,-41,23,-27);g.quadraticCurveTo(15,-33,15.8,-21);g.closePath();g.fillStyle=c;g.fill();g.strokeStyle=INK;g.lineWidth=1;g.stroke();rr(g,-17,-24,34,5,2.4);g.fillStyle=lt(c,.45);g.fill();g.stroke();circ(g,23,-25,3.7,'#fff',INK,.8)},
  propeller(g){rr(g,-15.6,-29,31.2,8.4,[5,5,1,1]);g.fillStyle='#d8432f';g.fill();g.save();g.clip();g.fillStyle='#f0b92e';g.fillRect(-5,-30,10,10);g.fillStyle='#2f9a58';g.fillRect(5,-30,12,10);g.restore();rr(g,-15.6,-29,31.2,8.4,[5,5,1,1]);g.strokeStyle=INK;g.lineWidth=1;g.stroke();line(g,[[0,-29],[0,-33]],INK,1.4);const w=13*Math.abs(Math.cos(g.__t*17))+3;circ(g,0,-33.5,w,'#2f9a58',INK,.8,1.9)},
  fire(g){const f=Math.sin(g.__t*13)*2;poly(g,[[-15.5,-22],[-15,-34],[-10,-29],[-6,-41+f],[-2,-32],[3,-45-f],[7,-32],[12,-38+f],[15.5,-22]],'#f4622a',INK,.8);poly(g,[[-9,-22],[-7,-30],[-3,-26],[1,-35-f*.6],[5,-26],[9,-29],[10,-22]],'#ffd23c')},
  horns(g,c='#f2ecdc'){for(const m of[-1,1])poly(g,[[7*m,-23],[14.5*m,-23],[17*m,-38]],c,INK,1)},
  hood(g,c='#3d3166'){g.beginPath();g.moveTo(-18,1);g.lineTo(-17.5,-20);g.quadraticCurveTo(-13,-33,0,-41);g.quadraticCurveTo(13,-33,17.5,-20);g.lineTo(18,1);g.closePath();g.fillStyle=c;g.fill();g.strokeStyle=INK;g.lineWidth=1.1;g.stroke();}
};
function limb(g,x,y,w,l,a,c,r){g.save();g.translate(x,y);g.rotate(a);box(g,-w/2,-1,w,l,c,r||1.6,.2);g.restore()}
// cfg: skin,shirt,pants,shoe,face,hat[],text,ball,glow
function human(g,o,p,style){
  const q=pose(style,p);shadow(g,27);
  g.save();g.translate(q.sway,-q.bob);
  const hip=-31;
  for(const m of[-1,1]){const a=(m<0?q.lL:q.lR);g.save();g.translate(9.2*m,hip);g.rotate(-a*m);box(g,-8.2,-1,16.4,26,o.pants,1.4,.2);box(g,-8.8,24.5,17.6,7,o.shoe||'#eceef2',2,.12);g.restore()}
  g.translate(0,hip);g.rotate(q.tilt);
  const arm=(m,[a,b])=>{g.save();g.translate(19.5*m,-35);g.rotate(-a*m);box(g,-6.2,-3,12.4,17,o.sleeve||o.shirt,1.8,.2);g.translate(0,13);g.rotate(-b*m);box(g,-5.6,0,11.2,21,o.hand||o.skin,1.8,.2);if(o.ball&&m<0){circ(g,1,27,7.4,'#e8792a',INK,1);line(g,[[-6,27],[8,27]],INK,.8);line(g,[[1,20],[1,34]],INK,.8)}g.restore()};
  arm(-1,q.aL);arm(1,q.aR);
  box(g,-19.5,-39,39,40,o.shirt,1.6,.13);
  if(o.overall){g.fillStyle=o.overall;g.fillRect(-12,-24,24,24.4);line(g,[[-10,-38],[-10,-22]],o.overall,4);line(g,[[10,-38],[10,-22]],o.overall,4);circ(g,-10,-22,1.6,'#ffd23c');circ(g,10,-22,1.6,'#ffd23c')}
  if(o.ribs){line(g,[[0,-35],[0,-4]],'#f0ece0',2.4);for(let i=0;i<4;i++)line(g,[[-11+i,-31+i*7],[11-i,-31+i*7]],'#f0ece0',2.6)}
  if(o.buttons)for(let i=0;i<3;i++)circ(g,0,-31+i*11,1.5,'#f4f6ff');
  if(o.text){g.fillStyle='#fff';g.font='11.5px Heavy';g.textAlign='center';g.fillText(o.text,0,-17)}
  g.translate(0,-39);g.rotate(-q.tilt*.6+.05*Math.sin(Math.PI*p));
  if(o.hat&&o.hat[0]==='hood')HATS.hood(g,o.hat[1]);else box(g,-14.6,-24,29.2,25,o.skin,2.4,.12);
  FACES[o.face](g);
  if(o.hair)HATS.hair(g,o.hair);
  if(o.hat&&o.hat[0]!=='hood')HATS[o.hat[0]](g,o.hat[1]);
  g.restore();
}
function noodle(g,x0,y0,x1,y1,bend,c,w){const mx=(x0+x1)/2+bend,my=(y0+y1)/2+Math.abs(bend)*.4;for(const[k,ww]of[[INK,w+2],[c,w]]){g.beginPath();g.moveTo(x0,y0);g.quadraticCurveTo(mx,my,x1,y1);g.strokeStyle=k;g.lineWidth=ww;g.lineCap='round';g.stroke()}}
// maskotka: kind rabbit|potato, skin normal|devil|vamp
function mascot(g,o,p,style){
  const q=pose(style,p);const R=o.kind==='rabbit',V=o.skin==='vamp',D=o.skin==='devil';
  const col=D?'#c8261c':V?(R?'#dcd5df':'#d3c3c8'):R?'#9c602c':'#eda62c';
  const foot=D||V?'#1a1012':R?'#f6f3ee':'#2f6fe0',hand=D?'#a81d16':V?'#cfc4cc':'#fbfaf6';
  shadow(g,28);g.save();g.translate(q.sway,-q.bob);
  for(const m of[-1,1]){const a=m<0?q.lL:q.lR,fx=13*m+a*26*m,fy=-4-a*16;noodle(g,10*m,-22,fx-2*m,fy,3*m,dk(col,.12),4.6);circ(g,fx+2*m,fy,7.6,foot,INK,1.1,4.6)}
  g.translate(0,-18);g.rotate(q.tilt*1.2);
  const W=R?28:26,H=R?58:62;
  if(V){for(const m of[-1,1])poly(g,[[0,-H+16],[(W+15)*m,-H+2],[(W+9)*m,-16],[12*m,-4]],'#b3121f',INK,1.2)}
  if(D)poly(g,[[W-4,-10],[W+13,-22],[W+11,-34],[W+20,-32],[W+17,-20],[W-2,-5]],'#7d120d',INK,.8);
  for(const m of[-1,1]){const[a,b]=m<0?q.aL:q.aR;const l=27,hx=(W-3)*m+Math.sin(a)*l*m,hy=-28+Math.cos(a)*l;noodle(g,(W-3)*m,-28,hx,hy,5*m*Math.cos(a),dk(col,.1),4.8);circ(g,hx,hy,5.8,hand,INK,1.1)}
  if(R)for(const m of[-1,1]){g.save();g.translate(12*m,-H+3);g.rotate(.13*m+.07*Math.sin(Math.PI*p+m));rr(g,-5.8,-27,11.6,31,5.6);g.fillStyle=col;g.fill();g.strokeStyle=INK;g.lineWidth=1.3;g.stroke();rr(g,-3,-23,6,23,3);g.fillStyle=D?'#5d0d0a':V?'#8d2736':'#f0a1a8';g.fill();g.restore()}
  if(D&&!R||D)for(const m of[-1,1])poly(g,[[13*m,-H+4],[21*m,-H+9],[25*m,-H-15]],'#ef2a1f',INK,1);
  const q2=g.createRadialGradient(-9,-H*.7,4,0,-H*.45,W*1.6);q2.addColorStop(0,lt(col,.22));q2.addColorStop(.6,col);q2.addColorStop(1,dk(col,.25));
  if(R)rr(g,-W,-H,W*2,H,13);else{g.beginPath();g.moveTo(-2,-H);g.bezierCurveTo(19,-H-2,W+1,-H+18,W,-26);g.bezierCurveTo(W-1,-5,15,1,-1,1);g.bezierCurveTo(-18,1,-W-1,-8,-W,-28);g.bezierCurveTo(-W+2,-H+14,-17,-H+1,-2,-H)}
  g.fillStyle=q2;g.fill();g.strokeStyle=INK;g.lineWidth=1.4;g.stroke();
  if(!R&&!D&&!V)for(const[x,y]of[[-17,-16],[16,-47],[18,-13],[-12,-52],[4,-9]])circ(g,x,y,1.3,'rgba(120,70,10,.4)');
  if(V&&R){poly(g,[[-W+2,-H+13],[-W+4,-H+3],[-10,-H+1],[0,-H+11],[10,-H+1],[W-4,-H+3],[W-2,-H+13],[0,-H+15]],'#1c141d')}
  if(V&&!R){poly(g,[[-22,-H+20],[-16,-H+5],[0,-H],[16,-H+5],[22,-H+20],[9,-H+13],[0,-H+22],[-9,-H+13]],'#1c141d')}
  if(R){rr(g,-13,-19,26,17,3);g.fillStyle=D?'#8d1710':'#fbfaf6';if(!D){g.fill();g.strokeStyle='rgba(0,0,0,.35)';g.lineWidth=.8;g.stroke()}
    if(!D&&!V){g.fillStyle='#d8171f';g.fillRect(-W+.8,-26.5,W*2-1.6,4.2);circ(g,0,-21.6,2.6,'#ffd23c',INK,.6)}}
  if(D){for(const m of[-1,1]){rr(g,11*m-5.2,-H+16,10.4,11,3);g.fillStyle='#ffd91c';g.fill();g.strokeStyle=INK;g.lineWidth=.9;g.stroke();rr(g,11*m-1.7-m,-H+17,3.4,9,1.6);g.fillStyle='#111';g.fill();line(g,[[4*m,-H+16],[19*m,-H+9]],'#111',2.8)}
    g.beginPath();g.moveTo(-18,-27);g.quadraticCurveTo(0,-20,18,-27);g.quadraticCurveTo(11,-9,0,-9);g.quadraticCurveTo(-11,-9,-18,-27);g.fillStyle='#260404';g.fill();g.save();g.clip();for(let i=-16;i<18;i+=5.4){poly(g,[[i,-27],[i+5.4,-27],[i+2.7,-17.5]],'#fff');poly(g,[[i,-8],[i+5.4,-8],[i+2.7,-14.5]],'#fff')}g.restore()}
  else if(V){for(const m of[-1,1]){circ(g,10*m,-H+24,5.4,'#ff2b3b',INK,1);circ(g,10*m,-H+24,2.4,'#5a0008');circ(g,10*m+1.6,-H+22.3,1.2,'#fff');line(g,[[4*m,-H+18],[16*m,-H+14]],'#111',2.2)}line(g,[[-9,-24],[0,-22],[9,-25]],'#111',1.5);poly(g,[[-6,-23.4],[-2.6,-22.6],[-4.4,-17]],'#fff',INK,.5);poly(g,[[3,-22.8],[6.4,-23.8],[5,-17.6]],'#fff',INK,.5);circ(g,5,-15.5,1.1,'#d01020')}
  else if(R){for(const m of[-1,1]){rr(g,11*m-5.4,-H+12,10.8,10.4,1.4);g.fillStyle='#fff';g.fill();g.strokeStyle=INK;g.lineWidth=1;g.stroke();rr(g,11*m-1.6,-H+14,5,6.4,1);g.fillStyle='#111';g.fill()}
    circ(g,0,-31.6,2.4,'#111',0,0,1.7);rr(g,-3.2,-30.2,6.4,3.8,.6);g.fillStyle='#fff';g.fill();g.strokeStyle=INK;g.lineWidth=.7;g.stroke();line(g,[[0,-30],[0,-26.6]],INK,.7)}
  else{for(const m of[-1,1]){circ(g,9.6*m,-H+22,8.4,'#fff',INK,1.2);circ(g,9.6*m+1.2*Math.sin(p*1.7),-H+22.6,4,'#111');circ(g,9.6*m+1.8,-H+20.8,1.4,'#fff');line(g,[[5*m,-H+10],[13*m,-H+8.4]],'#5b3208',1.6);circ(g,18*m,-H+33,2.8,'rgba(240,80,70,.45)')}
    const mo=4.6+1.2*Math.abs(Math.sin(Math.PI*p));circ(g,0,-20,5.6,'#7a0f16',INK,1.2,mo);circ(g,0,-20+mo*.45,3.2,'#f06a72',0,0,mo*.45)}
  g.translate(0,-H+2);
  if(!D&&!V&&(!o.hat||!R&&o.hat!=='propeller')){if(R)poly(g,[[-7,0],[-8,-7],[-4,-3],[0,-10],[3,-3],[7,-7],[7,0]],'#39b43a','#1d6b22',.7);else for(const m of[-1,1]){g.beginPath();g.moveTo(0,1);g.quadraticCurveTo(5*m,-10,16*m,-7);g.quadraticCurveTo(11*m,1,0,1);g.fillStyle='#46b83c';g.fill();g.strokeStyle='#1d6b22';g.lineWidth=.8;g.stroke()}}
  if(o.hat){g.translate(0,21);HATS[o.hat](g,o.hat==='party'?'#7a3fb8':undefined)}
  g.restore();
}
const S='#f0b98c',Y='#f7cf1d',B='#b0764a';
const H=o=>(g,p,s)=>human(g,o,p,s), M=o=>(g,p,s)=>mascot(g,o,p,s);
const huss={skin:S,shirt:'#1f5fdc',pants:'#152a66',text:'HUSS'};
const CAST={
 rabbit:[M({kind:'rabbit'}),1],potato:[M({kind:'potato'}),1],
 noob:[H({skin:Y,shirt:'#1c69b4',hand:Y,sleeve:'#1c69b4',pants:'#a2c038',shoe:'#a2c038',face:'smile'}),0],
 huss:[H({...huss,face:'shock',hat:['cap'],ball:1}),4],
 purple:[H({skin:B,shirt:'#8440c8',pants:'#17171d',shoe:'#f2b52a',face:'cool'}),2],
 red:[H({skin:S,shirt:'#cf3a3f',pants:'#232c48',face:'happy',hair:'#6b3a22'}),1],
 green:[H({skin:B,shirt:'#2f9450',pants:'#2b3040',face:'smile',hat:['beanie']}),3],
 hussP:[H({...huss,face:'happy',hat:['party']}),4],teal:[H({skin:B,shirt:'#2ba3ad',pants:'#2c3850',shoe:'#eab02c',face:'smile',hat:['party']}),0],
 rabbitP:[M({kind:'rabbit',hat:'party'}),1],potatoP:[M({kind:'potato',hat:'party'}),2],
 girlP:[H({skin:S,shirt:'#e3a92c',pants:'#8e2f4c',face:'happy',hair:'#6b3a22',hat:['party']}),0],
 noobP:[H({skin:Y,shirt:'#8a4fc9',pants:'#2c4a86',face:'smile',hat:['party']}),3],
 rabbitD:[M({kind:'rabbit',skin:'devil'}),4],potatoD:[M({kind:'potato',skin:'devil'}),2],
 zombie:[H({skin:'#6cc24a',shirt:'#4b525e',pants:'#34383f',shoe:'#5c4630',face:'zombie',hat:['cap','#2d3b30']}),1],
 hussF:[H({...huss,shirt:'#d02a2a',pants:'#4b1414',shoe:'#201416',face:'angry',hat:['fire'],ball:1}),4],
 skel:[H({skin:'#f0ece0',shirt:'#141419',pants:'#141419',shoe:'#f0ece0',face:'skull',ribs:1,hat:['horns']}),1],
 demon:[H({skin:'#c21f1a',shirt:'#1d1216',pants:'#1d1216',shoe:'#c21f1a',face:'demon',hat:['horns','#e8dcc4']}),3],
 noobN:[H({skin:Y,shirt:'#7fa0d6',pants:'#7fa0d6',shoe:'#dfe8f8',face:'sleepy',hat:['sleep']}),0],
 potatoN:[M({kind:'potato',hat:'sleep'}),1],hussN:[H({...huss,shirt:'#2a5cb8',pants:'#2a5cb8',face:'sleepy',hat:['sleep']}),3],
 girlN:[H({skin:S,shirt:'#d795b4',pants:'#d795b4',face:'sleepy',hair:'#6b3a22',hat:['sleep','#c86f98']}),2],rabbitN:[M({kind:'rabbit',hat:'sleep'}),0],
 potatoK:[M({kind:'potato',hat:'propeller'}),1],hussK:[H({...huss,face:'happy',hat:['propeller'],ball:1}),4],
 rabbitK:[M({kind:'rabbit',hat:'propeller'}),0],girlK:[H({skin:S,shirt:'#f4d9a8',overall:'#d8453f',pants:'#d8453f',face:'happy',hair:'#7a3b22'}),1],
 greenK:[H({skin:Y,shirt:'#3d9a4e',overall:'#2f7f8c',pants:'#2f7f8c',shoe:'#c8482f',face:'happy',hat:['propeller']}),0],
 rabbitV:[M({kind:'rabbit',skin:'vamp'}),1],potatoV:[M({kind:'potato',skin:'vamp'}),1],
 ghost:[H({skin:'#f3f4fa',shirt:'#eceef6',pants:'#e3e6f0',shoe:'#f3f4fa',face:'ghost'}),0],
 hood:[H({skin:'#3d3166',shirt:'#40336c',pants:'#2d2450',shoe:'#1b1533',face:'hood',hat:['hood','#40336c']}),4],
 hussH:[H({...huss,shirt:'#1d4390',pants:'#142c62',hand:'#1d4390',shoe:'#0f1f48',face:'hood',hat:['hood','#1d4390']}),2],
};
// rekwizyty: (0,0) dół środek, szer. ok. 100
const balloon=(g,x,y,c,r=11,to)=>{if(to)line(g,[[x,y+r],to],'rgba(230,230,240,.7)',.8);const q=g.createRadialGradient(x-r*.35,y-r*.45,1,x,y,r*1.3);q.addColorStop(0,lt(c,.5));q.addColorStop(.5,c);q.addColorStop(1,dk(c,.25));circ(g,x,y,r,q,0,0,r*1.18);poly(g,[[x-2,y+r*1.3],[x+2,y+r*1.3],[x,y+r*1.1]],dk(c,.2))};
const gift=(g,x,y,w,h,c,k)=>{box(g,x,y-h,w,h,c,1,.18);g.fillStyle=k;g.fillRect(x+w*.4,y-h,w*.18,h);};
const PROPS={
 castle(g){box(g,-50,-20,100,20,'#3a8fc4',6);['#d8464a','#48b45c','#e8b63c','#d8464a','#48b45c'].forEach((c,i)=>{const x=-46+i*18.5;box(g,x,-66,17.5,52,c,3);poly(g,[[x,-66],[x+17.5,-66],[x+8.7,-86]],'#f3e8c8',INK,1)});balloon(g,40,-92,'#e8a92c',11,[36,-70])},
 gifts(g){balloon(g,-16,-112,'#47b35e',12,[-6,-46]);balloon(g,18,-120,'#d8464a',12,[2,-46]);gift(g,-40,0,34,30,'#4aa3d8','#f4e6b0');gift(g,-4,0,38,26,'#8a55c4','#f0c0dc');gift(g,-20,-28,28,22,'#e8b63c','#d8464a')},
 cake(g){line(g,[[-30,-30],[-30,0]],'#6b4426',5);line(g,[[30,-30],[30,0]],'#6b4426',5);box(g,-42,-36,84,8,'#8a5a32',2);box(g,-31,-62,62,26,'#f6d9cf',4);box(g,-21,-84,42,22,'#f3c4c4',4);line(g,[[-30,-55],[30,-55]],'#d8464a',2.4);for(const x of[-11,0,11]){line(g,[[x,-84],[x,-96]],'#4aa3d8',3);circ(g,x,-101+Math.sin(g.__t*11+x),2.6,'#ffd23c',0,0,4.4)}balloon(g,-40,-108,'#e8b63c',11,[-34,-40])},
 balloons(g){const c=['#e8b63c','#47b35e','#3f8fd8','#d8464a','#8a55c4','#3f8fd8','#e8a92c'];[[-22,-128],[4,-138],[26,-122],[-32,-104],[-8,-112],[14,-102],[34,-98]].forEach(([x,y],i)=>balloon(g,x+2*Math.sin(g.__t*2+i),y,c[i],13,[0,-18]));gift(g,-9,0,18,18,'#d8464a','#fff')},
 cauldron(g){for(let i=-3;i<=3;i++)poly(g,[[i*9-7,0],[i*9+7,0],[i*9,-20-4*Math.sin(g.__t*10+i*2)]],i%2?'#ff7a1f':'#ffb52a');circ(g,0,-44,38,'#241f2c',INK,1.4,31);circ(g,0,-68,34,'#3a3344',INK,1.4,8);circ(g,0,-68,29,'#f08a1e',0,0,5.8);for(let i=0;i<4;i++)circ(g,-18+i*12,-72-5*Math.abs(Math.sin(g.__t*3+i)),5.4-i%2,'#e09a22','#8a4c0c',.8);circ(g,-10,-92-6*Math.sin(g.__t*2),2.4,'#e09a22')},
 fire(g){const w=Math.sin(g.__t*9)*4;for(let i=0;i<5;i++)circ(g,-34+i*17,-5,11,'#2c1c18',INK,1,7);const f=(k,c)=>{g.beginPath();g.moveTo(-32*k,-8);g.bezierCurveTo(-46*k,-50*k,-20*k,-60*k,-22*k+w,-92*k);g.bezierCurveTo(-8*k,-78*k,-6*k,-90*k,4*k-w,-128*k);g.bezierCurveTo(14*k,-92*k,30*k,-86*k,28*k+w,-66*k);g.bezierCurveTo(44*k,-44*k,40*k,-20*k,30*k,-8);g.closePath();g.fillStyle=c;g.fill()};f(1,'#e8481a');f(.76,'#ff7f1f');f(.46,'#ffd042')},
 volcano(g){poly(g,[[-54,0],[-36,-62],[-16,0]],'#38201d',INK,1);poly(g,[[18,0],[40,-54],[56,0]],'#38201d',INK,1);poly(g,[[-34,0],[-6,-104],[4,-118],[14,-100],[36,0]],'#472825',INK,1.2);for(const[c,w]of[['rgba(255,110,20,.35)',8],['#ff8a2a',3]])line(g,[[2,-114],[-4,-84],[8,-62],[-4,-38],[4,-14],[2,0]],c,w)},
 flowers(g){[['#e79ac0',-34,-50],['#f0dc7a',-18,-66],['#9cc0f0',0,-74],['#e79ac0',14,-54],['#c4a0e8',30,-66],['#f0dc7a',42,-46]].forEach(([c,x,y],i)=>{const s=2*Math.sin(g.__t*2.2+i);line(g,[[x*.8,0],[x+s,y]],'#3c8a62',2.4);for(let k=0;k<6;k++)circ(g,x+s+6*Math.cos(k*1.047),y+6*Math.sin(k*1.047),4.4,c,'rgba(20,25,40,.5)',.6);circ(g,x+s,y,3.8,'#fbe9a0')})},
 sheep(g){const b=2*Math.sin(g.__t*4);for(const x of[-18,-6,12,22])line(g,[[x,-18],[x,-1]],'#33323c',5);g.save();g.translate(0,b);for(const[x,y,r]of[[-20,-34,16],[-4,-44,18],[16,-42,17],[27,-30,14],[8,-26,17],[-12,-25,16]])circ(g,x,y,r+1,INK);for(const[x,y,r]of[[-20,-34,16],[-4,-44,18],[16,-42,17],[27,-30,14],[8,-26,17],[-12,-25,16]])circ(g,x,y,r,'#efece2');circ(g,-36,-34,10.5,'#4a4852',INK,1,13);line(g,[[-41,-36],[-37,-35]],'#fff',1.4);line(g,[[-33,-35],[-30,-36]],'#fff',1.4);g.restore()},
 tree(g){box(g,-6,-20,12,20,'#5d4630',1);[[44,-16,-62],[36,-46,-90],[26,-76,-122]].forEach(([w,y,t])=>poly(g,[[-w,y],[w,y],[0,t]],'#1f6b5c','#12352f',1.4))},
 house(g){box(g,-46,-56,92,56,'#ecc960',2,.08);poly(g,[[-54,-54],[-40,-88],[40,-88],[54,-54]],'#c4443c',INK,1.4);circ(g,0,-71,9,'#f3dfa0',INK,1.2);for(let i=0;i<8;i++)poly(g,[[-46+i*11.5,-54],[-34.5+i*11.5,-54],[-40+i*11.5,-44]],['#3f8fd8','#d8464a','#47b35e'][i%3]);box(g,-10,-38,20,38,'#3f8fb8',1);for(const x of[-37,17]){box(g,x,-38,20,20,'#fff0b0',1,0);line(g,[[x+10,-38],[x+10,-18]],'#8a5a32',1.6);line(g,[[x,-28],[x+20,-28]],'#8a5a32',1.6)}},
 slide(g){for(const x of[-44,-24])line(g,[[x,0],[x,-84]],'#3a6fa8',4);for(let i=1;i<7;i++)line(g,[[-44,-i*12],[-24,-i*12]],'#3a6fa8',3);poly(g,[[-52,-88],[-16,-88],[-34,-112]],'#3f9f6a',INK,1.2);for(const[c,w]of[[INK,15],['#df5348',12]]){g.beginPath();g.moveTo(-22,-70);g.bezierCurveTo(4,-66,8,-10,50,-8);g.strokeStyle=c;g.lineWidth=w;g.lineCap='round';g.stroke()}},
 swing(g){for(const x of[-42,42]){line(g,[[x,-96],[x-11,0]],'#d9a033',5);line(g,[[x,-96],[x+11,0]],'#d9a033',5)}line(g,[[-46,-96],[46,-96]],'#d9a033',6);[-18,18].forEach((x,i)=>{const s=12*Math.sin(g.__t*2.6+i*2);for(const d of[-7,7])line(g,[[x+d,-96],[x+d+s,-26]],'#c8ccd8',1.4);line(g,[[x-9+s,-26],[x+9+s,-26]],i?'#3f8fd8':'#d8464a',5)})},
 blocks(g){const b=(x,y,c,l)=>{box(g,x,y-32,32,32,c,3);g.fillStyle='#fff';g.font='23px Heavy';g.textAlign='center';g.fillText(l,x+15,y-8)};b(-46,0,'#3f8fb8','A');b(-12,0,'#d8564f','B');b(-30,-33,'#47a566','C');circ(g,38,-14,14,'#eab33a',INK,1.2);g.beginPath();g.ellipse(38,-14,5,14,0,0,7);g.strokeStyle='#8a5a12';g.lineWidth=1.2;g.stroke()},
 mushrooms(g){[[0,-92,28,'#6f8fe8'],[-30,-48,19,'#46c0b0'],[32,-56,18,'#a47ae8']].forEach(([x,y,r,c])=>{const q=g.createRadialGradient(x,y,2,x,y,r*2);q.addColorStop(0,c+'66');q.addColorStop(1,c+'00');circ(g,x,y,r*2,q);line(g,[[x,0],[x,y]],'#cfc8ea',r*.34);g.beginPath();g.ellipse(x,y,r,r*.95,0,Math.PI,0);g.closePath();g.fillStyle=c;g.fill();g.strokeStyle=INK;g.lineWidth=1.2;g.stroke();for(const[a,b]of[[-.5,-.35],[.15,-.62],[.55,-.28]])circ(g,x+a*r,y+b*r,r*.15,'#e8f0ff')})},
 portal(g){const q=g.createRadialGradient(0,-48,3,0,-48,62);q.addColorStop(0,'rgba(190,130,255,.7)');q.addColorStop(1,'rgba(120,60,230,0)');circ(g,0,-48,62,q);const sh=(w,h)=>{g.beginPath();g.moveTo(-w,0);g.lineTo(-w,-h);g.arc(0,-h,w,Math.PI,0);g.lineTo(w,0);g.closePath()};sh(40,62);g.fillStyle='#554a78';g.fill();g.strokeStyle=INK;g.lineWidth=1.4;g.stroke();for(let i=0;i<=8;i++){const a=Math.PI+i*Math.PI/8;line(g,[[28*Math.cos(a),-62+28*Math.sin(a)],[40*Math.cos(a),-62+40*Math.sin(a)]],'#2b2444',1.4)}for(let y=-48;y<0;y+=15)for(const m of[-1,1])line(g,[[28*m,y],[40*m,y]],'#2b2444',1.4);sh(28,62);const r=g.createRadialGradient(0,-50,2,0,-50,48);r.addColorStop(0,'#f0dcff');r.addColorStop(.35,'#a765f4');r.addColorStop(1,'#4a1fa8');g.fillStyle=r;g.fill();g.beginPath();for(let a=0;a<14;a+=.2){const k=a*1.55,x=k*Math.cos(a-g.__t*3),y=-52+k*Math.sin(a-g.__t*3);a?g.lineTo(x,y):g.moveTo(x,y)}g.strokeStyle='rgba(240,220,255,.7)';g.lineWidth=1.8;g.stroke()},
 eyes(g){rr(g,-17,-78,34,78,8);g.fillStyle='rgba(6,4,14,.55)';g.fill();for(const m of[-1,1])circ(g,7*m,-64,4,'#ffd45a',0,0,4.6)},
 lamp(g){line(g,[[0,0],[0,-104]],'#2c3444',4);const q=g.createRadialGradient(0,-112,3,0,-112,46);q.addColorStop(0,'rgba(255,225,140,.6)');q.addColorStop(1,'rgba(255,225,140,0)');circ(g,0,-112,46,q);box(g,-9,-124,18,20,'#ffe39a',3,0);poly(g,[[-13,-124],[13,-124],[0,-135]],'#2c3444',INK,1)},
 tower(g){box(g,-20,-120,40,120,'#2d2450',1);for(const x of[-22,-6,10])box(g,x,-132,12,14,'#2d2450',1);rr(g,-7,-104,14,24,7);g.fillStyle='#8a5cf0';g.fill();for(let i=0;i<5;i++)line(g,[[-20+(i%2)*9,-20-i*13],[-6+(i%2)*9,-20-i*13]],'#1b1533',1.6);for(const m of[-1,1])circ(g,5*m,-54,2.2,'#ffd45a')}
};
module.exports={CAST,PROPS,rr,poly,circ,line,lt,dk,mix,box,HATS,__human:human};
