import {Vorschau15, STADT_E15_FRAMES} from "../src/videos/stadt/StadtE15";
// AUTOGENEROWANE przez tools/sync.sh — nie edytuj ręcznie.
import React from "react";
import { Composition } from "remotion";
import { StadtLook, STADT_LOOK_FRAMES } from "../src/videos/stadt/StadtLook";
import { StadtWzorLook, STADT_WZOR_LOOK_FRAMES } from "../src/videos/stadt/StadtWzorLook";
import { StadtE01, STADT_E01_FRAMES } from "../src/videos/stadt/StadtE01";
import { StadtE01v3, STADT_E01V3_FRAMES } from "../src/videos/stadt/StadtE01v3";
import { StadtE02, STADT_E02_FRAMES } from "../src/videos/stadt/StadtE02";
import { StadtE03, STADT_E03_FRAMES } from "../src/videos/stadt/StadtE03";
import { StadtE04, STADT_E04_FRAMES } from "../src/videos/stadt/StadtE04";
import { StadtE05, STADT_E05_FRAMES } from "../src/videos/stadt/StadtE05";
import { StadtE06, STADT_E06_FRAMES } from "../src/videos/stadt/StadtE06";
import { StadtE08, STADT_E08_FRAMES } from "../src/videos/stadt/StadtE08";
import { StadtE09, STADT_E09_FRAMES } from "../src/videos/stadt/StadtE09";
import { StadtE10, STADT_E10_FRAMES } from "../src/videos/stadt/StadtE10";
import { StadtE11, STADT_E11_FRAMES } from "../src/videos/stadt/StadtE11";
import { StadtE12, STADT_E12_FRAMES } from "../src/videos/stadt/StadtE12";
import { Folge } from "../src/videos/stadt/Folge";
import { FOLGEN } from "../src/videos/stadt/folgen";
import { StadtE13, STADT_E13_FRAMES } from "../src/videos/stadt/StadtE13";
import { MODELLE } from "../src/videos/stadt/Modelle";
import { RIESE_PROBE } from "../src/videos/stadt/Riese13";
import { Held14Probe, HELD14_PROBE_FRAMES } from "../src/videos/stadt/Held14Probe";
import { Live3Probe, LIVE3_FRAMES, LIVE3_FILM, LIVE3_KLIPS, LIVE3_MEMES } from "../src/videos/stadt/Live3Probe";
import { StadtE14, STADT_E14_FRAMES } from "../src/videos/stadt/StadtE14";
import { Ben14Probe, BEN14 } from "../src/videos/stadt/Ben14Probe";
import { Spiel15Probe } from "../src/videos/stadt/Spiel15Probe";
import { Ort14Probe, KADRY14 } from "../src/videos/stadt/Ort14";
import { Tiere14Probe, TIERE14 } from "../src/videos/stadt/Tiere14";
import { Taube14Probe, TAUBE14 } from "../src/videos/stadt/Taube14";
import { Leute14Probe } from "../src/videos/stadt/Leute14";
import { Mensch14Probe, MENSCH14 } from "../src/videos/stadt/Mensch14";
import { BenNeu14Probe, BEN_NEU_FRAMES } from "../src/videos/stadt/BenNeu14";
import { Fall14Probe } from "../src/videos/stadt/Fall14";
import { Auftakt14Probe } from "../src/videos/stadt/Auftakt14";
import { VERGLEICH } from "../src/videos/stadt/Vergleich12";
import { StadtE07, STADT_E07_FRAMES } from "../src/videos/stadt/StadtE07";
import { StadtAvatar } from "../src/videos/stadt/Avatar";
import { StadtBanner } from "../src/videos/stadt/Banner";
import { KanalAvatarStrauss, KanalAvatarBen, KanalBanner, KanalCoverE08 } from "../src/videos/stadt/Kanal";

export const RemotionRoot: React.FC = () => (
  <>
    <Composition id="StadtLook" component={StadtLook} durationInFrames={STADT_LOOK_FRAMES} fps={60} width={1080} height={1920} />
    <Composition id="StadtWzorLook" component={StadtWzorLook} durationInFrames={STADT_WZOR_LOOK_FRAMES} fps={60} width={1080} height={1920} />
    <Composition id="StadtE01" component={StadtE01} durationInFrames={STADT_E01_FRAMES} fps={60} width={1080} height={1920} />
    <Composition id="StadtE01v3" component={StadtE01v3} durationInFrames={STADT_E01V3_FRAMES} fps={60} width={1080} height={1920} />
    <Composition id="StadtE02" component={StadtE02} durationInFrames={STADT_E02_FRAMES} fps={60} width={1080} height={1920} />
    <Composition id="StadtE03" component={StadtE03} durationInFrames={STADT_E03_FRAMES} fps={60} width={1080} height={1920} />
    <Composition id="StadtE04" component={StadtE04} durationInFrames={STADT_E04_FRAMES} fps={60} width={1080} height={1920} />
    <Composition id="StadtE05" component={StadtE05} durationInFrames={STADT_E05_FRAMES} fps={60} width={1080} height={1920} />
    <Composition id="StadtE06" component={StadtE06} durationInFrames={STADT_E06_FRAMES} fps={60} width={1080} height={1920} />
    <Composition id="StadtE07" component={StadtE07} durationInFrames={STADT_E07_FRAMES} fps={60} width={1080} height={1920} />
    <Composition id="StadtE08" component={StadtE08} durationInFrames={STADT_E08_FRAMES} fps={60} width={1080} height={1920} />
    <Composition id="StadtE09" component={StadtE09} durationInFrames={STADT_E09_FRAMES} fps={60} width={1080} height={1920} />
    <Composition id="StadtE10" component={StadtE10} durationInFrames={STADT_E10_FRAMES} fps={60} width={1080} height={1920} />
      {MODELLE.map((c, i) => <Composition key={i} id={"Modelle" + (i + 1)} component={c} durationInFrames={1} fps={60} width={1080} height={1920} />)}
      {RIESE_PROBE.map((c, i) => <Composition key={i} id={"Riese" + (i + 1)} component={c} durationInFrames={1} fps={60} width={1080} height={1920} />)}
      {VERGLEICH.map((c, i) => <Composition key={i} id={"Vergleich" + (i + 1)} component={c} durationInFrames={1} fps={60} width={1080} height={1920} />)}
    <Composition id="Held14Probe" component={Held14Probe} durationInFrames={HELD14_PROBE_FRAMES} fps={60} width={1080} height={1920} />
    <Composition id="E15Film" component={Vorschau15} durationInFrames={STADT_E15_FRAMES} fps={60} width={1080} height={1920} />
    <Composition id="Live3Probe" component={Live3Probe} durationInFrames={LIVE3_FRAMES} fps={60} width={1080} height={1920} />
    <Composition id="Live3Film" component={Live3Probe} durationInFrames={LIVE3_FILM} fps={30} width={1080} height={1920} />
    <Composition id="Live3Klips" component={Live3Probe} defaultProps={{ leer: true }} durationInFrames={LIVE3_KLIPS} fps={30} width={1080} height={1920} />
    <Composition id="Live3Memes" component={Live3Probe} defaultProps={{ leer: true, ab: LIVE3_KLIPS }} durationInFrames={LIVE3_MEMES} fps={30} width={1080} height={1920} />
    <Composition id="E15Vorschau" component={Vorschau15} durationInFrames={665} fps={60} width={1080} height={1920} />
    <Composition id="E14Vorschau" component={StadtE14} durationInFrames={659} fps={60} width={1080} height={1920} />
    <Composition id="StadtE14" component={StadtE14} durationInFrames={STADT_E14_FRAMES} fps={60} width={1080} height={1920} />
    <Composition id="Ben14Probe" component={Ben14Probe} durationInFrames={BEN14.length} fps={60} width={1080} height={1920} />
    <Composition id="Spiel15Probe" component={Spiel15Probe} durationInFrames={10} fps={60} width={1080} height={1920} />
    <Composition id="Ort14Probe" component={Ort14Probe} durationInFrames={KADRY14.length} fps={60} width={1080} height={1920} />
    <Composition id="Tiere14Probe" component={Tiere14Probe} durationInFrames={TIERE14.length} fps={60} width={1080} height={1920} />
    <Composition id="Taube14Probe" component={Taube14Probe} durationInFrames={TAUBE14.length} fps={60} width={1080} height={1920} />
    <Composition id="Leute14Probe" component={Leute14Probe} durationInFrames={240} fps={60} width={1080} height={1920} />
    <Composition id="Auftakt14Probe" component={Auftakt14Probe} durationInFrames={190} fps={60} width={1080} height={1920} />
    <Composition id="Mensch14Probe" component={Mensch14Probe} durationInFrames={MENSCH14.length} fps={60} width={1080} height={1920} />
    <Composition id="BenNeu14Probe" component={BenNeu14Probe} durationInFrames={BEN_NEU_FRAMES} fps={60} width={1080} height={1920} />
    <Composition id="Fall14Probe" component={Fall14Probe} durationInFrames={360} fps={60} width={1080} height={1920} />
    <Composition id="StadtE11" component={StadtE11} durationInFrames={STADT_E11_FRAMES} fps={60} width={1080} height={1920} />
    {Object.entries(FOLGEN).map(([ep, TL]) => <Composition key={ep} id={"Stadt" + ep[0].toUpperCase() + ep.slice(1)} component={Folge as any} defaultProps={{ TL }} durationInFrames={TL.frames} fps={60} width={1080} height={1920} />)}
    <Composition id="StadtE13" component={StadtE13} durationInFrames={STADT_E13_FRAMES} fps={60} width={1080} height={1920} />
    <Composition id="StadtE12" component={StadtE12} durationInFrames={STADT_E12_FRAMES} fps={60} width={1080} height={1920} />
    <Composition id="StadtAvatar" component={StadtAvatar} durationInFrames={1} fps={60} width={1080} height={1080} />
    <Composition id="StadtBanner" component={StadtBanner} durationInFrames={1} fps={60} width={2560} height={1440} />
    <Composition id="KanalAvatarStrauss" component={KanalAvatarStrauss} durationInFrames={1} fps={60} width={1080} height={1080} />
    <Composition id="KanalAvatarBen" component={KanalAvatarBen} durationInFrames={1} fps={60} width={1080} height={1080} />
    <Composition id="KanalBanner" component={KanalBanner} durationInFrames={1} fps={60} width={2560} height={1440} />
    <Composition id="KanalCoverE08" component={KanalCoverE08} durationInFrames={1} fps={60} width={1080} height={1920} />
  </>
);
