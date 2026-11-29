// Lekki punkt wejścia dla kontrolnych stilli E04 (pełny Root bundluje ehre/kos z aliasem @kos, którego lokalnie brak).
import React from "react";
import { Composition, registerRoot } from "remotion";
import { StadtE04, STADT_E04_FRAMES } from "./videos/stadt/StadtE04";
const E04Root: React.FC = () => <Composition id="StadtE04" component={StadtE04} durationInFrames={STADT_E04_FRAMES} fps={60} width={1080} height={1920} />;
registerRoot(E04Root);
