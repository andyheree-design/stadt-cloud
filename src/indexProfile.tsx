import React from "react";
import { Composition, registerRoot } from "remotion";
import { StadtAvatarV2, StadtBannerV2 } from "./videos/stadt/ProfileV2";
import { StadtAvatarV3, StadtBannerV3 } from "./videos/stadt/ProfileV3";
const P: React.FC = () => <>
  <Composition id="StadtAvatarV2" component={StadtAvatarV2} durationInFrames={1} fps={60} width={1080} height={1080} />
  <Composition id="StadtBannerV2" component={StadtBannerV2} durationInFrames={1} fps={60} width={2560} height={1440} />
  <Composition id="StadtAvatarV3" component={StadtAvatarV3} durationInFrames={1} fps={60} width={1080} height={1080} />
  <Composition id="StadtBannerV3" component={StadtBannerV3} durationInFrames={1} fps={60} width={2560} height={1440} />
</>;
registerRoot(P);
