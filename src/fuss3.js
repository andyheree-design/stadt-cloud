// fuss3.js: nowe stopy i stukanie (S.fuss:'sneaker'|'fuss'). Stopa stoi spokojnie na polu, unosi się tylko ta, która uderza (0,17 s), i kończy ruch dokładnie w n.t.
// S.vor = o ile obraz wyprzedza dźwięk (wzór: 0,041 s). Zasady: bez nogawek, bez kołysania, krótki błysk pola zamiast wybuchów.
const {createCanvas}=require('@napi-rs/canvas');const {shoeSprite}=require('./engine.js');const {circ,line,rr,poly,lt,dk}=require('./art.js');
const HZ=132,PB=1372,PI=Math.PI,{min,max,sin,cos,exp,pow}=Math;
const hex=c=>c&&c[0]==='#'?c:'#ffffff',rgba=(c,a)=>{const n=parseInt(hex(c).slice(1,7),16);return`rgba(${n>>16},${n>>8&255},${n&255},${max(0,min(1,a))})`};
const rnd=i=>{const x=sin(i*83.3+2.9)*31415.927;return x-Math.floor(x)};
const cache={};
const schuhForm=g=>{g.beginPath();g.moveTo(18,0);g.bezierCurveTo(70,2,92,70,92,145);g.bezierCurveTo(92,205,77,240,74,300);g.bezierCurveTo(72,340,70,370,66,400);g.bezierCurveTo(55,445,25,458,0,458);g.bezierCurveTo(-25,458,-55,445,-64,400);g.bezierCurveTo(-70,370,-71,330,-73,290);g.bezierCurveTo(-77,240,-95,200,-95,145);g.bezierCurveTo(-95,60,-40,2,18,0);g.closePath()};
// czysty biały sneaker: kolor toru na sznurówkach i pięcie, kolor świata tylko na nosku
function sneaker(c,toe){const key='s'+c+toe;if(cache[key])return cache[key];const k=1.5,cv=createCanvas(300*k,560*k),g=cv.getContext('2d');g.scale(k,k);g.translate(150,40);
  schuhForm(g);g.lineWidth=20;g.lineJoin='round';g.strokeStyle='#171923';g.stroke();
  const b=shoeSprite(c,{body:'#f4f5f8',toe,lace:c,sole:'#ffffff'});g.save();schuhForm(g);g.clip();g.drawImage(b.cv,-150,-40,b.cv.width/b.k,b.cv.height/b.k);
  const q=g.createRadialGradient(-30,40,4,-24,56,92);q.addColorStop(0,'rgba(255,255,255,.7)');q.addColorStop(1,'rgba(255,255,255,0)');g.fillStyle=q;g.fillRect(-120,-10,240,170);g.restore();
  return cache[key]={cv,k}}
// kreskówkowa stopa w kolorze toru: pięć palców, połysk
function stopa(c){const key='f'+c;if(cache[key])return cache[key];const k=1.5,cv=createCanvas(300*k,560*k),g=cv.getContext('2d');g.scale(k,k);g.translate(150,40);
  const T=[[46,46,34,50],[-3,40,23,38],[-39,56,20,33],[-68,82,17,28],[-90,112,15,23]];
  const F=()=>{g.beginPath();g.moveTo(-100,128);g.bezierCurveTo(-112,210,-74,262,-70,330);g.bezierCurveTo(-68,420,-44,458,2,458);g.bezierCurveTo(50,458,74,420,72,330);g.bezierCurveTo(70,262,98,214,86,110);g.bezierCurveTo(74,58,-84,74,-100,128);g.closePath()};
  const all=f=>{for(const[x,y,a,b]of T){g.beginPath();g.ellipse(x,y,a,b,-.1,0,7);f()}F();f()};
  g.lineJoin='round';g.lineWidth=20;g.strokeStyle='#171923';all(()=>g.stroke());
  const q=g.createLinearGradient(-100,0,100,0);q.addColorStop(0,dk(c,.22));q.addColorStop(.3,lt(c,.22));q.addColorStop(.7,lt(c,.1));q.addColorStop(1,dk(c,.25));g.fillStyle=q;all(()=>g.fill());
  for(const[x,y,a,b]of T){g.beginPath();g.ellipse(x,y,a,b,-.1,.15*PI,.85*PI);g.strokeStyle=rgba(dk(c,.5)[0]==='#'?dk(c,.5):'#101018',.6);g.lineWidth=4;g.stroke();g.beginPath();g.ellipse(x,y-b*.42,a*.56,b*.36,-.1,0,7);g.fillStyle='rgba(255,255,255,.8)';g.fill()}
  g.beginPath();g.ellipse(-34,190,18,60,.25,0,7);g.fillStyle='rgba(255,255,255,.28)';g.fill();g.beginPath();g.ellipse(2,398,38,34,0,0,7);g.fillStyle='rgba(255,255,255,.16)';g.fill();
  return cache[key]={cv,k}}
// ruch: 0 = leży; zamach 0,17 s (wolno w górę, szybko w dół), dotknięcie dokładnie w n.t, potem krótkie ugięcie
function pose(E,t,k){let nx=null,la=null;for(const n of E.hits[k]){if(n.t>t){nx=n;break}la=n}const held=!!(la&&la.d&&t<la.t+la.d),end=la?la.t+(la.d||0):-9,gap=nx?nx.t-end:9,T=min(.17,gap*.8);let up=0;
  if(nx&&!held){const u=1-(nx.t-t)/T;if(u>0)up=u<.6?sin(PI/2*u/.6):1-pow((u-.6)/.4,2)}
  for(const q of E.s.stops||[]){const u=t-q.t;if(u>-.2&&u<.16)up=max(up,1.1*(u<-.08?sin(PI/2*(u+.2)/.12):u>.06?1-(u-.06)/.1:1))}
  if(E.s.klick==='klassik'&&nx&&!held){const u=(nx.t-t)/min(.17,gap*.85);up=u<1&&u>0?min(1,sin(PI*min(1,(1-u)*.96))*1.1):up>1?up:0;for(const q of E.s.stops||[]){const z=t-q.t;if(z>-.2&&z<.16)up=max(up,1.1*(z<-.08?sin(PI/2*(z+.2)/.12):z>.06?1-(z-.06)/.1:1))}}
  const e=la?t-end:9,im=held?1:e<.13?1-e/.13:0;return{up,im,held}}
const mass=.9,zehe=1152; // wielkość i czubek na górnej krawędzi pola
function shoes(E,t){if(!E.__v3){E.__v3=1;const v=E.s.vote;if(v&&E.s.fuss==='sneaker')E.vsh=v.shoes.map(o=>['L','R'].map(k=>sneaker(E.L[k][2],['#ffffff','#fff1d6'].includes(hex(o.body).toLowerCase())?hex(o.toe):hex(o.body))))}const g=E.g,w=E.s.worlds[E.worldAt(t)],fuss=E.s.fuss==='fuss';for(const k in E.L){const m=E.L[k][3],c=E.L[k][2],sk=(w.shoes&&(w.shoes[k]||w.shoes))||{},sp=fuss?stopa(c):sneaker(c,sk.toe3||hex(sk.body||'#ffffff')),P=pose(E,t,k);
    const s=mass*(1+.11*P.up-.045*P.im),x=540+E.x0[k],y=zehe-34*P.up+5*P.im,mid=230*mass;
    g.save();g.globalAlpha=.42-.16*P.up;g.translate(x+10+20*P.up,y+mid+16+46*P.up);g.scale(s*(1.02+.04*P.up),s*(1.02+.04*P.up));g.translate(0,-230);schuhForm(g);g.filter='none';g.fillStyle='#05060c';g.fill();g.restore();
    g.save();g.translate(x+(P.held?2*sin(t*90):0),y+mid);g.rotate(m*.03);g.scale((m>0?-1:1)*s,s);g.translate(0,-230);g.drawImage(sp.cv,-150,-40,sp.cv.width/sp.k,sp.cv.height/sp.k);g.restore()}}
// trafienie: pole zapala się w jednej klatce, jedna fala, kilka iskier od krawędzi
function treffer(E,t){if(E.s.klick==='klassik')return;const g=E.g;for(let i=0;i<E.all.length;i++){const n=E.all[i];if(n.t>t)break;const held=n.d&&t<n.t+n.d,d=t-n.t;if(d>.4&&!held)continue;for(const k of n.l==='B'?['L','R']:[n.l]){const[a,b,c0]=E.L[k],c=n.l==='B'?'#ffe27a':c0,y0=1182,s0=y0-HZ,s1=PB-HZ,Q=[[540+a*s0,y0],[540+b*s0,y0],[540+b*s1,PB],[540+a*s1,PB]],cx=540+(a+b)/2*1145,cy=1277;
      const v=held?.75:max(0,1-d/.22);if(v>0){poly(g,Q,rgba(c,.85*v));poly(g,Q,rgba('#ffffff',.75*(held?.2:max(0,1-d/.07))));poly(g,Q,null,rgba('#ffffff',v),9)}
      const e=d/.3;if(e<1){const z=1+.34*(1-pow(1-e,3));poly(g,Q.map(([x,y])=>[cx+(x-cx)*z,cy+(y-cy)*z]),null,rgba(lt(hex(c),.4),1-e),8*(1-e)+1);
        g.lineCap='round';for(let j=0;j<8;j++){const an=-PI*(.06+.88*(j+.5*rnd(i*9+j))/8),r0=150+190*(1-pow(1-e,2)),l=34*(1-e);line(g,[[cx+cos(an)*r0,cy-10+sin(an)*r0*.8],[cx+cos(an)*(r0+l),cy-10+sin(an)*(r0+l)*.8]],rgba(j%2?'#ffffff':lt(hex(c),.35),1-e),7*(1-e)+1)}}}}}
module.exports={shoes,treffer,pose,sneaker,stopa};
