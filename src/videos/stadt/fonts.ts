// Fonty lokalne z public/fonts (SIL OFL, pobrane z Google Fonts, podzbiór „latin” — zawiera ä ö ü ß).
// Zero pobierania z sieci przy renderze: każdy krój ładowany przez FontFace + staticFile, render czeka (delayRender).
import { cancelRender, continueRender, delayRender, staticFile } from "remotion";

const loaded = new Map<string, string>();
const pending: Promise<unknown>[] = [];
const load = (family: string, file: string, weight: string): string => {
  const key = family + weight;
  if (loaded.has(key)) return family;
  loaded.set(key, family);
  if (typeof window === "undefined" || typeof FontFace === "undefined") return family;
  const h = delayRender("font " + family + " " + weight);
  const f = new FontFace(family, `url(${staticFile("fonts/" + file)}) format("${file.endsWith(".ttf") ? "truetype" : "woff2"}")`, { weight, style: "normal", display: "block" });
  pending.push(f.load().then(() => { document.fonts.add(f); continueRender(h); }).catch((e) => cancelRender(e)));
  return family;
};

export const poppins = load("Poppins Local", "Poppins-800.woff2", "800");
export const montserrat = load("Montserrat Local", "Montserrat-Black.ttf", "900");
export const nunito = load("Nunito Local", "Nunito-900.woff2", "900");
// alias pod starą nazwą: tekstury canvas w Locations.tsx piszą fontem 'Nunito'
load("Nunito", "Nunito-900.woff2", "700 900");
/** Fredoka zmienna 300–700 */
export const fredoka = load("Fredoka Local", "Fredoka-var.woff2", "300 700");
/** Rozwiązuje się, gdy WSZYSTKIE lokalne fonty są w document.fonts (canvas-tekstury rysować dopiero po tym). */
export const fontsReady = (): Promise<void> => Promise.all(pending).then(() => undefined);
// kroje „miniaturowe” z github.com/google/fonts (OFL/Apache) — branding profilu
export const luckiest = load("Luckiest Guy Local", "pro/LuckiestGuy-Regular.ttf", "400");
export const lilita = load("Lilita One Local", "pro/LilitaOne-Regular.ttf", "400");
export const bangers = load("Bangers Local", "pro/Bangers-Regular.ttf", "400");
export const bungee = load("Bungee Local", "pro/Bungee-Regular.ttf", "400");
