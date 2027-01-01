// DE 04: „Alle meine Entchen” HARDTECHNO – własna muzyka (musik.py + gesang.py), 150 BPM, 39 taktów = 62,4 s. Kroki = nuty melodii.
require('../src/ente.js');
const BT=.4,BAR=1.6,DUR=62.4,VOTE=57.6,f=x=>+x.toFixed(3);
const TX=[['Al-le mei-ne Ent-chen','schwim-men auf dem See','schwim-men auf dem See','Köpf-chen in das Was-ser','Schwänz-chen in die Höh!'],['Al-le mei-ne Ze-hen','zap-peln auf dem Klo','zap-peln auf dem Klo','Lin-ker Fuß hat Fuß-krampf','rech-ter so-wie-so!'],['Al-le mei-ne Ent-chen','ste-hen vor der Tür','ste-hen vor der Tür','„Heu-te nicht mit Flos-sen“','sagt der gro-ße Stier!']];
const LEN=[[1,1,1,1,2,2],[1,1,1,1,4],[1,1,1,1,4],[1,1,1,1,2,2],[1,1,1,1,4]];
const notes=[],lyrics=[];let s=0;const nx=()=>(s^=1)?'L':'R',add=(t,l,d=0)=>{if(t>=.6)notes.push({t:f(t),d:f(d),l})};
for(let v=0;v<3;v++){for(let z=0;z<5;z++){let t=(v*12+z*2)*BAR;const w=[],t0=t;let i=0;
  const syl=TX[v][z].split(' ').flatMap(q=>q.split('-').map((x,k)=>({x:(k===0?' ':'')+x})));
  LEN[z].forEach((l,k)=>{w.push({x:syl[k].x,t:f(t)});
   if(l===1)add(t,nx());else if(l===2)add(t,'B');else if(z===2){add(t,'B');add(t+2*BT,nx());add(t+3*BT,nx())}else add(t,nx(),BT*2.4);t+=l*BT});
  lyrics.push({t:f(t0),e:f(t0+2*BAR),w})}
 const q=(v*12+10)*BAR;for(const o of[0,1,2,3])add(q+o*BT,nx());add(q+BAR,'B');add(q+BAR+BT,'B');
 lyrics.push({t:f(q),e:f(q+2*BAR),w:[[0,'QUACK'],[1,' QUACK'],[2,' QUACK'],[3,' QUACK!'],].map(([b,x])=>({x,t:f(q+b*BT)}))})}
const cnt=t=>notes.filter(n=>n.t<=t+.01).length,Q=v=>(v*12+10)*BAR;
const seq=(side,a,b,l,d)=>{const q=l.split(' '),o=[];for(let t=a,i=0;t<b;t+=d,i++)o.push({side,t,c:q[i%q.length],i});return o},pr=(side,a,b,l,d)=>{const q=l.split(' '),o=[];for(let t=a,i=0;t<b;t+=d,i++)o.push({side,t,prop:q[i%q.length]});return o};
const SK={quack:{body:'#ffd21f',toe:'#ff8a1f',lace:'#ffffff',sole:'#ff8a1f'},flosse:{body:'#16b3a8',toe:'#0b7f8c',lace:'#eafffb',sole:'#8dffea'},puschen:{body:'#ff9ec4',toe:'#ff6fa5',lace:'#ffffff',sole:'#ffffff'},gips:{body:'#f4f4f7',toe:'#e0e3ec',lace:'#e5243b',sole:'#e5243b'},leder:{body:'#22232d',toe:'#101118',lace:'#f2b632',sole:'#f2b632'},neon:{body:'#b026ff',toe:'#ff3db5',lace:'#50ff96',sole:'#50ff96'}};
const AT=[0,6,12,18,24,30].map(b=>f(b*BAR)),W=(theme,i,shoes,l,r,pl,prr,d=1.1)=>{const a=AT[i],b=i<5?AT[i+1]:DUR+1.5,o=i?.55:.3;return{theme,at:a,beat:BT,bar:BAR,shoes,obj:[...seq(-1,a+o,b-.15,l,d),...seq(1,a+o+.3,b-.15,r,d),...pr(-1,a+o+.6,b-.25,pl,d),...pr(1,a+o+.9,b-.25,prr,d)].sort((x,y)=>y.t-x.t)}};
const worlds=[
 W('see',0,SK.quack,'e_ente e_popoW e_enteB e_kueken','e_enteB e_kueken e_weiss e_ente','p_schilf p_brot p_rose','p_rose p_schilf p_enteQ'),
 W('tauch',1,SK.flosse,'e_taucher e_popo e_fisch','e_popo e_fischL e_popoW e_taucher','p_koralle p_blasen p_truhe','p_blasen p_truhe p_koralle'),
 W('klo',2,SK.puschen,'e_kloM e_fuss e_rolle','e_fussT e_kloE e_fuss','p_rolle p_poempel p_enteQ','p_poempel p_klo p_rolle'),
 W('praxis',3,SK.gips,'e_krampf e_arzt e_krampfT','e_arzt e_krampfT e_krampf','p_kreuz p_pflaster p_kruecke','p_ekg p_kruecke p_kreuz'),
 W('tuer',4,SK.leder,'e_gast e_gastB e_gastK','e_gastK e_stier e_gast','p_kordel p_schild p_tuer','p_tuer p_kordel p_schild'),
 W('club',5,SK.neon,'e_stierS e_raver e_dj e_raverW','e_raverW e_stierS e_raver e_dj','p_box p_disko p_nebel','p_disko p_box p_nebel'),
];
// rzecz jest duża w kadrze dokładnie na swoim słowie; sąsiedzi po tej samej stronie ustępują
const KEY=[[1,11.0,'e_taucher',-1],[1,13.5,'e_popo',1],[1,14.3,'e_popoW',-1],[1,15.0,'e_popo',1],[2,23.7,'e_kloM',-1],[2,24.4,'e_kloE',1],[2,26.9,'e_kloM',1],[2,27.6,'e_kloE',-1],[3,29.7,'e_krampf',1],[3,30.8,'e_krampf',-1],[3,33.0,'e_krampfT',1],[4,42.6,'e_stier',1],[4,45.9,'e_stier',-1],[5,49.3,'e_stierS',1],[5,50.3,'e_stierS',-1],[5,52.4,'e_stierS',1],[5,53.5,'e_stierS',-1]];
for(const [i,t,c,side] of KEY){const w=worlds[i];w.obj=w.obj.filter(o=>o.key||o.side!==side||Math.abs(o.t-t)>.6);w.obj.push({side,t,c,i:0,key:1})}
for(const w of worlds)w.obj.sort((a,b)=>b.t-a.t);
module.exports={thema:{song:'Alle meine Entchen HARDTECHNO (własne nagranie, melodia ludowa)',klima:'absurd: dziecięca piosenka o kaczkach jako hardtechno; staw, klozet, skurcz stopy, bramka klubu',figuren:Object.keys(require('../src/ente.js').F),requisiten:'p_schilf p_rose p_brot p_koralle p_truhe p_blasen p_klo p_rolle p_poempel p_enteQ p_pflaster p_kreuz p_kruecke p_ekg p_schild p_kordel p_tuer p_box p_disko p_nebel'.split(' '),welten:['see','tauch','klo','praxis','tuer','club']},
 title:'Tippe mit den FÜSSEN',emoji:'🦶',dur:DUR,lanes:2,notes,lyrics,words:{L:'LINKS',R:'RECHTS',B:'BEIDE'},
 combo:{[cnt(Q(0)+BT)]:cnt(Q(0)+BT)+'x QUACK!',[cnt(Q(1)+BT)]:cnt(Q(1)+BT)+'x FUSSKRAMPF!',[cnt(Q(2)+BT)]:cnt(Q(2)+BT)+'x ENTENKÖNIG!'},
 calls:['FLOSSEN AN!','PUSCHEN AN!','GIPS-SCHUHE!','AUSGEH-SCHUHE!','NEON-SCHUHE!'].map((x,i)=>({t:AT[i+1]-.05,d:1.2,x})),
 vote:{t:VOTE,top:'DU ENTSCHEIDEST!',q:'Welches Kinderlied eskaliert?',songs:[['Hänschen klein','HARDSTYLE'],['Fuchs, du hast die Gans gestohlen','PHONK'],['Backe, backe Kuchen','GANGSTA-RAP']],q2:'Und welche Schuhe?',shoes:[{n:'FLOSSEN',acc:'#16b3a8',...SK.flosse},{n:'GIPS',acc:'#e5243b',...SK.gips},{n:'NEON',acc:'#50ff96',...SK.neon}],style:{cols:['#1a78a8','#c8541a','#7a1fa8'],line:'#ffd21f',card:'#123a4a',ink:'#ffffff'},cta:'Kommentiere z. B. „B1“'},
 worlds};
