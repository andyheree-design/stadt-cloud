// EN 02 pod oficjalny dźwięk TikToka „oh yeah?” (60,0 s, od 0:00): plik bez muzyki, nowe stopy
global.__tt=1;const S=require('./en02.js');const hell=c=>['#ffffff','#fff1d6'].includes((c||'').toLowerCase());
for(const w of S.worlds)w.shoes={...w.shoes,toe3:hell(w.shoes.body)?w.shoes.toe:w.shoes.body};
module.exports=Object.assign(S,{fuss:'sneaker',vor:.041});
