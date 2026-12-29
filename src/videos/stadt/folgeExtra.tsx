// Jedyny kod na odcinek: NAJWYŻEJ JEDEN bohaterski rekwizyt z własnym ruchem. Użycie w folgen/<ep>.json: {"n": "extra:nazwa"}. Wszystko inne jest danymi.
import React from "react";
export const EXTRA: Record<string, React.FC<{ u: number; t: number; f: number; text?: string }>> = {};
