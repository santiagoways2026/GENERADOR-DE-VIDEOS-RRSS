import React from "react";
import { AbsoluteFill, Easing, Img, interpolate, staticFile, useCurrentFrame } from "remotion";
import { c, curva, fuente } from "./marca";

export const DURACION_CIERRE = 75;

const ease = Easing.bezier(...curva);
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

/**
 * Cierre de marca (propuesta B): fondo blanco, logo verde (archivo, nunca
 * texto), una línea verde que se dibuja y la web debajo.
 */
export const CierreMarca: React.FC<{ texto?: string }> = ({ texto = "santiagoways.com" }) => {
  const f = useCurrentFrame();
  const fondo = interpolate(f, [0, 10], [0, 1], { ...clamp, easing: ease });
  const logo = interpolate(f, [6, 22], [0, 1], { ...clamp, easing: ease });
  const linea = interpolate(f, [16, 30], [0, 1], { ...clamp, easing: ease });
  const web = interpolate(f, [22, 36], [0, 1], { ...clamp, easing: ease });
  return (
    <AbsoluteFill style={{ backgroundColor: c.blanco, opacity: fondo, alignItems: "center", justifyContent: "center", fontFamily: fuente }}>
      <div style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 34 }}>
        <Img src={staticFile("logo/santiago-ways-verde.png")} style={{ width: 640, opacity: logo, transform: `translateY(${(1 - logo) * 20}px)` }} />
        <div style={{ width: 120 * linea, height: 4, borderRadius: 2, backgroundColor: c.verde }} />
        <div style={{ color: c.grafito, fontWeight: 600, fontSize: 42, letterSpacing: 1, opacity: web, transform: `translateY(${(1 - web) * 12}px)` }}>{texto}</div>
      </div>
    </AbsoluteFill>
  );
};
