import {EhreE01V7} from "./videos/ehre/EhreE01V7";
import {EhreE01V6} from "./videos/ehre/EhreE01V6";
import {EhreE01V5} from "./videos/ehre/EhreE01V5";
import {EhrePerformanceLab} from "./videos/ehre/EhrePerformanceLab";
import React from "react";
import { Composition } from "remotion";
import { BridgeShort, BRIDGE_FRAMES } from "./videos/bridge/Bridge";
import { StadtLook, STADT_LOOK_FRAMES } from "./videos/stadt/StadtLook";
import { StadtWzorLook, STADT_WZOR_LOOK_FRAMES } from "./videos/stadt/StadtWzorLook";
import { StadtE01, STADT_E01_FRAMES } from "./videos/stadt/StadtE01";
import { StadtE01v3, STADT_E01V3_FRAMES } from "./videos/stadt/StadtE01v3";
import { StadtE02, STADT_E02_FRAMES } from "./videos/stadt/StadtE02";
import { StadtE03, STADT_E03_FRAMES } from "./videos/stadt/StadtE03";
import { StadtE04, STADT_E04_FRAMES } from "./videos/stadt/StadtE04";
import { StadtE05, STADT_E05_FRAMES } from "./videos/stadt/StadtE05";
import { StadtE06, STADT_E06_FRAMES } from "./videos/stadt/StadtE06";
import { StadtE08, STADT_E08_FRAMES } from "./videos/stadt/StadtE08";
import { StadtE09, STADT_E09_FRAMES } from "./videos/stadt/StadtE09";
import { StadtE10, STADT_E10_FRAMES } from "./videos/stadt/StadtE10";
import { StadtE11, STADT_E11_FRAMES } from "./videos/stadt/StadtE11";
import { StadtE12, STADT_E12_FRAMES } from "./videos/stadt/StadtE12";
import { Folge } from "./videos/stadt/Folge";
import { FOLGEN } from "./videos/stadt/folgen";
import { StadtE13, STADT_E13_FRAMES } from "./videos/stadt/StadtE13";
import { StadtE07, STADT_E07_FRAMES } from "./videos/stadt/StadtE07";
import { StadtAvatar } from "./videos/stadt/Avatar";
import { MODELLE } from "./videos/stadt/Modelle";
import { RIESE_PROBE } from "./videos/stadt/Riese13";
import { VERGLEICH } from "./videos/stadt/Vergleich12";
import { StadtBanner } from "./videos/stadt/Banner";
import { KanalAvatarStrauss, KanalAvatarBen, KanalBanner, KanalCoverE08 } from "./videos/stadt/Kanal";
import { KosLook, KOS_LOOK_FRAMES } from "./videos/kos/KosLook";
import { KosE04, KOS_E04_FRAMES } from "./videos/kos/KosE04";
import { EhreLook, EHRE_LOOK_FRAMES } from "./videos/ehre/EhreLook";
import { EhreE01, EHRE_E01_FRAMES } from "./videos/ehre/EhreE01";

import {EhreE01Series, EHRE_SERIES_FRAMES} from "./videos/ehre/EhreE01Series";

export const RemotionRoot: React.FC = () => (
  <>
    <Composition id="EhreE01V7" component={EhreE01V7} durationInFrames={1185} fps={30} width={1080} height={1920} />
    <Composition id="EhreE01V6" component={EhreE01V6} durationInFrames={1140} fps={30} width={1080} height={1920} />
    <Composition id="EhreE01V5" component={EhreE01V5} durationInFrames={1188} fps={30} width={1080} height={1920} />
    <Composition id="EhrePerformanceLab" component={EhrePerformanceLab} durationInFrames={360} fps={30} width={1080} height={1920} />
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
      <Composition id="StadtE11" component={StadtE11} durationInFrames={STADT_E11_FRAMES} fps={60} width={1080} height={1920} />
    {Object.entries(FOLGEN).map(([ep, TL]) => <Composition key={ep} id={"Stadt" + ep[0].toUpperCase() + ep.slice(1)} component={Folge as any} defaultProps={{ TL }} durationInFrames={TL.frames} fps={60} width={1080} height={1920} />)}
      <Composition id="StadtE13" component={StadtE13} durationInFrames={STADT_E13_FRAMES} fps={60} width={1080} height={1920} />
      <Composition id="StadtE12" component={StadtE12} durationInFrames={STADT_E12_FRAMES} fps={60} width={1080} height={1920} />
    {MODELLE.map((c, i) => <Composition key={i} id={"Modelle" + (i + 1)} component={c} durationInFrames={1} fps={60} width={1080} height={1920} />)}
    {RIESE_PROBE.map((c, i) => <Composition key={i} id={"Riese" + (i + 1)} component={c} durationInFrames={1} fps={60} width={1080} height={1920} />)}
      {VERGLEICH.map((c, i) => <Composition key={i} id={"Vergleich" + (i + 1)} component={c} durationInFrames={1} fps={60} width={1080} height={1920} />)}
    <Composition id="StadtAvatar" component={StadtAvatar} durationInFrames={1} fps={60} width={1080} height={1080} />
    <Composition id="StadtBanner" component={StadtBanner} durationInFrames={1} fps={60} width={2560} height={1440} />
    <Composition id="KanalAvatarStrauss" component={KanalAvatarStrauss} durationInFrames={1} fps={60} width={1080} height={1080} />
    <Composition id="KanalAvatarBen" component={KanalAvatarBen} durationInFrames={1} fps={60} width={1080} height={1080} />
    <Composition id="KanalBanner" component={KanalBanner} durationInFrames={1} fps={60} width={2560} height={1440} />
    <Composition id="KanalCoverE08" component={KanalCoverE08} durationInFrames={1} fps={60} width={1080} height={1920} />
    <Composition id="BridgeShort" component={BridgeShort} durationInFrames={BRIDGE_FRAMES} fps={30} width={1080} height={1920} />
    <Composition id="KosLook" component={KosLook} durationInFrames={KOS_LOOK_FRAMES} fps={30} width={1080} height={1920} />
      <Composition id="KosE04" component={KosE04} durationInFrames={KOS_E04_FRAMES} fps={30} width={1080} height={1920} />
    <Composition id="EhreLook" component={EhreLook} durationInFrames={EHRE_LOOK_FRAMES} fps={30} width={1080} height={1920} />
    <Composition id="EhreE01" component={EhreE01} durationInFrames={EHRE_E01_FRAMES} fps={30} width={1080} height={1920} />
    <Composition id="EhreE01Series" component={EhreE01Series} durationInFrames={EHRE_SERIES_FRAMES} fps={30} width={1080} height={1920} />
  </>
);
