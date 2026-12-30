// E15 „Mit zehn wirst du ein Meme”: świat E12 + cztery memy z oryginalnym dźwiękiem.
import React, { useEffect, useState } from "react";
import * as THREE from "three";
import { AbsoluteFill, Audio, continueRender, delayRender, staticFile, useCurrentFrame } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import { EINWOHNER } from "./Einwohner12";
import { fontsReady, montserrat } from "./fonts";
import { R6, CAST } from "./R6";
import { Fx } from "./Fx";
import { CaptionVorbild, gruppen } from "./Caption";
import { placeCam } from "./kadrAuto";
import { Act15, Hof15, Klasse12, memJetzt, SHOT15, Show15, Spec15 } from "./e15Shots";
import { Y0 } from "./Welt10";
import { Himmel11, Licht11, Strasse11 } from "./Welt11";
import { ladePbr, Umgebung } from "./Pbr11";
import { ladeModelle, Modell12 } from "./Modell12";
import { ladeMemes } from "./Memes15";
import { Panorama12, Stadt12, Tag12, Wolken12 } from "./Stadt12";
import { aktor9, mischPose, Staub9 } from "./Leben9";
import { spiele } from "./Spiel15";
import "./StadtE08"; // B-49: podmiana NaN/Inf w opaque_fragment
import TL from "../../../public/stadt/e15/cuts.json";
export const STADT_E15_FRAMES = TL.frames;
const GRUPPEN = gruppen(TL.lines.map((l) => ({ ...l, words: l.words.map((q) => ({ t: q.w, s: q.s, e: q.e })) })) as any);
// E15. In-world invitations are timed to full phrases, never over the last punchline.
const StadtMitmachen:React.FC<{f:number}> = ({f}) => {
  const cue = [
    {s:TL.meme[1].s+7,e:TL.meme[1].e-3,label:"LIKE FÜR PAPAS TANZ!",kind:"like",bg:"#ff4165", y: .135},
    {s:TL.lines.find(l=>l.key==="line")!.s,e:TL.meme[6].s,label:EINWOHNER.length+" EINWOHNER",kind:"town",bg:"#218750", y:.13},
    {s:TL.meme[16].s+6,e:TL.meme[16].s+122,label:"FOLGE FÜR TEIL 16!",kind:"follow",bg:"#1a69da",y:.128},
    {s:TL.meme[16].s+126,e:TL.lines.find(l=>l.key==="ende")!.s,label:"KOMMENTIER DEIN MEME!",sub:"UND ZIEH BEI UNS EIN!",kind:"reply",bg:"#6330b6",y:.138},
  ].find(c=>f>=c.s&&f<c.e);
  if(!cue)return null;
  const a=f-cue.s, b=cue.e-f, k=Math.min(1,(a+1)/6,b/5);
  const s=.92+.08*k+.038*Math.sin(.42*a)*Math.exp(-a*.09);
  return <div style={{position:"absolute",top:1920*cue.y,left:0,width:1080,display:"flex",justifyContent:"center",pointerEvents:"none"}}>
    <div style={{display:"flex",alignItems:"center",gap:18,backgroundColor:cue.bg,padding:"13px 27px 14px 19px",borderRadius:28,border:"7px solid #fffef1",boxShadow:"0 9px 0 #111633,0 0 0 5px #111633",color:"white",fontFamily:montserrat,fontWeight:900,fontSize:47,letterSpacing:"-1px",lineHeight:1.04,opacity:k,transform:`translateY(-50%) rotate(-1.6deg) scale(${s})`,textShadow:"0px 4px 0px #131c4266"}}>
      <svg width="66" height="66" viewBox="0 0 64 64" fill="#ffdf4a" stroke="#181932" strokeWidth="3" strokeLinejoin="round">
        {cue.kind==="like"?<path d="M32 56L9 34C-7 16 15 -2 32 15C49 -2 71 16 55 34Z"/>:
        cue.kind==="town"?<path d="M3 28L32 4L61 28H55V58H38V39H26V58H9V28Z"/>:
        cue.kind==="follow"?<path d="M23 6H41V23H58V41H41V58H23V41H6V23H23Z"/>:
        <><path d="M12 6H52Q60 6 60 14V40Q60 48 52 48H30L14 60V48H12Q4 48 4 40V14Q4 6 12 6Z"/>{[18,32,46].map(x=><circle key={x} cx={x} cy={27} r="3" fill="#181932"/>)}</>}
      </svg><div style={{textAlign:"center"}}>{cue.label}{cue.sub&&<div style={{color:"#ffea80",fontSize:42}}>{cue.sub}</div>}</div>
    </div>
  </div>;
};


// Determine safe framing over the full trajectory before playing the shot.
// Headroom protection stays active but no longer pumps the lens each time an extra moves.
const fixedLens = new Map<Spec15,number>();
function lens(S:Spec15) {
  const prior=fixedLens.get(S);if(prior!==undefined)return prior;
  const test=new THREE.PerspectiveCamera();
  let field=S.cam.fov;
  for(let i=0;i<=24;i++) {
    placeCam(test,S.cam,i/24,S.acts??[]);
    field=Math.max(field,test.fov);
  }
  fixedLens.set(S,field);
  return field;
}
const Kam: React.FC<{ S: Spec15; u: number; f: number }> = ({ S, u, f }) => { const cam = useThree((s) => s.camera) as THREE.PerspectiveCamera, gl = useThree((s) => s.gl); gl.toneMappingExposure = S.L === 0 ? 1.25 : 1.05; cam.near = 0.08; cam.far = 900; const q=S.cam.fn?.(u)??S.cam; placeCam(cam,{p:q.p,l:q.l,fov:lens(S)},u,S.acts??[]); const T = S.stoss !== undefined ? (f - S.stoss) / 60 : -1; /* memy: co 2 takty inny kąt, na każdy takt pchnięcie; okrzyki: szybki najazd */
  const M = memJetzt(f); if (M && S.ort !== undefined) { const L = new THREE.Vector3(...q.l), P = cam.position, r = P.clone().sub(L); let yaw = 0, nah = 0, rol = 0;
    if (M.b >= 0) { const n = Math.floor(M.b), v = Math.floor(n / 2) % 4, puls = Math.exp(-(M.b - n) * 4.5); yaw = [0, 0.2, -0.2, 0.08][v]; nah = [0, 0.07, 0.07, 0.12][v] + 0.045 * puls; rol = [0, 0.035, -0.035, 0][v]; }
    else if (!["wein", "knurr", "gong"].includes(M.name)) nah = (M.name === 'huss' ? 0 : 0.07) * (1 - Math.exp(-M.T * 11));
    r.applyAxisAngle(new THREE.Vector3(0, 1, 0), yaw).multiplyScalar(1 - nah); cam.position.copy(L.add(r)); cam.rotateOnWorldAxis(new THREE.Vector3(0, 1, 0), yaw); cam.rotateZ(rol); cam.updateMatrixWorld(); }
  if (T >= 0) { const k = 0.09 * Math.exp(-T * 8); cam.position.x += Math.sin(f * 1.9) * k; cam.position.y += Math.cos(f * 2.3) * k; cam.updateMatrixWorld(); } return null; };
const Spieler: React.FC<{ a: Act15; k: number; f: number; s: number; e: number }> = ({ a, k, f, s, e }) => { const base = CAST[a.c]; if (!base) throw new Error("brak postaci " + a.c); const T = (f - s) / 60, sek = (e - s) / 60, t = f / 60, q = aktor9(a, Math.min(1, T / sek), sek, t, k), g = a.spiel ? spiele(a.spiel, Math.max(0, T - (a.ab ?? 0)), k) : null;
  return <><group position={[q.p[0], q.p[1] + (g?.dy ?? 0), q.p[2] + (g?.dz ?? 0)]} rotation={[0, q.rotY, q.roll + (g?.roll ?? 0)]} scale={q.scale.map((x: number, i: number) => x * (g?.scale[i] ?? 1)) as any}><R6 look={{ ...base, ...a.look, ...(g ? { face: g.face } : {}), ...(a.face ? { face: a.face } : {}) }} t={q.uhr} pose={g ? mischPose(q.pose, g.pose) : { ...q.pose, blink: (t + k * 1.37) % 2.7 < 0.11 }}>{a.hold}</R6></group>
    {a.tag && <Tag12 p={[q.p[0], q.p[1] + 1.46 + (g?.dy ?? 0), q.p[2] + 0.05]} name={a.tag[0]} nr={a.tag[1]} t={t} s={0.62} />}<Staub9 p={q.fuss} k={q.staub} s={0.45} n={16} farbe="#e6cfae" /></>; };
export const StadtE15: React.FC<{stumm?:boolean}> = ({stumm=false}) => {
  const f = useCurrentFrame(), t = f / 60, [ok, setOk] = useState(false), [h] = useState(() => delayRender("fonty i modele", { timeoutInMilliseconds: 110000 }));
  useEffect(() => { Promise.all([fontsReady(), ladePbr(), ladeModelle(), ladeMemes()]).then(() => setOk(true)); }, []); useEffect(() => { if (ok) continueRender(h); }, [ok, h]);
  const sh = SHOT15.find((s) => f >= s.s && f < s.e) ?? SHOT15[SHOT15.length - 1], S = sh.S, L = S.L ?? 1, innen = S.ort === "zimmer" || S.ort === "klasse", u = Math.min(1, (f - sh.s) / (sh.e - sh.s)), l = S.cam.l, a0 = S.acts?.[0], foc = S.fokus ? ([S.fokus[0], S.fokus[1] + Y0, S.fokus[2]] as [number, number, number]) : a0 && S.bokeh ? ([a0.p[0], a0.p[1] + 0.9, a0.p[2]] as [number, number, number]) : null;
  return <AbsoluteFill style={{ background: "#1c7ff0" }}>
    {ok && <ThreeCanvas width={1080} height={1920} shadows gl={{ antialias: false, preserveDrawingBuffer: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 1.05 }} camera={{ fov: 50, near: 0.08, far: 900 }}>
      <Kam S={S} u={u} f={f} /><Umgebung k={innen ? 0.34 : L ? 0.4 : 0.3} />
      <group position={[0, Y0, 0]}>
        {L===0 && S.ort==="hof" && <pointLight position={[1.3,5.2,-1]} intensity={40} distance={10} color="#ffe1c1"/>}
        <Licht11 c={[l[0], 0.6, Math.max(-2.5, l[2])]} R={innen ? 5 : S.R ?? 9} L={L} innen={innen} />{!innen && <Himmel11 L={L} t={t} />}{L === 0 && !innen && <pointLight position={[0.6, 2.6, 4.2]} color="#ffe2b0" intensity={14} distance={9} />}
        {S.ort === "strasse" ? <><Strasse11 L={L} t={t} neu /><Stadt12 t={t} himmel={L === 1} /></> : S.ort === "hof" ? <Hof15 t={t} L={L} /> : S.ort === "klasse" ? <Klasse12 t={t} tafel={S.tafel} /> : S.ort === "wiese" ? <><mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.03, 0]} receiveShadow><circleGeometry args={[80, 64]} /><meshStandardMaterial color="#62bf50" roughness={0.95} /></mesh><Modell12 n="truemmer" p={[0, -0.16, -3.4]} s={[2.2, 0.8, 1.4]} /><Panorama12 t={t} kran={false} /><Wolken12 t={t} /></> : null}
        <Show15 f={f} c={[l[0], l[1], l[2]]} R={innen ? 5 : S.R ?? 7} /><React.Fragment key={sh.id}>{S.props?.((f - sh.s) / 60, t, f)}</React.Fragment>
      </group>
      <group key={sh.id}>{(S.acts ?? []).map((a, k) => a.bisFrame!==undefined && f>=a.bisFrame?null:<Spieler key={k} a={a} k={k} f={f} s={sh.s} e={sh.e} />)}</group>
      <Fx focus={foc} bokeh={foc ? S.bokeh ?? 0 : 0} aoRadius={0.8} ao={1.5} bright={-0.02} contrast={0.1} sat={0.22} vignette={0} grain={0} ca={0} bloom={0.4} bloomThr={0.88} />
    </ThreeCanvas>}
    <StadtMitmachen f={f} />
    {!TL.meme.some(m=>f>=m.s&&f<m.e)&&<CaptionVorbild g={GRUPPEN} y={S.capY ?? .708} />}
    {!stumm && <Audio src={staticFile(TL.audio)} />}
  </AbsoluteFill>; };

export const Vorschau15:React.FC=()=> <StadtE15 stumm/>;
