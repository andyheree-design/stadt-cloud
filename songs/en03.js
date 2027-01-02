// EN 03: Katy Perry – The One That Got Away, pod OFICJALNY dźwięk TikToka 6749591032469391362 (60,0 s, od 0:00). Historia: uciekł lewy but.
// Wzór piosenki: @toetaptest 6,1 mln, @footsyncofficial 1,2 mln w 0,9 dnia (2.01.2027). Układ jak DE 02: równa siatka, vor 0, światy na taktach 5,9,13,17,21,25,29; takt 16 = cisza (STOP), takt 17 = refren.
const FI=require('../src/away.js').F,O=require('../src/liebe.js'),M=require('../ref/katy_trommel.json');
const DUR=60,BAR=M.bar,BT=BAR/4,f=x=>+x.toFixed(3),G=M.g||0,K=j=>f(M.t0+G+j*BAR),T=(j,q)=>f(M.t0+G+j*BAR+q*BAR/16),VOTE=f(K(31)+.45);O.phase(M.t0+G,BT);
const V=[0,4,8,12],LL=['L0','R4','R8','L12'],RR=['R0','L4','L8','R12'],B2=['B0',4,8,12],BB=['B0',4,'B8',12];
const P={0:[4,8,12],1:B2,2:V,3:LL,4:V,5:B2,6:V,7:['S0',4,8,12],8:RR,9:B2,10:V,11:['L0','L4','L8','S12'],12:V,13:B2,14:LL,15:[0,4,'B8','B12'],16:['B0','S8'],
 17:B2,18:V,19:BB,20:LL,21:B2,22:V,23:['S0',4,8,12],24:['R0','R4','R8','R12'],25:B2,26:BB,27:LL,28:['B0','B4','B8','B12'],29:B2,30:BB,31:['B0']};
const notes=[],stops=[];let s=1;const nx=()=>(s^=1)?'R':'L';
for(let j=0;j<=31;j++)for(const x of P[j]){const o=typeof x==='string'?x[0]:'',q=o?+x.slice(1):x,t=T(j,q);if(o==='S'){stops.push({t});continue}if(o==='L'||o==='R')s=o==='R'?1:0;notes.push({t,d:0,l:o==='B'?'B':o||nx(),q,j})}
const seq=(side,a,b,l,d)=>{const q=l.split(' '),o=[];for(let t=a,i=0;t<b;t+=d,i++)o.push({side,t,c:q[i%q.length],i});return o},pr=(side,a,b,l,d)=>{const q=l.split(' '),o=[];for(let t=a,i=0;t<b;t+=d,i++)o.push({side,t,prop:q[i%q.length]});return o};
const sk=(toe3,body,lace)=>({toe3,body,toe:toe3,lace,sole:'#ffffff'});
const WE=(theme,j,j1,toe,l,r,pl,prr,d=1.04)=>{const at=j?K(j):0,b=Math.min(j1?K(j1):DUR+1.5,DUR+1.5);return{theme,at,beat:BT,bar:BAR,shoes:{toe3:toe},obj:[...seq(-1,at+(at?.45:.3),b-.1,l,d),...seq(1,at+(at?.75:.6),b-.1,r,d),...pr(-1,at+.95,b-.2,pl,d),...pr(1,at+1.25,b-.2,prr,d)].sort((x,y)=>y.t-x.t)}};
const worlds=[
 WE('w_schrank',0,5,'#ff3b4e','a_los a_sock a_tsch','a_wo a_halt a_sock2','a_koffer a_karton a_buegel','a_karton a_buegel a_koffer'),
 WE('w_bahn',5,9,'#2f7bff','a_los a_schaff a_tsch','a_halt a_such a_schaff','a_koffer a_uhr a_gleis','a_gleis a_koffer a_uhr'),
 WE('w_wasch',9,13,'#ff7ab8','a_sock2 a_los a_sock3','a_such a_sock a_halt','a_wasch a_korb','a_korb a_wasch'),
 WE('w_west',13,17,'#ffc93c','a_cow a_kakt a_cow','a_cowB a_such a_kakt','a_wanted a_fassl','a_fassl a_wanted'),
 WE('w_mond',17,21,'#2fd6c3','a_astR a_alien a_astR','a_astB a_astB a_alien','a_rakete a_spur','a_spur a_rakete'),
 WE('w_strand',21,25,'#ffdf5a','a_url a_flip a_flip2','a_wer a_flip2 a_halt','a_palme a_drink','a_drink a_palme'),
 WE('w_meer',25,29,'#ff9a5a','a_tauR a_fisch a_stief','a_tauB a_stief a_fisch','a_schatz a_anker','a_anker a_schatz'),
 WE('w_hoch',29,0,'#ff3b4e','a_mann a_sockT a_flip','a_braut a_sock3 a_kakt','a_torte a_herzb','a_herzb a_torte',.98)];
const cn=t=>notes.filter(n=>n.t<=t+.01).length,cm=(j,q=0)=>cn(K(j)+q*BT/4);
module.exports={thema:{original:{artist:'Katy Perry',title:'The One That Got Away',sprache:'en'},song:'The One That Got Away',klima:'ten jedyny uciekł: lewy but ucieka, prawy go goni przez szafę, dworzec, pralnię, Dziki Zachód, księżyc, plażę i dno morza aż do ślubu',figuren:Object.keys(FI),requisiten:'karton buegel koffer uhr gleis wasch korb wanted fassl rakete spur palme drink schatz anker torte herzb'.split(' ').map(x=>'a_'+x),welten:worlds.map(w=>w.theme)},
 title:'Tap with your FEET',emoji:'🦶',dur:DUR,lanes:2,notes,stops,fuss:'sneaker',klick:'klassik',words:{L:'LEFT',R:'RIGHT',B:'BOTH'},
 level:[{t:.12,n:1,x:'YOUR LEFT SHOE RAN AWAY!',c:'#ff8fb0'},{t:f(K(9)+.05),n:2,x:"DON'T STEP ON STOP!",c:'#ffc93c'},{t:f(K(17)+.05),n:3,x:'HE NEEDS SPACE!',c:'#2fd6c3'},{t:f(K(25)+.05),n:4,x:'SO CLOSE...',c:'#ff9a5a'}],
 combo:{[cm(8,8)]:cm(8,8)+'x RUN!',[cm(15,8)]:cm(15,8)+'x UNREAL!',[cm(24,8)]:cm(24,8)+'x UNSTOPPABLE!'},
 calls:[{t:f(K(1)+.3),d:1.5,x:'CAN YOU CATCH HIM?'},{t:f(K(5)+.1),d:1.4,x:'MISSED THE TRAIN!'},{t:f(K(11)-.1),d:1.4,x:'LEFT ONLY!'},{t:f(K(13)+.1),d:1.4,x:'WANTED: 1 LEFT SHOE'},{t:f(K(21)+.1),d:1.4,x:'HE MOVED ON?!'},{t:f(K(24)-.1),d:1.5,x:'RIGHT ONLY!'},{t:f(K(28)-.1),d:1.5,x:'BOTH! BOTH! BOTH!'},{t:f(K(29)+.1),d:1.4,x:'A PERFECT PAIR!'}],
 vote:{t:VOTE,top:'DID YOU CATCH HIM?',q:'Which song is next?',songs:[['Mr. Brightside','The Killers'],['Empire State of Mind','JAY-Z & Alicia Keys'],['Beauty And A Beat','Justin Bieber']],q2:'And which shoes?',shoes:[{n:'RUNAWAY',acc:'#ff3b4e',...sk('#ff3b4e','#ff3b4e','#ffffff')},{n:'SUNNY',acc:'#ffc93c',...sk('#ffc93c','#ffc93c','#ffffff')},{n:'OCEAN',acc:'#2fd6c3',...sk('#2fd6c3','#2fd6c3','#ffffff')}],style:{cols:['#e0283c','#d98a00','#128a7e'],line:'#ffc93c',card:'#3a1f6a',ink:'#ffffff'},cta:'Comment e.g. “A3”'},
 v2:{lang:'en',drop:[[K(1),K(5)],[K(17),K(21)],[K(29),VOTE]]},worlds};
