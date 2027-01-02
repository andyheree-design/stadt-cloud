// EN 02 „oh yeah?” – Steve Lacy. 144 BPM, raz = .1 + j*5/3 (out/schnitt_oy.py: takty 63–88, sklejka na „raz”, takty 48+). Takt 24 = cisza w piosence → pauza z pułapkami.
// Światy pod słowa (tylko wewnętrznie): zachęta → skoki i „oh hey!”, dom i wspomnienia → domówka, strach przed stratą → finał „STILL HERE!”. Bez tekstu piosenki na ekranie.
const O=require('../src/liebe.js');const {F}=require('../src/ohyeah.js');
const Q=global.__kurz,TT=global.__tt,DUR=TT?60:Q?58.4:62,BT=60/144,BAR=4*BT,f=x=>+x.toFixed(3),K0=TT?1.2835:.1,K=j=>f(K0+j*BAR),E4=TT?33:Q?32:34,VOTE=K(E4);O.phase(K0,BT); // TT = pod oficjalny dźwięk TikToka 7662052657323182081 (piosenka 19,1225–79,1225 s)
const SK={feder:{body:'#2f6fe0',toe:'#ffffff',lace:'#ffcf3a',sole:'#ffffff'},retro:{body:'#ff7a2e',toe:'#fff1d6',lace:'#fff1d6',sole:'#fff1d6'},korb:{body:'#ffffff',toe:'#e0342f',lace:'#1a0d1f',sole:'#ffffff'},dunk:{body:'#18b5a6',toe:'#4a1a4f',lace:'#fff1d6',sole:'#ffcf3a'},kasino:{body:'#fff1d6',toe:'#e0342f',lace:'#1a0d1f',sole:'#1a0d1f'},gummi:{body:'#ffcf3a',toe:'#ffcf3a',lace:'#c98a00',sole:'#c98a00'},karo:{body:'#fff1d6',toe:'#4a1a4f',lace:'#18b5a6',sole:'#fff1d6'},gold:{body:'#f2b632',toe:'#f2b632',lace:'#fff1d6',sole:'#fff1d6'}};
// szesnastki w takcie; B = obie, S = pułapka STOP!, H = przytrzymaj, L/R = ta sama noga, liczba = na zmianę
const P=[[8,12],['B0',4,8,12],[0,4,8,12],[0,4,6,8,12],[0,4,8,'B12'],
 ['B0',4,8,12],[0,4,6,8,12],[0,4,6,8,'B12'],[0,4,8,12,14],
 ['B0',4,'S8',12],[0,4,6,8,10,12],['L0','L4','L8','L12'],[0,4,6,8,'S12'],
 ['B0',4,6,8,10,12,14],[0,4,6,8,'B12'],['H0',8,10,12,14],[0,4,6,8,'S12'],
 ['B0',4,6,8,10,12],['R0','R4','R8','R12'],[0,2,4,6,8,'B12'],[0,4,'S8',12,14],
 ['B0',4,6,8,10,12,14],['H0',8,10,12,14],[0,4,6,8,10,'B12'],['B0','S6','S12'],
 ['B0',4,6,8,10,12,14],[0,2,4,6,8,12,14],['B0','B4',8,10,12,14],[0,4,6,8,'S12'],
 ['B0',4,6,8,10,12,14],[0,2,4,6,8,10,12,14],['B0',4,6,8,10,'B12'],[0,2,4,6,8,10,12,14],['B0','B4','B8']];
const GR={0:-2,2:-4,4:-3,6:7,8:-13,10:-10,12:-6,14:-13}; // groove piosenki w ms, zmierzone: schlag_en.py
if(TT){P[24]=['B0',4,'S8',12,14];P[32]=['B0',4,'B8','B12'];P[-1]=[8,12]}
let s=0;const nx=()=>(s^=1)?'L':'R',notes=[],stops=[];
for(let j=TT?-1:0;j<E4;j++)for(const x of P[j]){const o=typeof x==='string'?x[0]:'',q=o?+x.slice(1):x,t=f(K(j)+q*BT/4+(GR[q]||0)/1000);if(t>VOTE-.2)continue;if(o==='S'){stops.push({t,x:'STOP!'});continue}
 if(o==='L'||o==='R')s=o==='R'?0:1;notes.push({t,d:o==='H'?f(BT*1.5):0,l:o==='B'?'B':o==='L'||o==='R'?o:nx()})}
const seq=(side,a,b,l,d)=>{const q=l.split(' '),o=[];for(let t=a,i=0;t<b;t+=d,i++)o.push({side,t:f(t),c:'o_'+q[i%q.length],i});return o},pr=(side,a,b,l,d)=>{const q=l.split(' '),o=[];for(let t=a,i=0;t<b;t+=d,i++)o.push({side,t:f(t),prop:'k_'+q[i%q.length]});return o};
const WE=(theme,j,j1,boot,bein,l,r,pl,prr,d=1.02)=>{const at=j?K(j):0,b=Math.min(j1?K(j1):DUR+1.5,DUR+1.5);return{theme,at,beat:BT,bar:BAR,boot,shoes:SK[boot],bein:{hose:bein[0],socke:bein[1],streif:bein[2]},obj:[...seq(-1,at+(at?.45:.3),b-.1,l,d),...seq(1,at+(at?.75:.6),b-.1,r,d),...pr(-1,at+.95,b-.2,pl,d),...pr(1,at+1.25,b-.2,prr,d)].sort((x,y)=>y.t-x.t)}};
const worlds=[
 WE('wolken',0,5,'feder',['#ff5a8a','#ffffff','#ffcf3a'],'flug ruf flugf wolkeh','rufs flugf herz flug','sonne tramp ballon','tramp yeah ballon'),
 WE('strasse',5,9,'retro',['#3a4a8a','#fff1d6','#ff7a2e'],'wink rot taubes roll','wer frages taube cool','schild hydrant laterne','cabrio hydrant schild'),
 WE('platz',9,13,'korb',['#e0342f','#ffffff','#ffcf3a'],'baller ball ref dribb','oma ballerin balls dribb','korb finger baelle','korb baelle tafel'),
 WE('halle',13,17,'dunk',['#4a1a4f','#ffcf3a','#18b5a6'],'ballerin balls oma ruf','baller ref ball ballerin','pokal finger korb','finger tafel pokal'),
 WE('kasino',17,21,'kasino',['#1f1428','#fff1d6','#e0342f'],'croup wuerfs ruf glam','glam fraget wuerf croup','slot chips rad','rad slot chips'),
 WE('regen',21,25,'gummi',['#2b3350','#ffcf3a','#ff7a2e'],'schirm frages wolkes herzt','nass schirmf herzt frage','laterne pfuetze boxhand','boxhand laterne pfuetze'),
 WE('party',25,29,'karo',['#18b5a6','#fff1d6','#ff7a2e'],'tanz boom nick ruf','cool tanz boomp roll','platte lampe sofa','lampe sofa platte'),
 WE('dach',29,0,'gold',['#4a1a4f','#ffffff','#ffcf3a'],'herzs tanz rufs cool','gitarre fraget boom herzs','yeah rakete box','rakete yeah box'),
];
const cn=t=>notes.filter(n=>n.t<=t+.01).length,cm=(j,q=0)=>cn(K(j)+q*BT/4);
module.exports={thema:{original:{artist:'Steve Lacy',title:'oh yeah?',sprache:'en'},song:'oh yeah?',klima:'pewność siebie kontra znak zapytania: skoki, niezręczne „oh, hey!”, kosz, ulewa wątpliwości, kasyno TAK/NIE, domówka, finał na dachu',figuren:Object.keys(F),requisiten:'sonne tramp ballon yeah schild hydrant laterne cabrio korb baelle tafel pokal finger slot chips rad pfuetze boxhand platte lampe sofa box rakete'.split(' ').map(x=>'k_'+x),welten:worlds.map(w=>w.theme)},
 title:'Tap with your FEET',emoji:'🦶',dur:DUR,lanes:2,boots:1,notes,stops,words:{L:'LEFT',R:'RIGHT',B:'BOTH'},
 level:[{t:TT?K(0)+.02:.12,n:1,x:'OH YEAH? SHOW ME!',c:'#8fe07a'},{t:f(K(9)+.05),n:2,x:"DON'T STEP ON STOP!",c:'#ffe23a'},{t:f(K(17)+.05),n:3,x:'FEELING LUCKY?',c:'#ff9a2e'},{t:f(K(25)+.05),n:4,x:'PARTY MODE',c:'#ff5ad0'}],
 combo:{[cm(7,12)]:cm(7,12)+'x OH YEAH!',[cm(15,8)]:cm(15,8)+'x ON FIRE!',[cm(23,12)]:cm(23,12)+'x UNREAL!',[cm(Q?29:31,12)]:cm(Q?29:31,12)+'x LEGEND!'},
 calls:[{t:f(K(1)+(TT?.12:.1)),d:1.5,x:'CAN YOU BEAT ALL 4?'},{t:f(K(5)+.1),d:1.5,x:'WAS THAT WAVE FOR YOU?'},{t:f(K(10)+10.5*BT/4),d:1.2,x:'LEFT ONLY!'},{t:f(K(13)+.1),d:1.3,x:'TOO EASY? PROVE IT!'},{t:f(K(14)+11*BT/4),d:1.1,x:'HOLD IT!'},{t:f(K(18)-.08),d:1.2,x:'RIGHT ONLY!'},{t:f(K(21)+.1),d:1.3,x:'HAVING DOUBTS?'},{t:f(K(24)+.1),d:1.4,x:TT?"DON'T FALL FOR IT!":'WAIT FOR IT...'},{t:f(K(29)+.1),d:1.4,x:'LAST ROUND. GO!'}],
 vote:{t:VOTE,top:'DID YOU MAKE IT?',q:'Which song is next?',songs:[["Choosin' Texas",'Ella Langley'],['Man I Need','Olivia Dean'],['Opalite','Taylor Swift']],q2:'And which shoes?',shoes:[{n:'GOLD',acc:'#f2b632',boot:'gold',...SK.gold},{n:'CLOUD',acc:'#2f6fe0',boot:'feder',...SK.feder},{n:'LUCKY',acc:'#e0342f',boot:'kasino',...SK.kasino}],style:{cols:['#e0342f','#d97a00','#128a7e'],line:'#ffcf3a',card:'#4a1a4f',ink:'#ffffff'},cta:'Comment e.g. “A3”'},
 v2:{lang:'en',drop:[[K(1),K(5)],[K(25),K(29)],[K(29),VOTE]]},worlds};
