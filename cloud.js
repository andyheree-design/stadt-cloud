// node cloud.js <song> <i> <n>: część i z n filmu (kawałki po 300 klatek, 4 procesy) -> teile/<song>_<klatka>.mp4
const {spawn}=require('child_process'),fs=require('fs');const [,,song,i,n]=process.argv,S=require('./songs/'+song),N=Math.round(S.dur*60),C=300,A=[];
for(let f=0;f<N;f+=C)A.push(f);const k=A.filter((_,j)=>j%+n===+i);fs.mkdirSync('teile',{recursive:true});
const run=f=>new Promise((ok,no)=>spawn(process.execPath,['render.js','part',song,`teile/${song}_${String(f).padStart(5,'0')}.mp4`,f,Math.min(N,f+C)],{stdio:'inherit'}).on('exit',c=>c?no(new Error('kod '+c)):ok()));
Promise.all([1,2,3,4].map(async()=>{let f;while((f=k.shift())!==undefined){try{await run(f)}catch{await run(f)}console.log('ok',song,f)}})).catch(e=>{console.error(e);process.exit(1)});
