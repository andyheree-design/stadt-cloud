// node render.js still <song> <out.png> t1,t2,...  |  node render.js film <song> <audio> <out.mp4> [workers]
const {spawn}=require('child_process'),fs=require('fs'),path=require('path');
const {createCanvas}=require('@napi-rs/canvas');
const [,,mode,song,...a]=process.argv,S=require('./songs/'+song),FPS=60,{Engine}=require(S.v2?'./src/engine2.js':'./src/engine.js');require('./src/pruef.js')(S,song);
const run=(c,x)=>new Promise((ok,no)=>spawn(c,x,{stdio:['ignore','inherit','inherit']}).on('exit',k=>k?no(new Error(c+' '+k)):ok()));
(async()=>{
 if(mode==='still'){const E=new Engine(S),ts=a[1].split(',').map(Number),sc=+(a[2]||.36),n=Math.min(6,ts.length),r=Math.ceil(ts.length/n),w=Math.round(1080*sc),h=Math.round(1920*sc),o=createCanvas(w*n,h*r),g=o.getContext('2d');const t0=Date.now();ts.forEach((t,i)=>g.drawImage(E.frame(t),(i%n)*w,Math.floor(i/n)*h,w,h));console.log('ms/klatkę',(Date.now()-t0)/ts.length);fs.writeFileSync(a[0],o.toBuffer('image/png'))}
 else if(mode==='part'){const[out,f0,f1]=[a[0],+a[1],+a[2]],E=new Engine(S);const ff=spawn('ffmpeg',['-v','error','-y','-f','rawvideo','-pix_fmt','rgba','-s','1080x1920','-r',FPS,'-i','-','-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709','-threads','1',out],{stdio:['pipe','inherit','inherit']});
  const end=new Promise((ok,no)=>ff.on('exit',c=>c?no(new Error('ffmpeg '+c)):ok()));for(let f=f0;f<f1;f++){const b=E.frame(f/FPS).data();if(!ff.stdin.write(Buffer.from(b)))await new Promise(r=>ff.stdin.once('drain',r))}ff.stdin.end();await end}
 else{ // kawałki po 300 klatek: świeży proces = zwolniona pamięć; gotowe kawałki (.ok) są pomijane, błąd = ponowienie
  const[audio,out,wk=2]=a,N=Math.round(S.dur*FPS),C=300,tmp=out+'.parts';fs.mkdirSync(tmp,{recursive:true});const t0=Date.now(),J=[];
  for(let f=0,i=0;f<N;f+=C,i++)J.push({f0:f,f1:Math.min(N,f+C),p:path.join(tmp,`p${String(i).padStart(3,'0')}.mp4`)});
  const Q=J.filter(j=>!fs.existsSync(j.p+'.ok'));
  await Promise.all([...Array(+wk)].map(async()=>{let j;while(j=Q.shift())for(let v=1;;v++)try{await run(process.execPath,[__filename,'part',song,j.p,j.f0,j.f1]);fs.writeFileSync(j.p+'.ok','');console.log('kawałek',path.basename(j.p),((Date.now()-t0)/1000).toFixed(0)+'s');break}catch(e){if(v>=4)throw e;console.log('ponawiam',path.basename(j.p),v);await new Promise(r=>setTimeout(r,8000*v))}}));
  fs.writeFileSync(path.join(tmp,'l.txt'),J.map(j=>`file '${path.resolve(j.p).replace(/\\/g,'/')}'`).join('\n'));await run('ffmpeg',['-v','error','-y','-f','concat','-safe','0','-i',path.join(tmp,'l.txt'),'-i',audio,'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','256k','-ar','48000','-t',S.dur,'-movflags','+faststart',out]);console.log('gotowe',out,((Date.now()-t0)/1000).toFixed(0)+'s')}
})().catch(e=>{console.error(e);process.exit(1)});
