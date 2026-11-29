import React from "react";
import { Composition, registerRoot } from "remotion";
import { StadtAvatarV2, StadtBannerV2 } from "./videos/stadt/ProfileV2";
import { StadtAvatarV3, StadtBannerV3 } from "./videos/stadt/ProfileV3";
import { StadtBannerPop, StadtAvatarPop, StadtBannerNeon, StadtAvatarNeon, StadtBannerComic, StadtAvatarComic } from "./videos/stadt/ProfileV4";
const P: React.FC = () => <>
  <Composition id="StadtAvatarV2" component={StadtAvatarV2} durationInFrames={1} fps={60} width={1080} height={1080} />
  <Composition id="StadtBannerV2" component={StadtBannerV2} durationInFrames={1} fps={60} width={2560} height={1440} />
  <Composition id="StadtAvatarV3" component={StadtAvatarV3} durationInFrames={1} fps={60} width={1080} height={1080} />
  <Composition id="StadtBannerV3" component={StadtBannerV3} durationInFrames={1} fps={60} width={2560} height={1440} />
  <Composition id="StadtBannerPop" component={StadtBannerPop} durationInFrames={1} fps={60} width={2560} height={1440} />
  <Composition id="StadtAvatarPop" component={StadtAvatarPop} durationInFrames={1} fps={60} width={1080} height={1080} />
  <Composition id="StadtBannerNeon" component={StadtBannerNeon} durationInFrames={1} fps={60} width={2560} height={1440} />
  <Composition id="StadtAvatarNeon" component={StadtAvatarNeon} durationInFrames={1} fps={60} width={1080} height={1080} />
  <Composition id="StadtBannerComic" component={StadtBannerComic} durationInFrames={1} fps={60} width={2560} height={1440} />
  <Composition id="StadtAvatarComic" component={StadtAvatarComic} durationInFrames={1} fps={60} width={1080} height={1080} />
</>;
registerRoot(P);
