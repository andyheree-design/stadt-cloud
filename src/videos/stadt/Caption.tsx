// Napis jak we wzorze: JEDNO słowo naraz, biały gruby sans, cienki czarny kontur, ~58% wysokości kadru, lekki „pop” na wejściu.
import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";

export type Word = { t: string; s: number; e: number; c?: string };
export const Caption: React.FC<{ words: Word[]; y?: number; size?: number; color?: string; font?: string; stroke?: number; big?: RegExp; hl?: RegExp; hlColor?: string; shadow?: string; spacing?: number; weight?: number; lower?: boolean }> = ({ weight = 900, lower = false, words, y = 0.58, size = 64, color = "#fff", font = "'Arial Black', 'Helvetica Neue', Arial, sans-serif", stroke = 5, big, hl, hlColor = "#e2fd00", shadow = "0 3px 0 rgba(0,0,0,.35)", spacing = 0.5 }) => {
  const f = useCurrentFrame();
  const w = words.find((x) => f >= x.s && f < Math.max(x.e, x.s + 6));
  if (!w) return null;
  const k = interpolate(f - w.s, [0, 3, 6], [0.82, 1.06, 1], { extrapolateRight: "clamp" });
  const raw = w.t.replace(/[„“”"]/g, ""), txt = lower ? raw.toLowerCase() : raw;
  // bardzo długie złożenia (DE, np. „neunzehnhundertachtundneunzig”) łamiemy na 2 wiersze z dywizem zamiast zmniejszać do nieczytelności
  const hd = txt.toLowerCase().indexOf("hundert"); // „neunzehnhundert-siebenundachtzig”: łam po „hundert”, nie w środku słowa
  const parts = txt.length > 18 && hd > 0 && hd + 7 < txt.length ? [txt.slice(0, hd + 7) + "-", txt.slice(hd + 7)] : txt.length > 18 ? [txt.slice(0, Math.ceil(txt.length / 2)) + "-", txt.slice(Math.ceil(txt.length / 2))] : [txt];
  const fit = Math.min(1, 15 / Math.max(1, ...parts.map((q) => q.length))); // długie złożenia (DE) mieszczą się w kadrze
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <div style={{
        position: "absolute", top: `${y * 100}%`, left: 0, right: 0, textAlign: "center", transform: `translateY(-50%) scale(${k})`,
        fontFamily: font, fontWeight: weight, fontSize: size * fit * (big && big.test(txt) ? 1.35 : 1), color: w.c ?? (hl && hl.test(raw) ? hlColor : color), letterSpacing: spacing,
        WebkitTextStroke: `${stroke}px #000`, paintOrder: "stroke fill", textShadow: shadow, lineHeight: 1.0,
      }}>{parts.map((q, i) => <div key={i}>{q}</div>)}</div>
    </AbsoluteFill>
  );
};

// ---- styl wzoru (Roblox story, pomiar klatki 0:02 wzoru 1080×1920): środek napisu y≈0.73 H, słowo „watching” ≈457 px szer.,
// wys. liter ≈85 px (font ≈112 px), kontur czarny ≈9–10 px widoczny, słowa-klucze limonkowe #e2fd00, reszta biała.
import { montserrat, nunito, poppins } from "./fonts"; // lokalne public/fonts, bez Google przy renderze
/** napisy wzoru. Domyślnie „yellow” = jak klipy 7711764636965588257 / 7712451364546252065: małe litery, geometryczny gruby krój (Poppins 800),
 *  żółty #FFE500 z czarnym konturem, środek y≈0.735 H, słowo 7–10 liter ≈ 450 px szer. „white” = poprzedni wariant (biały + limonkowe słowa-klucze). */
export const CaptionWzor: React.FC<{ words: Word[]; hl?: RegExp; variant?: "yellow" | "white" }> = ({ words, hl, variant = "yellow" }) => variant === "yellow"
  ? <Caption words={words} y={0.64} size={100} color="#FFE500" font={poppins} weight={800} lower stroke={14} hl={hl} hlColor="#FFE500" spacing={0} shadow="0 5px 0 rgba(0,0,0,.6), 0 8px 14px rgba(0,0,0,.3)" />
  : <Caption words={words} y={0.73} size={112} color="#fff" font={nunito} stroke={20} hl={hl} hlColor="#e2fd00" spacing={0} shadow="0 7px 0 rgba(0,0,0,.55), 0 10px 18px rgba(0,0,0,.35)" />;

// ───────── napisy wzoru 7719543684764634390 (życzenie użytkownika 27.12.2026, OBOWIĄZUJE od E12) ─────────
// Pomiar: wersaliki wys. 52 px (font 73), biel #ebebeb, czarny obrys 11 px, cień w prawo-dół, środek 64,6 % wysokości, 1–3 słowa naraz.
// Okrzyk (z „!”): 1,35× większy, na skos ok. 6°, raz w lewo, raz w prawo, wejście 1,14 → 1. Reszta stoi prosto.
export type Gruppe = { t: string; s: number; e: number; ruf: boolean; nr: number; /** słowa oryginalnego klipu: żółte */ gelb?: boolean };
export type Zeile = { art?: string; words: { t: string; s: number; e: number; /** ważne słowo na żółto */ g?: boolean }[] };
export const gruppen = (lines: Zeile[]): Gruppe[] => { const G: Gruppe[] = []; let rufe = 0;
  for (const l of lines) { let a: Zeile["words"] = []; const zu = () => { if (!a.length) return; const roh = a.map((w) => w.t).join(" "), ruf = /!|abstechen/i.test(roh) && l.art !== "lektor"; G.push({ t: roh.replace(/[„“”";…]|[.,:](?!\d)/g, "").trim().toUpperCase(), s: a[0].s, e: a[a.length - 1].e, ruf, nr: ruf ? rufe++ : 0, gelb: l.art === "orig" || a.some((w) => w.g) }); a = []; };
    l.words.forEach((w, i) => { const nx = l.words[i + 1], allein = a.length === 3 && w.t.length <= 4 && nx && (w.t + " " + nx.t).length > 15 && (a.map((x) => x.t).join(" ") + " " + w.t).length <= 20; /* krótkie słowo nie zostaje samo */ if (allein) { a.push(w); zu(); return; } if (a.length && (a.length >= 3 || (a.map((x) => x.t).join(" ") + " " + w.t).length > 15)) zu(); a.push(w); if (/[.,:;!?…]$/.test(w.t)) zu(); }); zu(); }
  // napis zostaje do następnego (przerwa do 1/3 s), nigdy krócej niż 12 klatek i nigdy na następnym
  return G.map((g, i) => { const n = G[i + 1]?.s ?? Infinity; return { ...g, e: Math.min(n, n - g.e < 20 ? n : Math.max(g.e + 8, g.s + 12)) }; }); };
export const CaptionVorbild: React.FC<{ g: Gruppe[]; y?: number }> = ({ g, y = 0.646 }) => { const f = useCurrentFrame(), w = g.find((x) => f >= x.s && f < x.e); if (!w) return null;
  const size = Math.min(w.ruf ? 98 : 73, 950 / (Math.max(1, w.t.length) * 0.83)), k = interpolate(f - w.s, [0, 5], [w.ruf ? 1.14 : 1.05, 1], { extrapolateRight: "clamp" });
  return <AbsoluteFill style={{ pointerEvents: "none" }}><div style={{ position: "absolute", top: `${y * 100}%`, left: 0, right: 0, textAlign: "center", whiteSpace: "nowrap", transform: `translateY(-50%) rotate(${w.ruf ? (w.nr % 2 ? -6 : 6) : 0}deg) scale(${k})`, fontFamily: montserrat, fontWeight: 900, fontSize: size, lineHeight: 1, letterSpacing: size * 0.04, color: w.gelb ? "#ffd91a" : "#ebebeb", WebkitTextStroke: `${size * 0.3}px #111`, paintOrder: "stroke fill", textShadow: `${size * 0.055}px ${size * 0.07}px 0 rgba(0,0,0,.45)` }}>{w.t}</div></AbsoluteFill>; };
