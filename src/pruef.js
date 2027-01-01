// Strażnik B-131: film nie renderuje się, dopóki WSZYSTKO nie jest dobrane do piosenki.
const MASKOTKI=/^(noob|huss|rabbit|potato|purple|red|green|teal|girl|zombie|demon|skel|ghost|hood)/;
module.exports=(S,name)=>{const T=S.thema,E=[];
 if(!T)throw new Error(`BLOKADA ${name}: brak "thema" (klimat piosenki, figury, rekwizyty)`);
 if(!/^(r1|r1_de|de02|de02yt|de03|de03yt)$/.test(name)&&!(T.original&&T.original.artist&&T.original.title))E.push('B-132: brak thema.original {artist,title} – tylko prawdziwa, wydana viralowa piosenka, nigdy własna muzyka');
 if(S.v2&&S.lyrics&&!S.texteErlaubt)E.push('B-134: żadnego tekstu piosenki na ekranie (lyrics) bez wyraźnej prośby użytkownika');
 if(/^en/.test(name)&&(!T.original||T.original.sprache!=='en'))E.push('B-133: angielski film = tylko angielska piosenka (thema.original.sprache:"en")');
 for(const k of['song','klima','figuren','requisiten','welten'])if(!T[k]||!T[k].length)E.push('thema.'+k+' puste');
 for(const w of S.worlds){if(!(T.welten||[]).includes(w.theme))E.push('świat spoza tematu: '+w.theme);
  for(const o of w.obj){if(o.c&&!o.block&&!o.house){if(!(T.figuren||[]).includes(o.c))E.push('figurka spoza tematu: '+o.c);if(MASKOTKI.test(o.c)&&!T.maskottchen)E.push('maskotka bez zgody: '+o.c)}if(o.prop&&!(T.requisiten||[]).includes(o.prop))E.push('rekwizyt spoza tematu: '+o.prop)}}
 if(E.length)throw new Error(`BLOKADA ${name}:\n- `+[...new Set(E)].join('\n- '))};
