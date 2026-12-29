// Postprocess. Preset FX_WZOR = wygląd Roblox story (jasno, pastelowo, bez winiety/ziarna/aberracji, miękkie AO).
// Postprocess jak we wzorze: miękki bloom (glow), płytka głębia ostrości w zbliżeniach, lekka winieta.
import React, { useEffect, useMemo } from "react";
import { useThree } from "@react-three/fiber";
import { continueRender, delayRender, useCurrentFrame } from "remotion";
import * as THREE from "three";
import { EffectComposer, Bloom, DepthOfField, Vignette, SMAA, N8AO, BrightnessContrast, HueSaturation, Noise, ChromaticAberration } from "@react-three/postprocessing";
import { BlendFunction } from "postprocessing";

export const Fx: React.FC<{ focus?: [number, number, number] | null; bokeh?: number; bloom?: number; ao?: number; aoRadius?: number; bright?: number; contrast?: number; sat?: number; grain?: number; ca?: number; vignette?: number; bloomThr?: number }> = ({ focus, bokeh = 6, bloom = 0.35, ao = 2.2, aoRadius = 0.9, bright = 0, contrast = 0, sat = 0, grain = 0.06, ca = 0.0006, vignette = 0.42, bloomThr = 0.82 }) => {
  const target = useMemo(() => (focus ? new THREE.Vector3(...focus) : undefined), [focus?.[0], focus?.[1], focus?.[2]]);
  const caOff = useMemo(() => new THREE.Vector2(ca, ca), [ca]);
  // Remotion woła advance() raz na klatkę, zanim kompozytor zdąży się zainicjalizować → pusta klatka.
  // Dorenderowujemy klatkę po zamontowaniu efektów (2× rAF), dopiero potem Remotion robi zrzut.
  const frame = useCurrentFrame(); const advance = useThree((st) => st.advance), gl = useThree((st) => st.gl);
  useEffect(() => {
    const h = delayRender("fx frame"); let id = requestAnimationFrame(() => { advance(performance.now());
      // B-107: na prawdziwej karcie zrzut wyprzedzał rysowanie (pół klatki puste): readPixels czeka na kartę, 2× rAF na złożenie strony
      const c = gl.getContext(); c.readPixels(0, 0, 1, 1, c.RGBA, c.UNSIGNED_BYTE, new Uint8Array(4)); id = requestAnimationFrame(() => { id = requestAnimationFrame(() => continueRender(h)); }); }); // B-22: 1 dorender zamiast 2 (−1/3 kosztu klatki)
    return () => { cancelAnimationFrame(id); continueRender(h); };
  }, [frame, advance, gl]);
  return (
    <EffectComposer multisampling={0}>
      {ao > 0 ? <N8AO aoRadius={aoRadius} intensity={ao} distanceFalloff={1} quality="high" halfRes /* B-22: AO w pół rozdzielczości, upsampling z głębią */ /> : <></>}
      <Bloom intensity={bloom} luminanceThreshold={bloomThr} luminanceSmoothing={0.25} mipmapBlur />
      {target ? <DepthOfField target={target} focalLength={0.04} bokehScale={bokeh} height={960} /> : <></>}
      {bright || contrast ? <BrightnessContrast brightness={bright} contrast={contrast} /> : <></>}
      {sat ? <HueSaturation saturation={sat} /> : <></>}
      {ca ? <ChromaticAberration offset={caOff} radialModulation={false} modulationOffset={0} /> : <></>}
      {vignette > 0 ? <Vignette offset={0.3} darkness={vignette} /> : <></>}
      {grain ? <Noise premultiply blendFunction={BlendFunction.OVERLAY} opacity={grain} /> : <></>}
      <SMAA />
    </EffectComposer>
  );
};

/** Preset „wzór” (Roblox story, pomiar 27.11: wzór YAVG≈160–166, SATAVG≈28–37, YLOW≈103–117 — jasno, podniesione cienie). */
export const FX_WZOR = { bloom: 0.18, bloomThr: 0.92, ao: 0.9, aoRadius: 0.6, bright: 0.04, contrast: -0.06, sat: 0.18, grain: 0, ca: 0, vignette: 0 } as const;
