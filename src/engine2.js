// Silnik v2 (1.01.2027): nogi w skarpetach i nogawkach, tupnięcie z zamachem i zgnieceniem, fale i iskry przy trafieniu, kamera w bicie, gęstsze żywe sceny.
// Włącza się przez v2:{...} w pliku piosenki. Stare filmy zostają na engine.js.
const {createCanvas}=require('@napi-rs/canvas');const {Engine,THEMES,shoeSprite}=require('./engine.js');const A=require('./art.js');const {CAST,PROPS,rr,poly,circ,line,lt,dk}=A;
const W=1080,HH=1920,HZ=132,V=.00095,PB=1372,HITY=1343,Z0=1/(HITY-HZ),PI=Math.PI,sin=Math.sin,cos=Math.cos,abs=Math.abs,max=Math.max,min=Math.min,exp=Math.exp;
const sAt=(t,tp)=>{const q=Z0+V*(tp-t);return q>1e-5?1/q:0},rnd=i=>{const x=sin(i*127.1+11.7)*43758.5453;return x-Math.floor(x)};
const hex=c=>c.length===4?'#'+[...c.slice(1)].map(x=>x+x).join(''):c,rgba=(c,a)=>{const n=parseInt(hex(c).slice(1),16);return`rgba(${n>>16},${n>>8&255},${n&255},${max(0,a)})`};
const ease=x=>x<0?0:x>1?1:x*x*(3-2*x);
const umriss=g=>{g.beginPath();g.moveTo(18,0);g.bezierCurveTo(70,2,92,70,92,145);g.bezierCurveTo(92,205,77,240,74,300);g.bezierCurveTo(72,340,70,370,66,400);g.bezierCurveTo(55,445,25,458,0,458);g.bezierCurveTo(-25,458,-55,445,-64,400);g.bezierCurveTo(-70,370,-71,330,-73,290);g.bezierCurveTo(-77,240,-95,200,-95,145);g.bezierCurveTo(-95,60,-40,2,18,0);g.closePath()};
// but v2: gruba podeszwa (bok widoczny), połysk, faktura, przeszycia, odblask
function schuh2(c,sk={}){const k=1.3,base=shoeSprite(c,sk),cv=createCanvas(300*k,560*k),g=cv.getContext('2d');g.scale(k,k);g.translate(150,40);const so=hex(sk.sole||'#e9e9ed'),bo=hex(sk.body||'#f2f2f5');
  for(let i=20;i>=0;i-=2){g.save();g.translate(0,i);umriss(g);g.lineJoin='round';g.lineWidth=13;g.strokeStyle=i>14?'#15161d':i>10?dk(so,.45):dk(so,.24);g.stroke();g.fillStyle=i>14?'#15161d':dk(so,.3);g.fill();g.restore()}
  umriss(g);g.lineWidth=13;g.strokeStyle=so;g.stroke();
  // sam but bez wypalonego cienia: przytnij do obrysu
  g.save();umriss(g);g.clip();g.drawImage(base.cv,-150,-40,base.cv.width/base.k,base.cv.height/base.k);
  g.fillStyle='rgba(0,0,0,.07)';for(let y=4;y<115;y+=9)for(let x=-84+(y/9|0)%2*4.5;x<90;x+=9){g.beginPath();g.arc(x,y,1.5,0,7);g.fill()}
  let q=g.createRadialGradient(-26,44,4,-20,60,96);q.addColorStop(0,'rgba(255,255,255,.62)');q.addColorStop(.45,'rgba(255,255,255,.16)');q.addColorStop(1,'rgba(255,255,255,0)');g.fillStyle=q;g.fillRect(-120,-10,240,190);
  q=g.createLinearGradient(-95,0,95,0);q.addColorStop(0,'rgba(0,0,0,.34)');q.addColorStop(.2,'rgba(0,0,0,0)');q.addColorStop(.74,'rgba(0,0,0,0)');q.addColorStop(1,'rgba(0,0,0,.4)');g.fillStyle=q;g.fillRect(-120,-10,240,480);
  for(const m of[-1,1]){g.beginPath();g.moveTo(72*m,150);g.quadraticCurveTo(50*m,215,62*m,300);g.strokeStyle=rgba(lt(bo,.55),.85);g.lineWidth=7;g.stroke();g.beginPath();g.moveTo(82*m,168);g.quadraticCurveTo(62*m,222,70*m,290);g.lineWidth=4;g.stroke()}
  g.restore();umriss(g);g.lineWidth=2.4;g.strokeStyle='rgba(8,9,16,.75)';g.stroke();
  return{cv,k}}
const WORT={de:['PERFEKT!','STARK!','BÄM!','KRASS!'],en:['PERFECT!','NICE!','BOOM!','INSANE!']};
class Engine2 extends Engine{
  constructor(S){super(S);const X=this.x=S.v2||{};this.all=S.notes;this.s2=S.worlds.map(w=>{const o={};for(const k in this.L){const b=w.shoes||S.shoes&&S.shoes[k]||{};o[k]=schuh2(this.L[k][2],b[k]||b)}return o});
    // drugi rząd postaci dalej od drogi = gęstsza scena
    for(const w of S.worlds){if(w.dicht)continue;w.dicht=1;const F=w.obj.filter(o=>o.c),add=[];F.forEach((o,i)=>{if(i%3!==2)add.push({...o,t:o.t+.27,hint:1,side:o.side,c:F[(i*5+3)%F.length].c})});w.obj=[...w.obj,...add].sort((a,b)=>b.t-a.t)}
    this.vig=createCanvas(W,HH);const g=this.vig.getContext('2d');let q=g.createLinearGradient(0,1420,0,1920);q.addColorStop(0,'rgba(0,0,12,0)');q.addColorStop(1,'rgba(0,0,12,.34)');g.fillStyle=q;g.fillRect(0,0,W,HH)}
  last(t){let a=null;for(const n of this.all){if(n.t>t)break;a=n}return a}
  beat(t,w){return exp(-((((t-w.at)/w.beat)%1+1)%1)*5)}
  fever(t){let n=0;for(const h of this.all){if(h.t>t)break;n++}return{n,f:min(1,max(0,(n-12)/30))}}
  sprite(t,o,wl){const g=this.g,s=sAt(t,o.t);if(!s||s>4200||s<250)return;const k=o.prop?s*.0036:s*.0029*(o.hint?.9:1),x=540+o.side*(o.prop?.62:o.hint?.6:.385)*s;if(x<-420*k*.3-60*k||x>W+90*k)return;
    // skok w bicie: wybicie, lot, lądowanie ze zgnieceniem
    const ph=((((t-wl.at)/wl.beat+(o.hint?.5:0))%1)+1)%1,f=o.prop?0:max(0,sin(PI*min(1,ph/.72))),sq=o.prop?.05*exp(-ph*6):ph>.72?.1*sin(PI*(ph-.72)/.28):0;
    g.save();g.translate(x,HZ+s);if(!o.prop){g.save();g.scale(1,.2);circ(g,0,0,k*(38-12*f),`rgba(0,0,0,${.34-.14*f})`);g.restore()}
    g.scale(k*(1+sq),k*(1-sq));g.translate(0,-15*f);g.__t=t;if(o.prop)PROPS[o.prop](g);else{const[c,d]=CAST[o.c];c(g,(t-wl.at)/wl.beat,d+(o.i%7===6?1:0))}g.restore()}
  tile(t,n){super.tile(t,n);const g=this.g,B=n.l==='B',[x0,x1,c0]=B?[-.281,.281,'#ffffff']:this.L[n.l],hold=n.d>0,c=B?'#ffffff':c0,dt=n.t-t;if(t>n.t+(hold?n.d:0))return;
    let qf=Z0+V*dt,qb=qf+(hold?V*n.d:.00016);if(hold)qf=max(qf,1/(PB-HZ));if(qf>.0030)return;const f=1/qf,b=1/min(qb,.0042),yf=HZ+f,yb=HZ+b,X=(x,s)=>540+x*s;if(yb>=yf)return;
    const near=min(1,max(0,1-dt/.8)),i=.012;
    g.save();g.beginPath();g.moveTo(X(x0,b),yb);g.lineTo(X(x1,b),yb);g.lineTo(X(x1,f),yf);g.lineTo(X(x0,f),yf);g.closePath();g.clip();let q=g.createLinearGradient(0,yb,0,yb+(yf-yb)*.55);q.addColorStop(0,`rgba(255,255,255,${.34+.3*near})`);q.addColorStop(1,'rgba(255,255,255,0)');g.fillStyle=q;g.fillRect(0,yb,W,(yf-yb)*.55);
    if(hold){for(let j=0;j<7;j++){const u=((t*1.6+j/7)%1),s=b+(f-b)*u;line(g,[[X((x0+x1)/2-.06,s),HZ+s],[X((x0+x1)/2,s),HZ+s+.05*s],[X((x0+x1)/2+.06,s),HZ+s]],'rgba(255,255,255,.55)',.012*s)}}g.restore();
    poly(g,[[X(x0+i,b),yb+.006*b],[X(x1-i,b),yb+.006*b],[X(x1-i,f),yf-.008*f],[X(x0+i,f),yf-.008*f]],null,rgba(lt(hex(c),.6),.35+.6*near),.0055*f)}
  pads(t){const g=this.g;super.pads(t);for(const k in this.L){const[a,b,c]=this.L[k],cx=540+(a+b)/2*1145,cy=1277;let nx=null;for(const n of this.hits[k])if(n.t>t){nx=n;break}
      const Q=gr=>{const s0=1182-HZ,s1=PB-HZ;return[[540+a*s0,1182],[540+b*s0,1182],[540+b*s1,PB],[540+a*s1,PB]].map(([x,y])=>[cx+(x-cx)*gr,cy+(y-cy)*gr])};
      // ramka zbliżająca się do pola: domyka się dokładnie w uderzeniu
      if(nx&&nx.t-t<.42){const u=(nx.t-t)/.42;g.lineJoin='round';poly(g,Q(1+.55*u),null,rgba(nx.l==='B'?'#ffffff':lt(c,.45),(1-u)*.9),3+5*(1-u))}}}
  // efekty trafienia: słup światła, fale na drodze, odłamki kafla, iskry, tematyczne drobiazgi
  treffer(t,w){const g=this.g,T=THEMES[w.theme];for(let i=0;i<this.all.length;i++){const n=this.all[i];if(n.t>t)break;const ks=n.l==='B'?['L','R']:[n.l],held=n.d&&t<n.t+n.d,d=t-n.t;if(d>.75&&!held)continue;
      for(const k of ks){const[a,b,c]=this.L[k],cx=540+(a+b)/2*1145,cy=1262,big=n.l==='B'?1.25:1,C=n.l==='B'?'#ffe27a':c,sd=i*31+(k==='R'?500:0);
        if(d<.3||held){const v=held?.55+.2*sin(t*40):(1-d/.3);g.save();g.globalCompositeOperation='lighter';const q=g.createLinearGradient(0,620,0,1330);q.addColorStop(0,rgba(C,0));q.addColorStop(1,rgba(C,.6*v));const e=(x,y)=>540+x*(y-HZ);poly(g,[[e(a,620),620],[e(b,620),620],[e(b,1330),1330],[e(a,1330),1330]],q);const r=g.createRadialGradient(cx,cy,10,cx,cy,250*big);r.addColorStop(0,rgba('#ffffff',.75*v));r.addColorStop(.3,rgba(C,.5*v));r.addColorStop(1,rgba(C,0));g.fillStyle=r;g.fillRect(cx-280,cy-280,560,560);g.restore()}
        for(const[dl,co,lw]of[[0,'#ffffff',13],[.07,C,9]]){const e=(d-dl)/.42;if(e<=0||e>=1)continue;const r=(95+250*(1-Math.pow(1-e,3)))*big;g.beginPath();g.ellipse(cx,cy+40,r,r*.42,0,0,7);g.strokeStyle=rgba(co,(1-e)*.9);g.lineWidth=lw*(1-e)+1;g.stroke()}
        if(d<.55){for(let j=0;j<8;j++){const an=-PI*(.08+.84*rnd(sd+j)),sp=(520+620*rnd(sd+j+9))*big,x=cx+cos(an)*sp*d+(rnd(sd+j+3)-.5)*130,y=cy-40+sin(an)*sp*d+1500*d*d,z=(13+17*rnd(sd+j+5))*(1-d/.6);g.save();g.translate(x,y);g.rotate(rnd(sd+j)*6+d*13*(j%2?1:-1));poly(g,[[-z,-z*.6],[z*.9,-z*.8],[z*.5,z*.9],[-z*.7,z*.6]],j%3?C:'#ffffff',rgba('#000000',.35),1.5);g.restore()}
          g.lineCap='round';for(let j=0;j<12;j++){const an=-PI*rnd(sd+j+60),sp=(700+900*rnd(sd+j+70))*big,e=max(0,d-.035),x=cx+cos(an)*(90+sp*d),y=cy+20+sin(an)*(60+sp*d*.8)+900*d*d,x2=cx+cos(an)*(90+sp*e),y2=cy+20+sin(an)*(60+sp*e*.8)+900*e*e;g.strokeStyle=rgba(j%2?'#fff3b8':lt(hex(C),.5),1-d/.55);g.lineWidth=5*(1-d/.55)+.5;g.beginPath();g.moveTo(x,y);g.lineTo(x2,y2);g.stroke()}}
        if(T.deco&&d<.7)for(let j=0;j<3;j++){const an=-PI*(.2+.6*rnd(sd+j+20)),sp=430+330*rnd(sd+j+22),x=cx+cos(an)*sp*d*1.3,y=cy-90+sin(an)*sp*d+820*d*d;g.save();g.globalAlpha=min(1,(.7-d)/.25);g.translate(x,y);g.scale(1.25,1.25);g.rotate(sin(sd+j)*d*5);g.__t=t;T.deco(g,i+j);g.restore()}
        if(held)for(let j=0;j<16;j++){const u=(t*2.6+j/16)%1,an=-PI*rnd(j+Math.floor(t*2.6+j/16)*7),r=70+230*u;circ(g,cx+cos(an)*r,cy+30+sin(an)*r*.8,5.5*(1-u),rgba(j%2?'#fff3b8':lt(hex(C),.4),1-u))}}}}
  // noga z ruchem: zamach → tupnięcie dokładnie w n.t → zgniecenie → sprężyna
  pose(t,k,w){const H=this.hits[k];let nx=null,la=null;for(const n of H){if(n.t>t){nx=n;break}la=n}const held=la&&la.d&&t<la.t+la.d,e=la?t-la.t-(held?0:0):9,gap=nx?nx.t-(la?la.t+(la.d||0):-9):9,T=min(.46,max(.17,gap*.92)),b=(nx&&nx.l==='B'?1.25:1)*min(1,.5+T*1.15);
    let up=0;for(const q of this.s.stops||[]){const u=t-q.t;if(u>-.3&&u<.2)up=Math.max(up,1.15*(u<-.12?ease((u+.3)/.18):u>.06?1-ease((u-.06)/.14):1))}if(nx&&!held){const u=1-(nx.t-t)/T;if(u>0)up=max(up,(u<.66?ease(u/.66):1-Math.pow((u-.66)/.34,2.4))*b)}
    const im=held?.55+.18*sin(t*46):e<.34?exp(-e*17)*cos(e*26):0,idle=this.beat(t,w);return{up:max(0,up),im:up>.9?0:im,idle,held,b:la&&la.l==='B'}}
  bein(x,y,m,sk,P,t,w){const g=this.g,X=this.x,st=(w.bein||{}),so=hex(st.socke||'#ffffff'),s2=hex(st.streif||sk.body||'#e5243b'),ho=hex(st.hose||'#33508a'),hy=w.haut||'#f0b98c',yE=HH+40,xE=540+m*132+(x-540-m*175)*.4,lg=(u,o)=>[x+(xE-x)*u+o*(39+62*u),y+(yE-y)*u];
    const teil=(u0,u1,c,z=0)=>{const q=g.createLinearGradient(x-90,0,x+90,0);q.addColorStop(0,dk(c,.42));q.addColorStop(.28,c);q.addColorStop(.52,lt(c,.2));q.addColorStop(.78,c);q.addColorStop(1,dk(c,.46));const a=lg(u0,-1),b=lg(u0,1),d=lg(u1,1),e=lg(u1,-1);g.beginPath();g.moveTo(a[0]-z,a[1]);g.quadraticCurveTo((a[0]+b[0])/2,a[1]-16,b[0]+z,b[1]);g.lineTo(d[0]+z,d[1]);g.quadraticCurveTo((d[0]+e[0])/2,d[1]-16,e[0]-z,e[1]);g.closePath();g.fillStyle=q;g.fill()};
    g.save();g.shadowColor='rgba(0,0,0,.55)';g.shadowBlur=22;g.shadowOffsetY=6;teil(0,.5,so);g.restore();for(const[a,b]of[[.13,.19],[.24,.3]])teil(a,b,s2);for(let i=0;i<6;i++){const o=-.75+i*.3;line(g,[lg(.02,o),lg(.34,o)],'rgba(0,0,0,.08)',2.5)}
    teil(.38,1,ho,9);teil(.38,.46,lt(ho,.14),14);const a=lg(.46,-1),b=lg(.46,1);line(g,[[a[0]-12,a[1]-3],[b[0]+12,b[1]-3]],'rgba(0,0,0,.35)',4);g.setLineDash([12,9]);line(g,[[a[0]-8,a[1]-16],[b[0]+8,b[1]-16]],rgba('#ffd98a',.8),3);g.setLineDash([]);line(g,[lg(.47,m*.86),lg(1,m*.86)],rgba('#ffd98a',.55),3);for(let i=0;i<3;i++)line(g,[lg(.54+i*.13,-.5+.2*i),lg(.57+i*.13,.25+.2*i)],'rgba(0,0,0,.16)',7)}
  shoes(t){const g=this.g,wi=this.worldAt(t),w=this.s.worlds[wi];for(const k in this.L){const m=this.L[k][3],P=this.pose(t,k,w),sp=this.s2[wi][k],sk=(w.shoes&&(w.shoes[k]||w.shoes))||{};
      const u=P.up,im=P.im,x=540+this.x0[k]+m*16*u+7*sin(PI*(t-w.at)/w.beat),y=1378-76*u+15*im+4*P.idle*(1-min(1,u)),rot=m*(.045+.1*u)+.03*sin(PI*(t-w.at)/w.beat),sc=1+.15*u-.02*im,sx=sc*(1+.085*im),sy=sc*(1-.12*u)*(1-.085*im);
      // cień oddziela się od buta, gdy stopa idzie w górę
      g.save();g.translate(-3000/g.getTransform().a,0);g.translate(540+this.x0[k]+m*26*u+12,1392+46*u);g.rotate(m*.045);g.scale(.98-.12*u,.98-.16*u);g.translate(0,-230);g.shadowColor=`rgba(0,0,0,${.62-.25*u})`;g.shadowBlur=20+46*u;g.shadowOffsetX=3000;umriss(g);g.fillStyle='#000';g.fill();g.restore();
      const {f}=this.fever(t);if(f>.05){g.save();g.globalCompositeOperation='lighter';const c=hex(sk.sole||'#ffffff'),r=g.createRadialGradient(x,y,60,x,y,330);r.addColorStop(0,rgba(c,.34*f*(.5+.5*P.idle)));r.addColorStop(1,rgba(c,0));g.fillStyle=r;g.fillRect(x-340,y-340,680,680);g.restore()}
      g.save();g.translate(x,y+210*sy);g.rotate(rot);g.translate(0,-210*sy);g.scale((m>0?-1:1)*sx,sy);g.translate(0,-230);if(P.held)g.translate(2.5*sin(t*90),0);g.drawImage(sp.cv,-150,-40,sp.cv.width/sp.k,sp.cv.height/sp.k);g.restore();
      const oy=(345-230)*sy;this.bein(x-sin(rot)*(oy-210*sy),y+210*sy+cos(rot)*(oy-210*sy),m,sk,P,t,w)}}
  urteil(t){const g=this.g,n=this.last(t);if(!n||this.s.vote&&t>=this.s.vote.t)return;const d=t-n.t;if(d>.42)return;const i=this.all.indexOf(n);if(this.s.combo&&this.s.combo[i+1])return;const L=WORT[this.x.lang||'de'],T=n.l==='B'?L[2+(i%2)]:L[i%5===3?1:0],x=n.l==='B'?540:540+this.x0[n.l]*.98,z=d<.07?.5+.75*d/.07:d<.14?1.25-.25*(d-.07)/.07:1;
    g.save();g.globalAlpha=min(1,(.42-d)/.14);g.translate(x,1062-46*d);g.rotate(n.l==='B'?0:this.L[n.l][3]*.06);g.scale(z,z);g.font=(n.l==='B'?84:56)+'px Heavy';g.textAlign='center';g.lineJoin='round';g.strokeStyle='#150c33';g.lineWidth=16;g.strokeText(T,0,0);const q=g.createLinearGradient(0,-50,0,8);q.addColorStop(0,'#ffffff');q.addColorStop(1,n.l==='B'?'#ffd21f':lt(this.L[n.l][2],.5));g.fillStyle=q;g.fillText(T,0,0);g.restore()}
  // światło na horyzoncie w bicie + smugi prędkości w dropie
  // pułapka (S.stops): czerwony kafel na całą szerokość, nie tupać; nie liczy się do kroków
  falle(t){const g=this.g;for(let j=(this.s.stops||[]).length-1;j>=0;j--){const n=this.s.stops[j],dt=n.t-t;if(dt>2.3||dt<-.34)continue;const qf=Z0+V*dt,qb=qf+.00017;if(qf<=.00003)continue;const f=1/qf,b=1/qb,yf=HZ+f,yb=HZ+b,X=(x,s)=>540+x*s,bl=.5+.5*sin(t*22);if(yb>HH)continue;
      const P=[[X(-.29,b),yb],[X(.29,b),yb],[X(.29,f),yf],[X(-.29,f),yf]];g.save();if(dt>1.9)g.globalAlpha=(2.3-dt)/.4;if(dt<0)g.globalAlpha=1+dt/.34;poly(g,[[X(-.29,f),yf-1],[X(.29,f),yf-1],[X(.29,f),yf+.03*f],[X(-.29,f),yf+.03*f]],'#6b0a14');poly(g,P,'#e5132e');g.save();g.beginPath();P.forEach((a,i)=>i?g.lineTo(...a):g.moveTo(...a));g.closePath();g.clip();for(let i=-5;i<6;i++){const a=i*.116,e=.029;poly(g,[[X(a-e+.05,b),yb],[X(a+e+.05,b),yb],[X(a+e-.05,f),yf],[X(a-e-.05,f),yf]],'rgba(20,10,20,.42)')}g.restore();poly(g,P,null,rgba('#ffffff',.55+.45*bl),.007*f);
      const s=1/(qf+.00008),px=.06*s;g.translate(540,HZ+s);g.scale(1,.72);g.font=px+'px Heavy';g.textAlign='center';g.lineJoin='round';g.strokeStyle='#3a0410';g.lineWidth=px*.2;const T=n.x||'STOPP!';g.strokeText(T,0,px*.3);g.fillStyle='#ffffff';g.fillText(T,0,px*.3);g.restore()}}
  // tabliczka poziomu (S.level): LEVEL n z paskiem trudności
  levels(t){const g=this.g,S=this.s;for(const L of S.level||[]){const d=t-L.t;if(d<0||d>1.5)continue;const z=d<.14?.4+.8*d/.14:d<.24?1.2-.2*(d-.14)/.1:1,a=min(1,d/.06,(1.5-d)/.2);g.save();g.globalAlpha=a;g.translate(540,620);g.scale(z,z);g.rotate(-.03);rr(g,-330,-112,660,212,34);g.fillStyle='rgba(21,12,51,.88)';g.fill();g.strokeStyle=L.c;g.lineWidth=9;g.stroke();g.textAlign='center';g.font='96px Heavy';g.fillStyle=L.c;g.fillText('LEVEL '+L.n,0,-18);g.font='50px Heavy';{const m=g.measureText(L.x).width;if(m>590)g.font=50*590/m+'px Heavy'}g.fillStyle='#ffffff';g.fillText(L.x,0,46);for(let i=0;i<4;i++){rr(g,-170+i*88,64,76,16,8);g.fillStyle=i<L.n?L.c:'rgba(255,255,255,.22)';g.fill()}g.restore()}}
  licht(t,w){const g=this.g,T=THEMES[w.theme],b=this.beat(t,w),c=hex(T.arch||'#ffffff'),dr=(this.x.drop||[]).some(([a,b])=>t>=a&&t<b)?1:0;g.save();g.globalCompositeOperation='lighter';const q=g.createRadialGradient(540,430,10,540,430,620);q.addColorStop(0,rgba(c,.16+.3*b+.1*dr));q.addColorStop(1,rgba(c,0));g.fillStyle=q;g.fillRect(0,0,W,1060);
    for(const m of[-1,1]){const e=(k,y)=>540+m*k*(y-HZ);poly(g,[[e(.3,420),420],[e(.315,420),420],[e(.318,1760),1760],[e(.3,1760),1760]],rgba(c,.35+.6*b))}
    if(dr)for(let i=0;i<22;i++){const u=(t*(1.5+rnd(i))+rnd(i+30))%1,a=rnd(i+60)*PI*2,r=330+760*u*u,x=540+cos(a)*r,y=760+sin(a)*r*1.25;if(abs(x-540)<300&&y>420)continue;line(g,[[x,y],[x+cos(a)*(40+150*u),y+sin(a)*(40+150*u)*1.25]],rgba('#ffffff',.3*u),2+4*u)}g.restore()}
  hud(t){super.hud(t);const S=this.s;if(S.vote&&t>=S.vote.t)return;const g=this.g,{n}=this.fever(t);if(n<5)return;const l=this.last(t),d=t-l.t,z=1+.4*exp(-d*13),c=n>=45?'#ff5ad0':n>=30?'#ff8a1f':n>=15?'#ffd21f':'#ffffff';g.save();g.translate(972,408);g.rotate(.07);g.scale(z,z);g.textAlign='center';g.lineJoin='round';g.strokeStyle='#150c33';g.lineWidth=18;g.font='86px Heavy';g.strokeText(n,0,0);g.fillStyle=c;g.fillText(n,0,0);g.font='25px Heavy';g.lineWidth=9;g.strokeText('COMBO',0,32);g.fillStyle='#ffffff';g.fillText('COMBO',0,32);g.restore()}
  frame(t){const g=this.g,S=this.s,i=this.worldAt(t),w=S.worlds[i],n=this.last(t),d=n?t-n.t:9,B=n&&n.l==='B',vt=S.vote&&t>=S.vote.t;
    // kamera: uderzenie = krótkie zbliżenie, BEIDE = wstrząs, brama = pchnięcie
    const k=vt?0:exp(-d*13)*(B?.034:.014),sh=vt?0:B?exp(-d*11)*13:exp(-d*16)*3,wd=i?t-w.at:9,z=1.012+k+.05*exp(-wd*7)*(wd>=0&&i?1:0),ox=sh*sin(t*97),oy=sh*cos(t*83);g.setTransform(1,0,0,1,0,0);g.globalAlpha=1;g.setTransform(z,0,0,z,540-540*z+ox,1250-1250*z+oy);
    let base=i,nxt=null;if(i>0&&sAt(t,w.at)<1900&&sAt(t,w.at)>0){base=i-1;nxt=i}else if(i+1<S.worlds.length&&S.worlds[i+1].at-t<1.45)nxt=i+1;
    this.world(t,base);if(nxt!=null){const q=S.worlds[nxt],s=sAt(t,q.at),pop=min(1,(1.45-(q.at-t))/.25);g.save();this.archPath(s);g.closePath();g.clip();if(pop<1)g.globalAlpha=pop;this.world2(t,nxt,pop);g.restore();g.globalAlpha=pop;this.arch(t,q,s);g.globalAlpha=1;for(const o of S.worlds[base].obj)if(o.t<q.at&&o.t-t>-1.2)this.sprite(t,o,S.worlds[base])}
    this.licht(t,w);if(!vt){this.falle(t);this.treffer(t,w)}this.shoes(t);g.drawImage(this.vig,0,0);
    g.setTransform(1,0,0,1,0,0);
    if(i&&wd>=0&&wd<.9){const c=hex(THEMES[w.theme].arch||'#ffffff');if(wd<.13){g.fillStyle=rgba(lt(c,.6),.34*(1-wd/.13));g.fillRect(0,0,W,HH)}for(let j=0;j<46;j++){const a=rnd(j+i*50)*PI*2,sp=900+1100*rnd(j+7),x=540+cos(a)*(120+sp*wd),y=900+sin(a)*(120+sp*wd)+700*wd*wd;g.save();g.translate(x,y);g.rotate(j+wd*9);g.globalAlpha=1-wd/.9;g.fillStyle=[c,'#ffffff','#ffd21f','#ff5ad0'][j%4];g.fillRect(-9,-15*abs(cos(wd*11+j)),18,30*abs(cos(wd*11+j))+2);g.restore()}}
    this.urteil(t);this.hud(t);if(!vt)this.levels(t);return this.cv}
}
module.exports={Engine:Engine2};
