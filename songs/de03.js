// DE 03: Akim4t4 – Y&Y (sag nochmal). Start = refren „bitte sag nochmal” (46,45 s piosenki); bramy otwierają się przy swoim wersie.
module.exports=make({dur:62.7,vk:30});module.exports.make=make;
function make({dur:DUR,vk}){
const O=require('../src/liebe.js'),M=require('../ref/yy.json');
const S0=46.45,BT=60/121,BAR=BT*4,K=k=>+(M.one+k*BAR-S0).toFixed(3);O.phase(((M.one-S0)%BT+BT)%BT);
const L=[...M.low].map(Number),H=[...M.high].map(Number),VOTE=K(vk);
const holds=[[5,2,BT*2.5,'R'],[11,0,BT*2.5,'L'],[16,2,BT*2.5,'R'],[21,0,BT*3.5,'L'],[26,0,BT*2.5,'R']].map(([k,b,d,l])=>({t:+(K(k)+b*BT).toFixed(3),d:+d.toFixed(3),l})).filter(h=>h.t+h.d<VOTE-.3);
const busy=t=>holds.some(h=>t>h.t-.3&&t<h.t+h.d+.3);
const notes=[];let run=0,last='R',prev=-9;
for(let i=0;i<L.length;i++){const k=M.k0+i,p=((k%16)+16)%16,bar=Math.floor(k/16),t=+(M.one+k*M.step-S0).toFixed(3);if(p%2||t<.6||t>VOTE-.35||busy(t))continue;
  const kick=L[i]>=4&&L[i]-(L[i-1]||0)>=3,snare=H[i]>=5,beat=p%4===0;
  if(!(kick||snare||(beat&&(H[i]>=1||L[i]>=2))))continue;if(t-prev<.3)continue;
  let l=snare&&!kick?'R':kick&&!snare?'L':(last==='L'?'R':'L');if(p===0&&bar%4===1)l='B';
  if(l!=='B'){run=l===last?run+1:1;if(run>2){l=l==='L'?'R':'L';run=1}last=l}
  notes.push({t,d:0,l});prev=t}
const all=[...notes,...holds].sort((a,b)=>a.t-b.t);
const seq=(side,a,b,l,d=1)=>{const Q=l.split(' '),o=[];for(let t=a,i=0;t<b;t+=d,i++)o.push({side,t,c:Q[i%Q.length],i});return o},pr=(side,a,b,l,d=1)=>{const Q=l.split(' '),o=[];for(let t=a,i=0;t<b;t+=d,i++)if(Q[i%Q.length]!=='-')o.push({side,t,prop:Q[i%Q.length],i});return o},one=(side,t,prop)=>({side,t,prop,i:0});
const SK={rot:{body:'#c01226',toe:'#7a0a18',lace:'#ffffff',sole:'#ffffff'},nacht:{body:'#26336b',toe:'#141a3c',lace:'#dfe6ff',sole:'#9db4ff'},tag:{body:'#ffb52e',toe:'#ff8a2e',lace:'#ffffff',sole:'#ffffff'},jeans:{body:'#39456b',toe:'#232b47',lace:'#ffd98a',sole:'#ffd98a'},samt:{body:'#6e0f22',toe:'#3b0712',lace:'#f2b632',sole:'#f2b632'},planet:{body:'#6a3fc0',toe:'#33207a',lace:'#8dffea',sole:'#8dffea'},beton:{body:'#8e929e',toe:'#6b6f7c',lace:'#ff2f55',sole:'#ff8fa5'},
 yy:{L:{body:'#1b1c23',toe:'#2b2d37',lace:'#ffffff',sole:'#ffffff'},R:{body:'#f1f1f4',toe:'#d4d5dc',lace:'#1b1c23',sole:'#1b1c23'}},herz:{body:'#ff8fa5',toe:'#ff5c7c',lace:'#ffffff',sole:'#ffffff'}};
const W=(theme,at,shoes,obj)=>({theme,at,beat:BT,bar:BAR,shoes,obj:obj.sort((a,b)=>b.t-a.t)}),A=K(4),B=K(9),C=K(13),D=K(19),E=K(24),F=K(28),Z=DUR+1.5;
const T=s=>+(s-S0).toFixed(3); // czas piosenki -> czas filmu
const worlds=[
 W('yinyang',0,SK.rot,[...seq(-1,.25,A-.2,'l_erW l_sieW',1.1),...seq(1,.65,A-.2,'l_sieS l_erS',1.1),...pr(-1,.85,A-.3,'y_yy y_herz y_halb',1.1),...pr(1,1.25,A-.3,'y_halb y_yy y_herz',1.1)]),
 W('tagnacht',A,{L:SK.nacht,R:SK.tag},[...seq(-1,A+.7,B,'l_nacht l_nachtF',1.15),...seq(1,A+.5,B,'l_tag l_tagM',1.15),...pr(-1,A+1.4,B,'y_mond y_halb',1.15),...pr(1,A+1.2,B,'y_sonne y_yy',1.15)]),
 W('wagen',B,SK.jeans,[...seq(-1,B+.6,C,'l_erH l_er l_erZ',1.15),...seq(1,B+.9,C,'l_rotZ l_rotK l_rotZ',1.15),...pr(-1,B+1.3,T(70.4),'laterne y_handy y_brief',1.15),...pr(1,B+1.6,T(69.8),'y_brief y_handy laterne',1.15),one(1,T(70.9),'y_haus'),one(-1,T(71.5),'y_auto')]),
 W('private',C,SK.samt,[...seq(-1,C+.6,D,'l_rotT l_kellner l_rot',1.15),...seq(1,C+.9,D,'l_erG l_geiger l_erG',1.15),...pr(-1,C+1.3,D,'y_sofa kerzen y_wein y_vorhang',1.15),...pr(1,C+1.6,D,'y_rosen y_vorhang y_wein kerzen',1.15)]),
 W('planet',D,SK.planet,[...seq(-1,D+.5,E,'l_astro l_alien',1.15),...seq(1,D+.8,E,'l_alien l_astro',1.15),one(-1,T(85),'y_erde'),...pr(-1,T(86.5),E,'y_rakete y_planet y_erde y_ufo',1.15),...pr(1,D+1.5,E,'y_erde y_ufo y_planet y_rakete',1.15)]),
 W('amor',E,SK.beton,[...seq(-1,E+.6,F,'l_amor l_rotZ l_amorW',1.15),...seq(1,E+.9,F,'l_amorW l_er l_amor',1.15),...pr(-1,E+1.3,F,'y_herz y_ziel y_beton y_pfeile',1.15),...pr(1,E+1.6,F,'y_pfeile y_ziel y_beton y_herz',1.15)]),
 W('yinyang',F,SK.rot,[...seq(-1,F+.5,Z,'l_sieW l_erW',1.1),...seq(1,F+.8,Z,'l_erS l_sieS',1.1),...pr(-1,F+1.1,Z,'y_herz y_yy y_halb',1.1),...pr(1,F+1.45,Z,'y_yy y_halb y_herz',1.1)]),
].filter(w=>w.at<VOTE-.5);
return{thema:{song:'Akim4t4 – Y&Y (sag nochmal)',klima:'toksyczna miłość, przeciwieństwa: czerń i biel, czerwień, noc',figuren:'l_sieS l_sieW l_erS l_erW l_rot l_rotT l_rotZ l_rotK l_er l_erG l_erH l_erZ l_kellner l_geiger l_amor l_amorW l_alien l_astro l_tag l_nacht l_tagM l_nachtF'.split(' '),requisiten:'y_yy y_herz y_halb y_rosen y_auto y_haus y_brief y_handy y_wein y_sofa y_vorhang y_erde y_planet y_rakete y_ufo y_beton y_pfeile y_ziel y_sonne y_mond laterne kerzen'.split(' '),welten:['yinyang','tagnacht','wagen','private','planet','amor']},
 title:'Tippe mit den FÜSSEN',emoji:'🦶',dur:DUR,lanes:2,notes:all,words:{L:'LINKS',R:'RECHTS',B:'BEIDE'},
 combo:{25:'25x VERLIEBT!',50:'50x FUSSKRAMPF?!',75:'75x SAG NOCHMAL!',90:'90x TRAUMPAAR!'},
 calls:[{t:2.3,d:1.7,x:'IHR WOLLTET BLUTROT!'},...[[A,'TAG & NACHT'],[B,'JEANS'],[C,'SAMT'],[D,'PLANETEN'],[E,'BETON'],[F,'BLUTROT']].filter(c=>c[0]<VOTE-.5).map(([t,x])=>({t:t-.05,d:1.2,x:x+'-SCHUHE!'}))],
 vote:{t:VOTE,top:'DU ENTSCHEIDEST!',q:'Welcher Song kommt als Nächstes?',songs:[['365','Sampagne'],['Verschwommen','Ski Aggu & Ericson'],['DROP LOW','Akim4t4 & RAW SEASON']],q2:'Und welche Schuhe?',shoes:[{n:'YIN & YANG',acc:'#8f93a3',...SK.yy},{n:'HERZ',acc:'#c01226',...SK.herz},{n:'PLANET',acc:'#8dffea',...SK.planet}],style:{cols:['#1b1c23','#a80f27','#4a2c94'],line:'#f4f4f7',card:'#1b1c23',ink:'#ffffff'},cta:'Kommentiere z. B. „B1“'},
 worlds}}
