const {createCanvas,GlobalFonts}=require('@napi-rs/canvas');
GlobalFonts.registerFromPath('C:/Windows/Fonts/seguibl.ttf','Heavy');
GlobalFonts.registerFromPath('C:/Windows/Fonts/seguiemj.ttf','Emoji');
const A=require('./art.js');const {CAST,PROPS,rr,poly,circ,line,lt,dk}=A;
const W=1080,HH=1920,HZ=132,V=.00095,PB=1372,HITY=1343;
const zi=y=>1/(y-HZ),yOf=q=>HZ+1/q;
const Z0=zi(HITY);                      // głębokość w chwili trafienia
const sAt=(t,tp)=>{const q=Z0+V*(tp-t);return q>1e-5?1/q:0}; // skala obiektu mijającego linię w tp
const BLUE='#2f7bea',RED='#e5444c',GOLD='#e0a92a';
const rnd=i=>{const x=Math.sin(i*127.1+11.7)*43758.5453;return x-Math.floor(x)};
const rgba=(c,a)=>{const n=parseInt(c.slice(1),16);return`rgba(${n>>16},${n>>8&255},${n&255},${a})`};

const THEMES={
 town:{bg:'#141928',g1:'#1f2c2e',g2:'#24372e'},
 party:{bg:'#292141',g1:'#475249',g2:'#556e49',arch:'#f0b32c'},
 hell:{bg:'#1e0706',g1:'#4d150b',g2:'#6c200e',arch:'#ff6a2a',part:'#ffa040',cracks:1},
 night:{bg:'#121f38',g1:'#213b43',g2:'#264f49',arch:'#86e4cc',part:'#f4ee9a',sky:'crescent'},
 kinder:{bg:'#202b42',g1:'#324e45',g2:'#3d6140',arch:'#74d45e'},
 magic:{bg:'#0c0a1c',g1:'#231b3b',g2:'#2d2752',arch:'#a276f6',part:'#b9a4f4',sky:'moon'},
};

// skin: {body, toe, lace, panel} – brak = białe buty jak we wzorze
function shoeSprite(c,sk){
  const k=1.15,cv=createCanvas(300*k,560*k),g=cv.getContext('2d');g.scale(k,k);g.translate(150,40);
  const P=()=>{g.beginPath();g.moveTo(18,0);g.bezierCurveTo(70,2,92,70,92,145);g.bezierCurveTo(92,205,77,240,74,300);g.bezierCurveTo(72,340,70,370,66,400);g.bezierCurveTo(55,445,25,458,0,458);g.bezierCurveTo(-25,458,-55,445,-64,400);g.bezierCurveTo(-70,370,-71,330,-73,290);g.bezierCurveTo(-77,240,-95,200,-95,145);g.bezierCurveTo(-95,60,-40,2,18,0);g.closePath()};
  g.save();g.shadowColor='rgba(0,0,0,.6)';g.shadowBlur=26*k;g.shadowOffsetX=8*k;g.shadowOffsetY=16*k;P();g.fillStyle='#d5d6db';g.fill();g.restore();
  let q=g.createLinearGradient(-95,0,92,0);q.addColorStop(0,'#c4c5cb');q.addColorStop(.12,'#efeff2');q.addColorStop(.5,'#fbfbfc');q.addColorStop(.86,'#ececef');q.addColorStop(1,'#bfc0c7');P();g.fillStyle=q;g.fill();
  if(sk&&sk.body){q=g.createLinearGradient(-95,0,92,0);q.addColorStop(0,dk(sk.body,.3));q.addColorStop(.14,sk.body);q.addColorStop(.5,lt(sk.body,.16));q.addColorStop(.86,sk.body);q.addColorStop(1,dk(sk.body,.34));P();g.fillStyle=q;g.fill()}
  g.save();P();g.clip();
  if(sk&&sk.toe){g.beginPath();g.moveTo(-120,-10);g.lineTo(120,-10);g.lineTo(120,112);g.quadraticCurveTo(0,60,-120,112);g.closePath();g.fillStyle=sk.toe;g.fill()}
  const sh=sk&&sk.body?'20,10,40':'150,152,162',sa=sk&&sk.body?.5:1;q=g.createLinearGradient(0,230,0,458);q.addColorStop(0,`rgba(${sh},0)`);q.addColorStop(.35,`rgba(${sh},${.5*sa})`);q.addColorStop(1,`rgba(${sh},${.6*sa})`);g.fillStyle=q;g.fillRect(-100,230,200,230);
  P();g.strokeStyle=sk&&sk.sole||'#e9e9ed';g.lineWidth=17;g.stroke();
  g.fillStyle='#9b9ca4';[[33,3],[45,4],[57,5],[70,6]].forEach(([y,n])=>{for(let i=0;i<n;i++){g.beginPath();g.arc(1+(i-(n-1)/2)*15.6,y,2.7,0,7);g.fill()}});
  g.strokeStyle='#8d8e96';g.lineWidth=2;g.setLineDash([8,5]);g.beginPath();g.moveTo(-83,106);g.quadraticCurveTo(0,58,84,102);g.stroke();g.setLineDash([]);g.lineWidth=2.4;g.beginPath();g.moveTo(-83,119);g.quadraticCurveTo(0,64,84,115);g.stroke();
  poly(g,[[-79,190],[-64,214],[-50,272],[-65,284],[-72,240]],c);poly(g,[[75,204],[60,236],[50,274],[65,284],[70,240]],c);
  g.restore();
  rr(g,-47,112,94,206,14);q=g.createLinearGradient(-47,0,47,0);q.addColorStop(0,'#d3d4d9');q.addColorStop(.5,'#c2c3c9');q.addColorStop(1,'#d3d4d9');g.fillStyle=q;g.fill();
  circ(g,0,130,25,'#a9aab2',0,0,8);
  g.lineCap='round';g.lineWidth=9;
  for(let i=0;i<6;i++){const y=136+i*25;g.strokeStyle=c;g.globalAlpha=.86;g.beginPath();g.moveTo(-36,y);g.lineTo(35,y+18);g.stroke();g.globalAlpha=1}
  for(let i=0;i<6;i++){const y=136+i*25;g.strokeStyle='rgba(60,62,72,.3)';g.beginPath();g.moveTo(37,y+2.5);g.lineTo(-34,y+19.5);g.stroke();g.strokeStyle=sk&&sk.lace||'#fdfdfe';g.beginPath();g.moveTo(37,y);g.lineTo(-34,y+17);g.stroke();for(const m of[-1,1])circ(g,37*m,y,4,'#2b2c34')}
  circ(g,0,360,51,'#e7e8ec','#c9cad0',1.6,79);
  q=g.createRadialGradient(0,375,6,0,360,62);q.addColorStop(0,'#49505f');q.addColorStop(1,'#20242f');circ(g,0,361,37.5,q,0,0,61);
  rr(g,-29,274,58,48,13);g.fillStyle='#e9eaee';g.fill();g.strokeStyle='#c6c7ce';g.lineWidth=1.4;g.stroke();rr(g,-17.5,286,35,21,4);g.fillStyle=c;g.fill();
  g.beginPath();g.ellipse(0,447,22,11,0,Math.PI,0);g.closePath();g.fillStyle=c;g.fill();
  return{cv,k};
}

class Engine{
  constructor(song){this.s=song;this.cv=createCanvas(W,HH);this.g=this.cv.getContext('2d');
    const L3=song.lanes===3;
    this.L=L3?{L:[-.278,-.103,BLUE,-1],C:[-.088,.088,GOLD,0],R:[.103,.278,RED,1]}:{L:[-.278,-.02,BLUE,-1],R:[.02,.278,RED,1]};
    this.x0=L3?{L:-226,C:0,R:226}:{L:-175,R:175};
    this.sh={};for(const k in this.L)this.sh[k]=shoeSprite(this.L[k][2],song.shoes&&song.shoes[k]);
    this.shw=song.worlds.map(w=>{if(!w.shoes)return null;const o={};for(const k in this.L)o[k]=shoeSprite(this.L[k][2],w.shoes[k]||w.shoes);return o});
    this.hits={};for(const k in this.L)this.hits[k]=song.notes.filter(n=>n.l===k||n.l==='B');
    const txt={L:'LEFT',R:'RIGHT',C:'CENTER',B:'BOTH',...song.words};this.txt=txt;
    // statyczne tła
    this.bgc={};this.fog={};for(const k in THEMES){const T=THEMES[k];let c=createCanvas(8,HH),x=c.getContext('2d'),q=x.createLinearGradient(0,430,0,1760);q.addColorStop(0,T.bg);q.addColorStop(.35,T.g1);q.addColorStop(.7,T.g2);q.addColorStop(1,T.g2);x.fillStyle=q;x.fillRect(0,0,8,HH);this.bgc[k]=c;
      c=createCanvas(8,HH);x=c.getContext('2d');q=x.createLinearGradient(0,395,0,660);q.addColorStop(0,rgba(T.bg,1));q.addColorStop(.2,rgba(T.bg,.93));q.addColorStop(.5,rgba(T.bg,.45));q.addColorStop(1,rgba(T.bg,0));x.fillStyle=q;x.fillRect(0,395,8,300);x.fillStyle=T.bg;x.fillRect(0,0,8,396);q=x.createLinearGradient(0,1450,0,1760);q.addColorStop(0,rgba(T.bg,0));q.addColorStop(1,rgba(T.bg,1));x.fillStyle=q;x.fillRect(0,1380,8,540);this.fog[k]=c}
  }
  worldAt(t){let i=0;while(i+1<this.s.worlds.length&&this.s.worlds[i+1].at<=t)i++;return i}
  // blok z płaskim dachem: {block:1,c,h,win,sign}
  block(t,o){const DP=.00034,g=this.g,m=o.side,q=Z0+V*(o.t-t),n=1/q,f=1/(q+DP),H=o.h||.6,c=o.c;if(q<=1e-4||n>5200)return;const P=(x,h,s)=>[540+m*x*s,HZ+s-h*s],lw=1.6*n/700,mid=u=>1/(q+DP*u);
    poly(g,[P(.55,0,n),P(.55,0,f),P(.55,H,f),P(.55,H,n)],dk(c,.3),'#0a0c14',lw);
    for(let y=.1,j=0;y<H-.07;y+=.095,j++)for(const u of[.12,.42,.72])if(rnd(o.i*31+j*7+u*50)>.35)poly(g,[P(.55,y,mid(u)),P(.55,y,mid(u+.17)),P(.55,y+.055,mid(u+.17)),P(.55,y+.055,mid(u))],o.win||'#ffd98a');
    poly(g,[P(.55,0,n),P(.96,0,n),P(.96,H,n),P(.55,H,n)],c,'#0a0c14',lw);
    for(let y=.1,j=0;y<H-.07;y+=.095,j++)for(let i=0;i<4;i++)if(rnd(o.i*17+j*11+i*5)>.35)poly(g,[P(.585+i*.09,y,n),P(.64+i*.09,y,n),P(.64+i*.09,y+.055,n),P(.585+i*.09,y+.055,n)],o.win||'#ffd98a')}
  house(t,o){const DP=.0003,g=this.g,m=o.side,q=Z0+V*(o.t-t),n=1/q,f=1/(q+DP),c=o.c;if(q<=1e-4||n>5200)return;
    const P=(x,h,s)=>[540+m*x*s,HZ+s-h*s],F=(x0,x1,h0,h1,col,st)=>poly(g,[P(x0,h0,n),P(x1,h0,n),P(x1,h1,n),P(x0,h1,n)],col,st,1.5*n/700);
    const roof=o.r||'#5f4a45',lw=1.6*n/700;
    const mid=u=>1/(q+DP*u);const SQ=(u0,u1,h0,h1,col,st)=>poly(g,[P(.53,h0,mid(u0)),P(.53,h0,mid(u1)),P(.53,h1,mid(u1)),P(.53,h1,mid(u0))],col,st,lw);
    SQ(0,1,0,.29,dk(c,.2),'#16181f');for(const u of[.2,.6])SQ(u,u+.2,.1,.195,'#e9cb74','#3a3326');
    poly(g,[P(.53,0,n),P(.9,0,n),P(.9,.29,n),P(.715,.44,n),P(.53,.29,n)],c,'#16181f',lw);
    poly(g,[P(.522,.283,n),P(.715,.447,n),P(.715,.447,f),P(.522,.283,f)],roof,'#16181f',lw);line(g,[P(.715,.445,n),P(.912,.283,n)],roof,8*n/700);
    F(.555,.635,.1,.195,'#f8d782','#f3ead0');F(.795,.875,.1,.195,'#f8d782','#f3ead0');F(.675,.755,0,.145,'#33261f','#16181f');F(.69,.74,.3,.355,'#f0cd76','#3a3326');
  }
  sprite(t,o,wl){const g=this.g,s=sAt(t,o.t);if(!s||s>4200||s<250)return;const k=o.prop?s*.0036:s*.0029*(o.big||1);const x=540+o.side*(o.prop?.62:.385)*s;if(x<-420*k*.3-60*k||x>W+90*k)return;
    g.save();g.translate(x,HZ+s);g.scale(k,k);g.__t=t;if(o.prop)PROPS[o.prop](g);else{const[c,d]=CAST[o.c];c(g,(t-wl.at)/wl.beat+o.i*.0,d+(o.i%7===6?1:0))}g.restore()}
  tile(t,n){const g=this.g,B=n.l==='B',[x0,x1,c]=B?[-.281,.281,'#d9dbe1']:this.L[n.l];
    const hold=n.d>0;if(t>n.t+(hold?n.d:0))return;
    let qf=Z0+V*(n.t-t);const qb=qf+(hold?V*n.d:.00016);if(hold)qf=Math.max(qf,zi(PB));if(qf>.0036)return;
    const f=1/qf,b=1/Math.min(qb,.0042),yf=HZ+f,yb=HZ+b,th=.0175*f;if(yb>=yf)return;
    const X=(x,s)=>540+x*s;
    poly(g,[[X(x0,f),yf-1],[X(x1,f),yf-1],[X(x1,f),yf+th],[X(x0,f),yf+th]],dk(c,B?.3:.33));
    let q=g.createLinearGradient(0,yb,0,yf);q.addColorStop(0,B?'#c9cbd2':dk(c,.13));q.addColorStop(1,B?'#e3e4e9':lt(c,.06));
    g.lineJoin='round';poly(g,[[X(x0,b),yb],[X(x1,b),yb],[X(x1,f),yf],[X(x0,f),yf]],q,q,3);
    // napis przy przedniej krawędzi
    const ql=Math.max(Z0+V*(n.t-t)+.00008,hold?zi(1236):0),sl=1/ql,yl=HZ+sl;if(ql>0&&yl<yf+40&&yl>yb){const w=(B?.17:n.l==='R'?.172:.15)*(this.s.lanes===3&&!B?.62:1),px=.0365*sl;g.save();g.translate(X((x0+x1)/2,sl),yl);g.font='100px Heavy';g.textAlign='center';const tw=this.tw||(this.tw={});const T=this.txt[n.l],m=tw[T]||(tw[T]=g.measureText(T).width);const sy=px/71*1.02,sx=Math.min(w*sl/m,sy*1.75);g.scale(sx,sy);g.fillStyle=B?'#14161c':'#fff';if(!B){g.shadowColor='rgba(0,0,0,.25)';g.shadowOffsetY=2}g.fillText(T,0,36);g.restore()}
  }
  world(t,wi){const g=this.g,w=this.s.worlds[wi],T=THEMES[w.theme];g.drawImage(this.bgc[w.theme],0,0,W,HH);
    if(T.cracks)for(let i=0;i<26;i++){const tp=w.at-1+i*.42,s=sAt(t,tp);if(!s||s>2600||s<300)continue;const m=i%2?1:-1,x=540+m*(.36+.42*rnd(i))*s,y=HZ+s;const p=[[0,0],[.05,.045],[.03,.075],[.085,.12],[.075,.15]].map(([a,b])=>[x+m*a*s,y+b*s*.95]);line(g,p,'rgba(255,90,20,.28)',.017*s);line(g,p,'#ff8a30',.0055*s)}
    if(T.road)T.road(g,t,w,{sAt,HZ,rnd});
    // droga
    const e=(k,y)=>540+k*(y-HZ);
    poly(g,[[e(-.303,420),420],[e(.303,420),420],[e(.303,1760),1760],[e(-.303,1760),1760]],'rgba(20,24,33,.9)');
    for(const k in this.L){const[a,b,c]=this.L[k];let v=0;for(const n of this.hits[k]){if(n.t>t)break;const end=n.t+(n.d||0);v=Math.max(v,t<end?1:Math.exp(-(t-end)*7))}if(v>.02)poly(g,[[e(a-.02,420),420],[e(b+.018,420),420],[e(b+.018,PB),PB],[e(a-.02,PB),PB]],rgba(c,.17*v))}
    for(let i=Math.floor(t/w.bar)-1;i<t/w.bar+6;i++){const s=sAt(t,i*w.bar+w.at%w.bar);if(s>300&&s<1500)line(g,[[540-.3*s,HZ+s],[540+.3*s,HZ+s]],'rgba(160,175,200,.13)',.002*s)}
    for(let i=0;i<9;i++){const tp=Math.floor(t*1.3+rnd(i))/1.3+rnd(i*3+Math.floor(t*1.3+rnd(i)))*.9,s=sAt(t,tp+.1);if(s>420&&s<1700){const x=540+(rnd(i*7+Math.floor(t*1.3+rnd(i)))-.5)*.5*s;line(g,[[x,HZ+s],[x+.07*s,HZ+s]],'rgba(190,205,230,.12)',.0022*s)}}
    for(const x of(this.s.lanes===3?[-.303,-.0955,.0955,.303]:[-.303,0,.303]))line(g,[[e(x,420),420],[e(x,1760),1760]],Math.abs(x)>.3?'rgba(160,170,190,.62)':'rgba(150,160,180,.3)',Math.abs(x)>.3?3:2);
    this.pads(t);
    // obiekty: dalekie najpierw
    for(const o of w.obj)if(o.t-t<1.95&&o.t-t>-1.2)o.block?this.block(t,o):o.house?this.house(t,o):this.sprite(t,o,w);
    for(let i=this.s.notes.length-1;i>=0;i--){const n=this.s.notes[i];if(n.t-t<2.4)this.tile(t,n)}
    if(T.part)for(let i=0;i<34;i++){const x=rnd(i)*W,sp=20+50*rnd(i+50),y=1720-((rnd(i+9)*1200+t*sp)%1250);if(Math.abs(x-540)<.31*(y-HZ))continue;circ(g,x+9*Math.sin(t+i),y,1.6+2.6*rnd(i+4),rgba(T.part,.35+.5*Math.abs(Math.sin(t*1.7+i))))}
    g.drawImage(this.fog[w.theme],0,0,W,HH);
    if(T.over)T.over(g,t,w,{rnd});
    if(T.rain)for(let i=0;i<70;i++){const x=rnd(i)*1200-60,y=((rnd(i+90)*1900+t*(1500+500*rnd(i+5)))%1900)-60;line(g,[[x,y],[x-7,y+44]],'rgba(185,205,240,.24)',2.2)}
    if(T.sky){for(let i=0;i<46;i++)circ(g,rnd(i+200)*W,rnd(i+300)*430,1+1.3*rnd(i),`rgba(235,240,255,${.25+.45*Math.abs(Math.sin(t*1.3+i))})`);
      if(T.sky==='crescent'){g.save();g.beginPath();g.rect(700,60,400,260);g.clip();circ(g,884,176,48,'#f3efd8');circ(g,866,160,44,T.bg);g.restore()}
      else{const q=g.createRadialGradient(188,170,40,188,170,190);q.addColorStop(0,'rgba(200,180,255,.55)');q.addColorStop(1,'rgba(120,90,220,0)');circ(g,188,170,190,q);circ(g,188,170,71,'#ece6f6');circ(g,165,150,13,'#d3cbe4');circ(g,210,186,17,'#d3cbe4');circ(g,196,132,8,'#d3cbe4');for(const[x,y,r]of[[250,205,90],[780,140,120],[930,165,80]])circ(g,x+14*Math.sin(t*.4+x),y,r,'rgba(52,42,92,.75)',0,0,13)}}
  }
  pads(t){const g=this.g;for(const k in this.L){const[a,b,c]=this.L[k];const y0=1182,y1=PB,s0=y0-HZ,s1=y1-HZ,Q=(gr)=>{const cx=540+(a+b)/2*1145,cy=1277;return[[540+a*s0,y0],[540+b*s0,y0],[540+b*s1,y1],[540+a*s1,y1]].map(([x,y])=>[cx+(x-cx)*gr,cy+(y-cy)*gr])};
      let last=null,held=false;for(const n of this.hits[k]){if(n.t>t)break;last=n;held=n.d&&t<n.t+n.d}
      const d=last?t-last.t:9;const f=held?0:Math.max(0,1-(last?t-last.t-(last.d||0):9)/.17);
      g.lineJoin='miter';poly(g,Q(1),rgba(c,.13+.55*f),c,4.5);
      if(d<.3){const a2=1-d/.3,gr=1.05+.16*d/.3;poly(g,Q(gr),null,rgba(lt(c,last.l==='B'?.85:.5),a2*.95),5);
        const p=Q(1.02+.12*d/.3);for(const[i,m]of[[0,-1],[1,1]])for(let j=0;j<3;j++){const an=-1.1+j*.42,l=16+22*a2,r=10+46*d/.3;const x=p[i][0]+m*(Math.cos(an)*r-12),y=p[i][1]+36+Math.sin(an)*r;line(g,[[x,y],[x+m*Math.cos(an)*l*.6,y+Math.sin(an)*l]],`rgba(255,235,235,${a2*.8})`,3)}}
  }}
  shoes(t){const g=this.g;for(const k in this.L){const m=this.L[k][3];let nx=null,la=null;for(const n of this.hits[k]){if(n.t>t){nx=n;break}la=n}
    const held=la&&la.d&&t<la.t+la.d,dl=la?t-la.t-(held?0:0):9;let up=0,pr=0;
    if(nx&&!held){const u=(nx.t-t)/.17;if(u<1&&u>0)up=Math.min(1,Math.sin(Math.PI*Math.min(1,(1-u)*.9))*1.15)}
    if(held)pr=1;else if(la){const e=t-la.t-(la.d||0);if(e<.14)pr=1-e/.14}
    up*=1-pr*.8;const s=(this.s.lanes===3?.93:1)*(1+.075*up-.022*pr),{cv,k:kk}=(this.shw[this.worldAt(t)]||this.sh)[k];
    g.save();g.translate(540+this.x0[k],1148+230-13*up+7*pr);g.scale((m>0?-1:1)*s,s);g.translate(0,-230);g.drawImage(cv,-150,-40,cv.width/kk,cv.height/kk);g.restore()}}
  archPath(s,grow=0){const g=this.g,r=.354*s+grow,yb=HZ+s,yc=yb-.82*s;g.beginPath();g.moveTo(540-r,yb);g.lineTo(540-r,yc);g.arc(540,yc,r,Math.PI,0);g.lineTo(540+r,yb)}
  arch(t,w,s){const g=this.g,c=THEMES[w.theme].arch;g.lineCap='butt';g.lineJoin='round';for(const[lw,col]of[[.075,rgba(c,.16)],[.052,rgba(c,.3)],[.034,dk(c,.12)],[.022,c],[.007,lt(c,.62)]]){this.archPath(s);g.lineWidth=lw*s;g.strokeStyle=col;g.stroke()}
    const D=THEMES[w.theme].deco;if(D&&s>120){const r=.372*s,yc=HZ+.18*s;for(let i=0;i<13;i++){const an=Math.PI*(1+i/12);g.save();g.translate(540+r*Math.cos(an),yc+r*Math.sin(an));g.scale(s*.0016,s*.0016);g.rotate(an+Math.PI/2);g.__t=t+i*.13;D(g,i);g.restore()}for(const m of[-1,1])for(let i=1;i<6;i++){g.save();g.translate(540+m*r,yc+i*.137*s);g.scale(s*.0016,s*.0016);g.__t=t+i*.13;D(g,i);g.restore()}}
    for(let i=0;i<30;i++){const a=rnd(i+40),r=(.354+.05*(rnd(i+7+Math.floor(t*9))-.5))*s,yc=HZ+.18*s;let x,y;if(a<.6){const an=Math.PI*(1+a/.6);x=540+r*Math.cos(an);y=yc+r*Math.sin(an)}else{x=540+(i%2?1:-1)*r;y=yc+(a-.6)/.4*.82*s}circ(g,x,y,(.002+.004*rnd(i))*s,rgba(lt(c,.6),.35+.6*rnd(i+Math.floor(t*12))))}}
  end(t){const g=this.g,E=this.s.end,q='#fff';
    const row=(txt,em,y,px,ep,col,sh)=>{g.save();g.font=px+'px Heavy';const m=g.measureText(txt).width,tot=m+(em?ep*1.32:0),x=540-tot/2;if(sh){g.shadowColor='rgba(0,0,0,.45)';g.shadowBlur=12;g.shadowOffsetY=3}g.textAlign='left';g.fillStyle=col;g.fillText(txt,x,y);if(em){g.font=ep+'px Emoji';g.fillText(em,x+m+ep*.24,y+2)}g.restore()};
    row(E.q,E.qe,296,E.px||46,46,q,1);
    const d=t-E.card;if(d<0)return;const a=Math.min(1,d/.14),z=1.07-.07*a;g.save();g.globalAlpha=a;g.translate(540,785);g.scale(z,z);g.translate(-540,-785);
    ['noob','huss','rabbit','potato'].forEach((c,i)=>{g.save();g.translate(289+i*166,656);g.scale(1.62,1.62);g.__t=t;CAST[c][0](g,t/.3+i*.5,CAST[c][1]);g.restore()});
    g.save();g.shadowColor='rgba(0,0,0,.4)';g.shadowBlur=26;g.shadowOffsetY=8;rr(g,209,661,662,248,26);g.fillStyle='#fff';g.fill();g.restore();
    row(E.a,'❤️',757,47,46,'#1b1d26');row(E.b,'🦶',853,43,42,'#6b6e7a');g.restore()}
  // głosowanie widzów: vote:{t,q,songs:[..],q2,shoes:[{n,L,R}|{n,body,..}],cta}
  vote(t){const g=this.g,v=this.s.vote,d=t-v.t,a=Math.min(1,d/.18),N='#150c33',TX=(x,cx,y,px,c,max,al='center')=>{g.font=px+'px Heavy';const m=g.measureText(x).width;if(max&&m>max)g.font=px*max/m+'px Heavy';g.textAlign=al;g.fillStyle=c;g.fillText(x,cx,y)};
    g.save();g.globalAlpha=a*.72;g.fillStyle=N;g.fillRect(0,0,W,HH);g.restore();
    const pop=(i,cx,cy,f)=>{const e=d-.08-i*.1;if(e<=0)return;const z=e<.12?.7+.38*e/.12:e<.2?1.08-.08*(e-.12)/.08:1;g.save();g.globalAlpha=Math.min(1,e/.08);g.translate(cx,cy);g.scale(z,z);f();g.restore()};
    const Y=v.style||{},col=Y.cols||['#1f8bff','#ff3355','#ffb400'],LT='ABC',card=Y.card||'#fff',ink=Y.ink||N;
    pop(0,540,345,()=>{g.shadowColor='rgba(0,0,0,.5)';g.shadowBlur=14;TX(v.top,0,0,84,'#ffd21f',900)});
    pop(1,540,425,()=>TX(v.q,0,0,48,'#fff',880));
    v.songs.forEach((x,i)=>pop(2+i,540,520+i*138,()=>{rr(g,-410,-56,820,116,30);g.fillStyle=dk(col[i],.35);g.fill();rr(g,-410,-62,820,114,30);g.fillStyle=col[i];g.fill();if(Y.line){g.strokeStyle=Y.line;g.lineWidth=4;g.stroke()}circ(g,-345,-5,42,'#fff');TX(LT[i],-345,15,56,N);TX(x[0],-280,x[1]?-6:14,46,'#fff',660,'left');if(x[1])TX(x[1],-280,34,30,'rgba(255,255,255,.85)',660,'left')}));
    pop(5,540,985,()=>TX(v.q2,0,0,48,'#fff',880));
    this.vsh=this.vsh||v.shoes.map(o=>['L','R'].map(k=>shoeSprite(o.acc||BLUE,o[k]||o)));
    v.shoes.forEach((o,i)=>pop(6+i,264+i*276,1200,()=>{rr(g,-126,-165,252,350,32);g.fillStyle=card;g.fill();if(Y.line){g.strokeStyle=Y.line;g.lineWidth=4;g.stroke()}const w=Math.sin(t*7+i)*.05;[[-1,0],[1,1]].forEach(([m,j])=>{const sp=this.vsh[i][j];g.save();g.translate(50*m,-28);g.rotate(.06*m+w);g.scale((m>0?-1:1)*.5,.5);g.drawImage(sp.cv,-150,-269,sp.cv.width/sp.k,sp.cv.height/sp.k);g.restore()});circ(g,-94,-132,30,N);TX(String(i+1),-94,-118,40,'#fff');TX(o.n,0,152,32,ink,226)}));
    pop(9,540,1480,()=>{const b=1+.03*Math.sin(t*9);g.scale(b,b);g.font='46px Heavy';const m=Math.min(840,g.measureText(v.cta).width);rr(g,-m/2-40,-62,m+80,96,48);g.fillStyle='#ffd21f';g.fill();TX(v.cta,0,2,46,N,840)})}
  hud(t){const g=this.g,S=this.s;if(S.vote&&t>=S.vote.t)return this.vote(t);if(S.end&&t>=S.end.t)return this.end(t);g.fillStyle='#fff';g.textAlign='left';
    const T=S.title;if(!this.tf){g.font='100px Heavy';const m=g.measureText(T).width;this.tf=Math.min(66,640/m*100);this.tm=m*this.tf/100}
    const x=(W-this.tm-(S.emoji?100:0))/2;g.save();g.shadowColor='rgba(0,0,0,.45)';g.shadowBlur=12;g.shadowOffsetY=3;g.font=`${this.tf}px Heavy`;g.fillText(T,x,300);if(S.emoji){g.font='68px Emoji';g.fillText(S.emoji,x+this.tm+26,302)}g.restore();
    let n=0,lt0=-9;for(const h of S.notes){if(h.t>t)break;n++;lt0=h.t}const pu=1+.16*Math.max(0,1-(t-lt0)/.12);
    g.save();g.translate(860,372);g.scale(pu,pu);g.textAlign='right';g.font='35px Heavy';if(!S.v2)g.fillText(n+'x',0,0);g.restore();
    g.fillStyle='rgba(110,118,140,.35)';g.fillRect(220,394,640,6);g.fillStyle='#fff';g.fillRect(220,394,640*Math.min(1,t/S.dur),6);
    if(S.combo&&S.combo[n]){const d=t-lt0;if(d<.75){const z=d<.1?.5+.7*d/.1:d<.18?1.2-.2*(d-.1)/.08:1,a=Math.min(1,(.75-d)/.2);g.save();g.globalAlpha=a;g.translate(540,560);g.rotate(-.05);g.scale(z,z);g.textAlign='center';g.lineJoin='round';g.font='92px Heavy';{const m=g.measureText(S.combo[n]).width;if(m>800)g.font=92*800/m+'px Heavy'}g.strokeStyle='#150c33';g.lineWidth=20;g.strokeText(S.combo[n],0,0);g.fillStyle='#ffd21f';g.fillText(S.combo[n],0,0);g.restore()}}
    if(S.lyrics)for(const L of S.lyrics){if(t<L.t||t>=L.e)continue;if(S.combo&&S.combo[n]&&t-lt0<.75)break; // tekst jak w karaoke: śpiewana sylaba świeci
      const U=L.w.map(x=>x.x.toUpperCase());U[0]=U[0].trim();g.save();g.font='74px Heavy';g.textAlign='left';g.lineJoin='round';let f=Math.min(1,960/g.measureText(U.join('')).width);g.font=74*f+'px Heavy';let x=540-g.measureText(U.join('')).width/2,pre='';const x0=x;
      for(let i=0;i<U.length;i++){const on=t>=L.w[i].t,ak=on&&(i+1>=U.length||t<L.w[i+1].t);x=x0+g.measureText(pre).width;pre+=U[i];const y=505-(ak?10*Math.max(0,1-(t-L.w[i].t)/.25):0);g.strokeStyle='#150c33';g.lineWidth=18*f;g.strokeText(U[i],x,y)}
      pre='';for(let i=0;i<U.length;i++){const on=t>=L.w[i].t,ak=on&&(i+1>=U.length||t<L.w[i+1].t);x=x0+g.measureText(pre).width;pre+=U[i];const y=505-(ak?10*Math.max(0,1-(t-L.w[i].t)/.25):0);g.fillStyle=on?'#ffd21f':'#ffffff';g.fillText(U[i],x,y)}g.restore();break}
    for(const c of S.calls||[]){const d=t-c.t;if(d<0||d>c.d)continue;const z=d<.16?.6+.5*d/.16:d<.26?1.1-.1*(d-.16)/.1:1,a=Math.min(1,d/.08,(c.d-d)/.2);g.save();g.globalAlpha=a;g.translate(540,712);g.scale(z,z);g.textAlign='center';g.font='84px Heavy';{const m=g.measureText(c.x).width;if(m>900)g.font=84*900/m+'px Heavy'}g.shadowColor='rgba(0,0,0,.65)';g.shadowBlur=16;g.shadowOffsetY=5;g.lineJoin='round';g.strokeStyle='#150c33';g.lineWidth=18;g.strokeText(c.x,0,0);g.shadowColor='transparent';g.fillText(c.x,0,0);g.restore()}
  }
  frame(t){const g=this.g,S=this.s,i=this.worldAt(t);g.setTransform(1,0,0,1,0,0);g.globalAlpha=1;
    // brama kolejnego świata (rośnie) albo ta, przez którą właśnie przechodzimy
    let base=i,nxt=null;if(i>0&&sAt(t,S.worlds[i].at)<1900&&sAt(t,S.worlds[i].at)>0){base=i-1;nxt=i}else if(i+1<S.worlds.length&&S.worlds[i+1].at-t<1.45){nxt=i+1}
    this.world(t,base);
    if(nxt!=null){const w=S.worlds[nxt],s=sAt(t,w.at),pop=Math.min(1,(1.45-(w.at-t))/.25);g.save();g.globalAlpha=1;this.archPath(s);g.closePath();g.clip();if(pop<1){g.globalAlpha=pop}this.world2(t,nxt,pop);g.restore();g.globalAlpha=pop;this.arch(t,w,s);g.globalAlpha=1;
      for(const o of S.worlds[base].obj)if(o.t<w.at&&o.t-t>-1.2)o.block?this.block(t,o):o.house?this.house(t,o):this.sprite(t,o,S.worlds[base])}
    this.shoes(t);this.hud(t);return this.cv}
  world2(t,i,pop){if(pop<1){ // miękkie pojawienie: rysuj do bufora
      const keep=this.g,b=this.buf||(this.buf=createCanvas(W,HH));this.g=b.getContext('2d');this.world(t,i);this.g=keep;keep.drawImage(b,0,0)}else this.world(t,i)}
}
module.exports={Engine,THEMES,shoeSprite};
