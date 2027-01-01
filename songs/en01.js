// EN 01: Doobie Scoot Canoe (angielska wersja de05, ten sam rytm i świat, historia od strony Amerykanów)
const S=require('./de05.js');require('../src/kanu.js').lang('en');
const rn=(L,w)=>({...L,w:L.w.map((x,i)=>({...x,x:w[i]}))}),US=['DOO','BIE',' SCOOT',' CA','NOE'],DE=['DU',' BIST',' GUT',' GE','NUG'];
module.exports={...S,title:'Tap with your FEET',words:{L:'LEFT',R:'RIGHT',B:'BOTH'},
 lyrics:[rn(S.lyrics[0],US),rn(S.lyrics[1],US),rn(S.lyrics[2],US),rn(S.lyrics[3],DE)],
 combo:Object.fromEntries(Object.entries(S.combo).map(([k,v],i)=>[k,k+(i?'x CANOE KING!':'x GUT GENUG!')])),
 calls:S.calls.map((c,i)=>({...c,x:['WHAT WE HEAR:','IT\'S GERMAN!','DOOBIE SCOOT CANOE!','SPACE CANOE!'][i]})),
 vote:{...S.vote,top:'YOU DECIDE!',q:'Which song is next?',songs:[['Nicole Kidman','Adéla'],['Housewife','Tate McRae'],['Babydoll','Jamie Miller']],q2:'And which shoes?',shoes:S.vote.shoes.map((o,i)=>({...o,n:['CANOE','COWBOY','SPACE'][i]})),cta:'Comment e.g. “B1”'}};
