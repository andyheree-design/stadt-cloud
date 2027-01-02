// DE 08: Akim4t4 – Y&Y (sag nochmal), pod OFICJALNY dźwięk TikToka 7720320312345069574 (60,0 s = piosenka 60,0362–120,0362 s, od 0:00). Plik bez muzyki, stopy A (sneaker).
const FI=require('../src/drama.js').F,O=require('../src/liebe.js'),M=require('../ref/yy_trommel.json');
// v2 (uwaga użytkownika 2.01: „jak pierwszy odcinek”, czyli DE 02): ok. 1,1 kroku na uderzenie, równa siatka, obraz razem z dźwiękiem (vor 0), światy na wejściach muzyki (takty 2,6,10,14,18,22,26).
// Pełny bit gra tylko w taktach 6–12 (stopa 0 i 6, klaśnięcie 8); resztę dopełnia własna perkusja na krokach: klick_ton.py (plik ma tylko ją, piosenka z biblioteki TikToka).
const DUR=60,BT=60/121,BAR=BT*4,f=x=>+x.toFixed(3),G=-.012,K=j=>f(M.t0+G+j*BAR),T=(j,q)=>f(M.t0+G+j*BAR+q*BAR/16),VOTE=f(K(28)+.45);O.phase(M.t0+G,BT);
const V=[0,4,8,12],GR=['L0','R4','L6','R8','L12','R14'];
const P={0:[8,12],1:V,2:['B0',4,8,12],3:V,4:['B0',4,8,12],5:[0,'S6',12],
 6:['B0','R4','L6','R8','L12'],7:['R0','L6','R8','L12','R14'],8:['B0','R4','L6','R8','L12','R14'],9:['S2','R8','L12'],
 10:['B0','R4','L6','R8','L12'],11:['R0','L6','R8','L12','R14'],12:['B0','R4','L6','R8','L12','R14'],13:['S2','R8','L12'],
 14:['B0',4,8,12],15:[0,4,8,12,14],16:['B0',4,8,12],17:['L0','L4','L8','S12'],18:['B0',4,8,12],19:[0,4,8,12,14],20:['B0',4,8,12],21:[0,4,'S10'],
 22:['B0','R4','L6','R8','L12'],23:GR,24:['B0','R4','L6','R8','L12','R14'],25:['R0','R4','R8','R12'],26:['B0',4,8,12],27:GR,28:['B0']};
const notes=[],stops=[];let s=1;const nx=()=>(s^=1)?'R':'L';
for(let j=0;j<=28;j++)for(const x of P[j]){const o=typeof x==='string'?x[0]:'',q=o?+x.slice(1):x,t=T(j,q);if(o==='S'){stops.push({t});continue}if(o==='L'||o==='R')s=o==='R'?1:0;notes.push({t,d:0,l:o==='B'?'B':o||nx(),q,j})}
const seq=(side,a,b,l,d)=>{const q=l.split(' '),o=[];for(let t=a,i=0;t<b;t+=d,i++)o.push({side,t,c:q[i%q.length],i});return o},pr=(side,a,b,l,d)=>{const q=l.split(' '),o=[];for(let t=a,i=0;t<b;t+=d,i++)o.push({side,t,prop:q[i%q.length]});return o};
const sk=(toe3,body,lace)=>({toe3,body,toe:toe3,lace,sole:'#ffffff'});
const WE=(theme,j,j1,toe,l,r,pl,prr,d=1.02)=>{const at=j?K(j):0,b=Math.min(j1?K(j1):DUR+1.5,DUR+1.5);return{theme,at,beat:BT,bar:BAR,shoes:{toe3:toe},obj:[...seq(-1,at+(at?.45:.3),b-.1,l,d),...seq(1,at+(at?.75:.6),b-.1,r,d),...pr(-1,at+.95,b-.2,pl,d),...pr(1,at+1.25,b-.2,prr,d)].sort((x,y)=>y.t-x.t)}};
const worlds=[
 WE('d_yy',0,2,'#e5173f','d_nacht d_sieS d_erS','d_tag d_erW d_flag','y_mond y_halb y_herz','y_sonne y_yy z_warn'),
 WE('d_regen',2,6,'#4a7cff','d_erR d_rotZ d_erZ','d_rotK d_erR d_herz','y_brief k_laterne y_auto','z_zelle y_haus k_laterne'),
 WE('d_date',6,10,'#e5173f','d_rotG d_kell d_flag','d_erG d_rotZ d_kell','z_kerze y_wein y_rosen','y_wein z_kerze z_warn'),
 WE('d_chat',10,14,'#8a5cff','d_erH d_tel d_boo','d_tel d_rotZ d_erH','z_chat y_handy z_warn','y_handy z_chat z_ex'),
 WE('d_all',14,18,'#3fe0d0','d_astro d_alien d_boo d_astro','d_alien d_rotK d_herz d_alien','y_rakete y_planet z_ex y_ufo','y_ufo y_erde y_rakete y_planet'),
 WE('d_amor',18,22,'#ff5c8a','d_amor d_flag d_amorW d_herz','d_amorW d_herz d_amor d_flag','y_ziel y_pfeile y_herz z_warn','y_pfeile y_beton y_ziel y_herz'),
 WE('d_fest',22,26,'#ffcf4a','d_braut d_flag d_kell d_mann','d_mann d_rotT d_braut d_herz','z_torte z_ring y_rosen z_warn','z_ring y_herz z_torte y_rosen',.98),
 WE('d_dach',26,0,'#e5173f','d_braut d_boo d_flag d_mann','d_mann d_amorW d_rotT d_tel','k_box y_yy z_ring k_rakete','k_rakete z_torte k_box y_herz',.96)];
const cn=t=>notes.filter(n=>n.t<=t+.01).length,cm=(j,q=0)=>cn(K(j)+q*BT/4);
module.exports={thema:{original:{artist:'Akim4t4',title:'Y&Y (sag nochmal)',sprache:'de'},song:'Y&Y (sag nochmal)',klima:'najbardziej toksyczna para: dzień i noc, ulewa pod jej domem, restauracja, czat „gelesen”, kosmos, Amor, wesele, dach',figuren:Object.keys(FI),requisiten:['y_mond','y_halb','y_herz','y_sonne','y_yy','y_brief','y_auto','y_haus','y_wein','y_rosen','y_handy','y_rakete','y_planet','y_ufo','y_erde','y_ziel','y_pfeile','y_beton','z_warn','z_zelle','z_kerze','z_chat','z_ex','z_torte','z_ring','k_laterne','k_box','k_rakete'],welten:worlds.map(w=>w.theme)},
 title:'Tippe mit den FÜSSEN',emoji:'🦶',dur:DUR,lanes:2,notes,stops,fuss:'sneaker',klick:'klassik',words:{L:'LINKS',R:'RECHTS',B:'BEIDE'},
 level:[{t:.12,n:1,x:'FRISCH VERLIEBT',c:'#ff8fb0'},{t:f(K(6)+.05),n:2,x:'ACHTUNG, STOPP-FALLEN!',c:'#ffcf4a'},{t:f(K(14)+.05),n:3,x:'BEZIEHUNGSPAUSE',c:'#3fe0d0'},{t:f(K(22)+.05),n:4,x:'HOCHZEIT?!',c:'#ff5c8a'}],
 combo:{[cm(8,0)]:cm(8,0)+'x VERKNALLT!',[cm(16,0)]:cm(16,0)+'x GEGHOSTET!',[cm(24,0)]:cm(24,0)+'x TRAUMPAAR!'},
 calls:[{t:f(K(1)+.05),d:1.4,x:'SCHAFFST DU ALLE 4?'},{t:f(K(2)+.1),d:1.4,x:'SIE MACHT NICHT AUF!'},{t:f(K(10)+.05),d:1.4,x:'ER HAT GELESEN...'},{t:f(K(15)+.1),d:1.5,x:'SIE BRAUCHT ABSTAND!'},{t:f(K(17)-.05),d:1.5,x:'NUR LINKS!'},{t:f(K(18)+.1),d:1.4,x:'AMOR TRIFFT NICHTS'},{t:f(K(25)-.05),d:1.5,x:'NUR RECHTS!'},{t:f(K(26)+.05),d:1.4,x:'JETZT ALLES!'}],
 vote:{t:VOTE,top:'GESCHAFFT?',q:'Welcher Song kommt als Nächstes?',songs:[['Verschwommen','Ski Aggu & Ericson'],['365','Sampagne'],['German Flow','BIZ']],q2:'Und welche Schuhe?',shoes:[{n:'HERZ',acc:'#e5173f',...sk('#e5173f','#e5173f','#ffffff')},{n:'GOLD',acc:'#ffcf4a',...sk('#ffcf4a','#ffcf4a','#ffffff')},{n:'ALIEN',acc:'#3fe0d0',...sk('#3fe0d0','#3fe0d0','#ffffff')}],style:{cols:['#e5173f','#d98a00','#6a3fd8'],line:'#ffcf4a',card:'#3a1248',ink:'#ffffff'},cta:'Kommentiere z. B. „B1“'},
 v2:{lang:'de',drop:[[K(6),K(9)],[K(10),K(13)],[K(22),K(26)]]},worlds};
