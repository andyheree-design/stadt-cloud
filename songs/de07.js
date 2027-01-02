// DE 07: „Papa Frita Song (Papas Fritas)” – Twevis, silnik v2. Muzyka: schnitt_pf.py (takty 18–29 + 42–koniec, dziury wypełnione perkusją). Od pola ziemniaków do króla frytek, LEVEL 1–4 i pułapki STOPP!
require('../src/kanu.js');const FI=require('../src/fritten.js').F,O=require('../src/liebe.js');
const Q=global.__kurz,DUR=Q?58:61.6,BT=60/132.5,BAR=BT*4,f=x=>+x.toFixed(3),K=j=>f(.1+j*BAR),E4=Q?30:32,VOTE=f(K(E4)+(Q?0:.42));O.phase(.1,BT);
const notes=[],stops=[];let s=1;const nx=()=>(s^=1)?'R':'L';
// szesnastki w takcie filmu: B = obie, S = pułapka, H = trzymaj, L/R = wymuszona noga. Kroki tylko tam, gdzie w muzyce jest uderzenie; czas = prawdziwe uderzenie (ref/pf_takt.json)
const TK=require('../ref/pf_takt.json').ms,src=j=>j<12?j+18:j<30?j+30:j<32?j+28:62,tm=(j,q)=>{const o=TK[src(j)];return f(K(j)+q*BT/4+(o?o[q]:0)/1000)};
const P={0:[4,8,12],1:[0,4,8,12],2:['B0',4,8,12],3:[0,4,8,12],4:['B0',4,8,12],5:[0,4,6,8,12],6:['B0',4,8,10,12],7:[0,4,6,8,12],
 8:['B0',4,8,12],9:[0,4,8,10,12],10:['B0',4,'S8',12],11:[0,4,8,10,12],
 12:['B0',4,8,10,12],13:[0,4,6,8,12,14],14:['B0',4,8,10,12,14],15:[0,4,6,8,10,12],16:['B0',4,8,12],17:['L0','L4','L8','S12'],18:['B0',4,6,8,12,14],19:[0,4,6,8,10,12,14],
 20:['B0',4,6,8,10,12,14],21:[0,2,4,6,8,10,12],22:['B0',4,6,'B8',12,14],23:[0,2,4,8,10,12],24:['B0',4,8,12,14],25:[0,4,'S8',12,14],26:['B0','S6',12,14],27:[0,4,6,8,12],28:['B0',4,6,8,12,14],29:['R0','R4','R8',12,14],30:['B0',4,6,8,12,14],31:[0,4,6,8,10,12,14],32:['B0']};
for(let j=0;j<=E4;j++)for(const x of P[j]||[]){const o=typeof x==='string'?x[0]:'',q=o?+x.slice(1):x,t=tm(j,q);if(t>VOTE-.2)continue;if(o==='S'){stops.push({t});continue}
 if(o==='L'||o==='R')s=o==='R'?1:0;notes.push({t,d:o==='H'?f(BT*1.5):0,l:o==='B'?'B':o==='L'||o==='R'?o:nx()})}
const seq=(side,a,b,l,d)=>{const q=l.split(' '),o=[];for(let t=a,i=0;t<b;t+=d,i++)o.push({side,t,c:q[i%q.length],i});return o},pr=(side,a,b,l,d)=>{const q=l.split(' '),o=[];for(let t=a,i=0;t<b;t+=d,i++)o.push({side,t,prop:q[i%q.length]});return o};
const SK={acker:{body:'#3f9a45',toe:'#7a4a24',lace:'#fff0b0',sole:'#5a3414'},koch:{body:'#ffffff',toe:'#e5243b',lace:'#e5243b',sole:'#2b2d3a'},bude:{body:'#e5243b',toe:'#ffffff',lace:'#ffe23a',sole:'#ffe23a'},oel:{body:'#ff8a1f',toe:'#ffe27a',lace:'#5a1a08',sole:'#c8102e'},salz:{body:'#eaf4ff',toe:'#2f8fff',lace:'#2f6fe0',sole:'#8fd6ff'},party:{body:'#ffcf3a',toe:'#ff3db5',lace:'#2a0b52',sole:'#4de3ff'},ketch:{body:'#d4152b',toe:'#fff1c9',lace:'#ffffff',sole:'#fff1c9'},gold:{body:'#f2b632',toe:'#b3122a',lace:'#ffffff',sole:'#ffe9a8'}};
const WE=(theme,j,j1,shoes,bein,l,r,pl,prr,d=1.02)=>{const at=j?K(j):0,b=Math.min(j1?K(j1):DUR+1.5,DUR+1.5);return{theme,at,beat:BT,bar:BAR,shoes,bein:{hose:bein[0],socke:bein[1],streif:bein[2]},obj:[...seq(-1,at+(at?.45:.3),b-.1,l,d),...seq(1,at+(at?.75:.6),b-.1,r,d),...pr(-1,at+.95,b-.2,pl,d),...pr(1,at+1.25,b-.2,prr,d)].sort((x,y)=>y.t-x.t)}};
const worlds=[
 WE('acker',0,4,SK.acker,['#3a5f9a','#fff0b0','#3f9a45'],'f_papa f_kart f_lady f_kart','f_lady f_bauer f_kart f_papa','q7_korb q7_schild q7_korb','q7_traktor q7_korb q7_schild'),
 WE('kueche',4,8,SK.koch,['#2b2d3a','#ffffff','#e5243b'],'f_koch f_angst f_kart f_angst','f_angst f_lady f_koch f_angst','q7_schaeler q7_topf q7_korb','q7_topf q7_schaeler q7_topf'),
 WE('bude',8,12,SK.bude,['#33508a','#ffffff','#e5243b'],'f_tuete f_wirt f_cool f_stab','f_stab f_tueteC f_wirt f_tuete','q7_imbiss q7_schild q7_imbiss','q7_imbiss q7_korb q7_imbiss'),
 WE('oel',12,16,SK.oel,['#4a1a10','#ffe27a','#e5243b'],'f_stabH f_stabG f_tuete f_stabH','f_stabG f_stabH f_stab f_stabC','q7_sieb q7_thermo q7_sieb','q7_thermo q7_sieb q7_thermo'),
 WE('salz',16,20,SK.salz,['#2f5a96','#ffffff','#2f8fff'],'f_salz f_fiesta f_stab f_salzC','f_fiesta f_salzC f_salz f_stabC','q7_zahl q7_salzberg q7_zahl','q7_salzberg q7_zahl q7_salzberg'),
 WE('disco',20,24,SK.party,['#1b1c2b','#ffcf3a','#ff3db5'],'f_dj f_stabC f_tueteC f_lady','f_tuete f_dj f_fiesta f_stabG','q7_box q7_dj q7_box','q7_dj q7_box q7_dj',.96),
 WE('sosse',24,28,SK.ketch,['#22232f','#fff1c9','#d4152b'],'f_ketch f_stabH f_ketch f_tuete','f_mayo f_stab f_mayo f_tueteC','q7_pfuetze q7_schwerter','q7_schwerter q7_pfuetze',.96),
 WE('thron',28,0,SK.gold,['#ffffff','#f2b632','#b3122a'],'f_koenig f_tuete f_dj f_stabC','f_fiesta f_koenig f_ketch f_papa','q7_thron q7_feuer q7_fritte','q7_fritte q7_thron q7_feuer',.96)];
const cn=t=>notes.filter(n=>n.t<=t+.01).length,cm=(j,q=0)=>cn(K(j)+q*BT/4);
module.exports={thema:{original:{artist:'Twevis',title:'Papa Frita Song (Papas Fritas)',sprache:'es'},song:'Papas Fritas (mem)',klima:'śmieszny latynoski mem o frytkach: ziemniak z pola przez kuchnię, budkę, frytownicę i deszcz soli trafia na dyskotekę, w bitwę ketchup–majonez i na tron króla frytek',
 figuren:Object.keys(FI),requisiten:'korb schild traktor schaeler topf imbiss sieb thermo salzberg zahl box dj pfuetze schwerter thron fritte feuer'.split(' ').map(x=>'q7_'+x),welten:['acker','kueche','bude','oel','salz','disco','sosse','thron']},
 title:'Tippe mit den FÜSSEN',emoji:'🦶',dur:DUR,lanes:2,notes,stops,words:{L:'LINKS',R:'RECHTS',B:'BEIDE'},
 level:[{t:.12,n:1,x:'ROHE KARTOFFEL',c:'#8fe07a'},{t:f(K(8)+.05),n:2,x:'ACHTUNG, STOPP-FALLEN!',c:'#ffe23a'},{t:f(K(12)+.05),n:3,x:'AB INS HEISSE FETT!',c:'#ff9a2e'},{t:f(K(20)+.05),n:4,x:'FRITTEN-WAHNSINN',c:'#ff5ad0'}],
 combo:{[cm(7,8)]:cm(7,8)+'x GESCHÄLT!',[cm(19,14)]:cm(19,14)+'x GESALZEN!',[cm(27,8)]:cm(27,8)+'x KNUSPRIG!'},
 calls:[{t:f(K(1)+.1),d:1.5,x:'SCHAFFST DU ALLE 4?'},{t:f(K(4)+.1),d:1.3,x:'AB IN DIE KÜCHE!'},{t:f(K(14)+.1),d:1.2,x:'175 GRAD!'},{t:f(K(16)+.1),d:1.5,x:'NUR LINKS!'},{t:f(K(24)+.1),d:1.4,x:'KETCHUP ODER MAYO?'},{t:f(K(27)+12.5*BT/4),d:1.3,x:'FRITTEN-KÖNIG!'},{t:f(K(28)+13*BT/4),d:1.2,x:'NUR RECHTS!'}],
 vote:{t:VOTE,top:'GESCHAFFT?',q:'Welcher Song kommt als Nächstes?',songs:[['German Flow','BIZ'],['365','Sampagne'],['oh yeah?','Steve Lacy']],q2:'Und welche Schuhe?',shoes:[{n:'KETCHUP',acc:'#d4152b',...SK.ketch},{n:'SALZ',acc:'#2f8fff',...SK.salz},{n:'KÖNIG',acc:'#f2b632',...SK.gold}],style:{cols:['#c8102e','#d98a00','#2f8a4a'],line:'#ffe23a',card:'#3a1266',ink:'#ffffff'},cta:'Kommentiere z. B. „A3“'},
 v2:{lang:'de',drop:[[K(12),K(16)],[K(20),K(24)],[K(28),K(30)]]},worlds};
