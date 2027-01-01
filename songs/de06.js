// DE 06: „Gut genug” – KitschKrieg, Blumengarten & Shirin David, RÓWNO 1:02 (62,00 s, piosenka 14,81–76,81 s), silnik v2. Pierwsze 28 s = rytm de05.
require('../src/kanu.js');require('../src/titel.js');const O=require('../src/liebe.js'),M=require('../ref/gg.json');
const S0=14.81,Q=global.__kurz,DUR=Q?59.5:62,BT=60/122,BAR=BT*4,f=x=>+x.toFixed(3),K=k=>f(M.one+k*BAR-S0);O.phase(((M.one-S0)%BT+BT)%BT,BT);
const VOTE=K(Q?36:37),notes=[];let s=1;const nx=()=>(s^=1)?'R':'L';
// kroki = prawdziwe uderzenia (krok siatki = szesnastka), takt po takcie
const P={8:[0,3,8,11],9:['B0',3,8,11],10:[0,3,8,11],11:['B0',3,8,11],12:[0,3,8,11],13:['B0',3,8,11],14:['B0',4,8,11],15:['B0',4,'H8'],16:['B0',4,8,12],17:[0,4,8,12,14],18:['B0',4,8,12],19:[0,4,8,12,14],20:['B0',4,8,12],21:[0,4,8,10,12,14],22:['B0',4,8,10],23:['P0'],24:['B0',4,8,12],25:[0,4,8,12],26:['B0',4,8,12],27:[0,4,8,10,12],28:['B0',4,8,12],29:[0,4,8,12,14],30:['B0',4,8,12],31:[0,4,8,10,12,14],32:['B0',4,8,10,12],33:[0,4,8,12,14],34:['B0',4,8,10,12],35:['B0',4,8,12,14],36:['B0',4,'B8',10,12,14]};
for(const k in P)for(const x of P[k]){const o=typeof x==='string',q=o?+x.slice(1):x,t=f(K(+k)+q*BT/4);if(t>=.6&&t<VOTE-.2)notes.push({t,d:o&&x[0]==='H'?f(BT*1.5):o&&x[0]==='P'?f(BAR-BT*.75):0,l:o&&x[0]!=='H'?'B':nx()})}
const A=K(10),B=K(12),C=K(14),D=K(16),E=K(19),A2=K(24),B2=K(28),C2=K(32),D2=K(Q?34:35),Z=DUR+1.5;
const seq=(side,a,b,l,d)=>{const q=l.split(' '),o=[];for(let t=a,i=0;t<b;t+=d,i++)o.push({side,t,c:q[i%q.length],i});return o},pr=(side,a,b,l,d)=>{const q=l.split(' '),o=[];for(let t=a,i=0;t<b;t+=d,i++)o.push({side,t,prop:q[i%q.length]});return o};
const SK={herz:{body:'#ff7fb0',toe:'#ff4d8a',lace:'#ffffff',sole:'#ffffff'},cow:{body:'#9a5a2c',toe:'#5f3417',lace:'#ffe2a8',sole:'#3a1f0e'},streber:{body:'#26402f',toe:'#16271d',lace:'#ffd400',sole:'#ffd400'},kanu:{body:'#e5243b',toe:'#a8152a',lace:'#ffffff',sole:'#ffcf3a'},party:{body:'#ffcf3a',toe:'#ff3db5',lace:'#2a0b52',sole:'#4de3ff'},space:{body:'#33207a',toe:'#8dffea',lace:'#ffffff',sole:'#8dffea'},box:{body:'#c8102e',toe:'#15161d',lace:'#ffffff',sole:'#ffcf3a'},queen:{body:'#8a1f4a',toe:'#f2b632',lace:'#ffe9a8',sole:'#f2b632'},swag:{body:'#15161d',toe:'#ff2f8f',lace:'#ffffff',sole:'#ff8fd0'},gold:{body:'#f2b632',toe:'#ffffff',lace:'#c2185b',sole:'#ffffff'}};
const W=(theme,at,b,shoes,l,r,pl,prr,d=1.08)=>({theme,at,beat:BT,bar:BAR,shoes,obj:[...seq(-1,at+(at?.5:.3),b-.1,l,d),...seq(1,at+(at?.8:.6),b-.1,r,d),...pr(-1,at+1.0,b-.2,pl,d),...pr(1,at+1.3,b-.2,prr,d)].sort((x,y)=>y.t-x.t)});
const worlds=[
 W('selbst',0,A,SK.herz,'g_stolz g_spieg g_oma g_jung','g_spieg g_oma g_jung g_stolz','q_spiegel q_pokal q_note','q_note q_spiegel q_pokal'),
 W('usa',A,B,SK.cow,'g_cow g_statue g_cowk','g_cowg g_cowk g_cow','q_burger q_ohr q_flagge','q_flagge q_burger q_ohr'),
 W('schule',B,C,SK.streber,'g_lehr g_schueler g_lehrZ','g_schueler g_lehrZ g_lehr','q_tafel q_duden q_stift','q_duden q_tafel q_stift'),
 W('fluss',C,D,SK.kanu,'g_kanuC g_biber g_kanuL','g_kanuO g_elch g_kanuC','q_tanne q_kanu q_schild','q_schild q_tanne q_ring'),
 W('kanuparty',D,E,SK.party,'g_kanuL g_elch g_kanuC g_biber','g_kanuE g_kanuO g_elch g_kanuL','q_box q_flamme q_kanu','q_flamme q_box q_ring'),
 W('kosmos',E,A2,SK.space,'g_kanuA g_alien g_kanuC g_lehrZ','g_alien g_kanuA g_kanuE g_statue','q_ufo q_handy q_planet','q_planet q_kanu q_ufo'),
 W('ring',A2,B2,SK.box,'t_box t_ring t_box','t_spiegel t_spiegel t_ring','p_sack p_guertel p_glocke','p_guertel p_glocke p_sack'),
 W('schloss',B2,C2,SK.queen,'t_queen t_karr t_ritter','t_fam t_queen t_karr','p_burg p_waage p_krone','p_waage p_krone p_burg'),
 W('laufsteg',C2,D2,SK.swag,'t_jur3 t_modA t_modO','t_modB t_jur5 t_modA','p_kamera p_zehn','p_zehn p_kamera'),
 W('finale',D2,Z,SK.gold,'t_jur10 g_kanuC t_queen g_kanuE','g_kanuL t_jur10w g_kanuO t_box','p_rakete p_zehn q_pokal','q_pokal p_rakete p_zehn'),
];
const HO=[['#33508a','#ffffff','#ff4d8a'],['#3a5f9a','#ffffff','#e5243b'],['#4a4036','#f4f4f7','#ffd400'],['#33508a','#ffffff','#e5243b'],['#1b1c2b','#ffcf3a','#ff3db5'],['#2a1a5e','#8dffea','#ffffff'],['#1b1c2b','#ffffff','#e5243b'],['#4a1f5a','#ffe9a8','#8a1f4a'],['#2b2d3a','#ff8fd0','#ffffff'],['#ffffff','#f2b632','#c2185b']];worlds.forEach((w,i)=>{w.bein={hose:HO[i][0],socke:HO[i][1],streif:HO[i][2]}});
const DE=[['DU',0],[' BIST',0],[' GUT',0],[' GE',0],['NUG',0]],US=[['DOO',0],['BIE',0],[' SCOOT',0],[' CA',0],['NOE?!',0]];
const zeile=(w,g,v)=>{const o=v||[-.95,-.54,-.28,0,.2];return{t:f(Math.max(0,g+o[0]-.12)),e:f(g+1.75),w:w.map(([x],i)=>({x,t:f(Math.max(0,g+o[i]))}))}};
const cn=t=>notes.filter(n=>n.t<=t+.01).length,c1=cn(K(13)+BT),c2=cn(K(18)),c3=cn(K(30)),c4=cn(K(Q?35:36));
module.exports={thema:{original:{artist:'KITSCHKRIEG, Blumengarten & Shirin David',title:'Gut Genug',sprache:'de'},song:'Gut genug (mem: Doobie Scoot Canoe)',klima:'komplement „jesteś wystarczający”, który Amerykanie słyszą jako jointowo-kanadyjskie kanu: lustro, USA, lekcja niemieckiego, rzeka, impreza w kanu, kosmos; potem walka o tytuł z własnym odbiciem, królowa (kariera czy rodzina), jurorzy i pewność siebie na wybiegu, finał 10/10',figuren:[...Object.keys(require('../src/kanu.js').F),...Object.keys(require('../src/titel.js').F)],requisiten:'q_spiegel q_note q_pokal q_burger q_flagge q_ohr q_duden q_tafel q_stift q_tanne q_kanu q_schild q_box q_flamme q_ring q_handy q_planet q_ufo p_sack p_guertel p_glocke p_krone p_burg p_waage p_kamera p_zehn p_rakete'.split(' '),welten:['selbst','usa','schule','fluss','kanuparty','kosmos','ring','schloss','laufsteg','finale']},
 title:'Tippe mit den FÜSSEN',emoji:'🦶',dur:DUR,lanes:2,notes,words:{L:'LINKS',R:'RECHTS',B:'BEIDE'},
 lyrics:[zeile(DE,.67,[-.67,-.46,-.26,0,.14]),zeile(DE,4.61),zeile(US,8.55),zeile(DE,12.49)],
 combo:{[c1]:c1+'x GUT GENUG!',[c2]:c2+'x KANU-KÖNIG!',[c3]:c3+'x KÖNIGLICH!',[c4]:c4+'x 10 VON 10!'},
 calls:[{t:5.9,d:1.5,x:'AMIS HÖREN:'},{t:f(B+.05),d:1.2,x:'NEIN!!!'},{t:f(D-.05),d:1.7,x:'DOOBIE SCOOT CANOE!'},{t:f(E-.05),d:1.2,x:'SPACE-KANU!'},{t:f(K(23)+.05),d:1.6,x:'PSSST ... HALTEN!'},{t:f(A2-.05),d:1.3,x:'ICH GEGEN MICH!'},{t:f(B2-.05),d:1.3,x:'EURE MAJESTÄT!'},{t:f(C2-.05),d:1.3,x:'NUR 3 PUNKTE?!'},{t:f(D2-.05),d:1.4,x:'DU BIST 10 VON 10!'}],
 vote:{t:VOTE,top:'DU ENTSCHEIDEST!',q:'Welcher Song kommt als Nächstes?',songs:[['365','Sampagne'],['Nicole Kidman','Adéla'],['Babydoll','Jamie Miller']],q2:'Und welche Schuhe?',shoes:[{n:'KANU',acc:'#e5243b',...SK.kanu},{n:'COWBOY',acc:'#c98f4e',...SK.cow},{n:'SPACE',acc:'#8dffea',...SK.space}],style:{cols:['#c2185b','#1f6fb0','#2f8a4a'],line:'#ffe23a',card:'#1f1250',ink:'#ffffff'},cta:'Kommentiere z. B. „B1“'},
 v2:{lang:'de',drop:[[D,K(22)],[C2,VOTE]]},worlds};
