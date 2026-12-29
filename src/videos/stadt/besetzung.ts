// Stała obsada silnika Folge (od E14). Nowa postać = jeden wpis tutaj, z hd: true (modele z Blendera). Bena, Omę i innych definiuje e08Shots i dalsze.
import { CAST, R6Look } from "./R6";
CAST.timo = { hd: true, skin: "#f0c39c", hat: "hair", hatColor: "#8a5a34", shirt: "#ff9d2e", pants: "#3a6ea5", shoes: "#e8402f", face: "happy", cloth: "tee", accent: "#ffffff", eye: "#3f7a4a", freckles: true } as R6Look;
CAST.justus = { hd: true, skin: "#f3cba4", hat: "sidepart", hatColor: "#d9b36a", shirt: "#1f3a8a", pants: "#1c2440", shoes: "#1a1a1a", face: "smile", cloth: "suit", accent: "#d3161f", acc: ["glasses"], eye: "#2f6fe0" } as R6Look;
CAST.krause = { ...CAST.lehrer11, hd: true, plugs: "ruck", acc: ["glasses"], hat: "cap", hatColor: "#ff4d3d", hatAccent: "#ffc021", hair: "#8a8a90" } as R6Look; // Herr Krause als Schüler, mit Ranzen
CAST.direktorin = { hd: true, skin: "#f0c8a4", hat: "bun", hatColor: "#8a8f99", shirt: "#7a2f5a", pants: "#2a2a35", shoes: "#1a1a1a", face: "angry", cloth: "blouse", accent: "#ffffff", acc: ["glasses", "pearls"], eye: "#5a4632" } as R6Look;
