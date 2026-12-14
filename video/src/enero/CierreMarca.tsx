import React from "react";
import { AbsoluteFill, Easing, Img, interpolate, staticFile, useCurrentFrame } from "remotion";
import { c, curva, fuente } from "./marca";

export const DURACION_CIERRE = 75;

const ease = Easing.bezier(...curva);
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

/** Cierre de marca: fondo olivo, logo blanco (archivo, nunca texto) y «Follow us!». */
export const CierreMarca: React.FC<{ texto?: string }> = ({ texto = "Follow us!" }) => {
  const f = useCurrentFrame();
  const fondo = interpolate(f, [0, 10], [0, 1], { ...clamp, easing: ease });
  const logo = interpolate(f, [6, 22], [0, 1], { ...clamp, easing: ease });
  const frase = interpolate(f, [18, 34], [0, 1], { ...clamp, easing: ease });
  return (
    <AbsoluteFill style={{ backgroundColor: c.verde, opacity: fondo, alignItems: "center", justifyContent: "center" }}>
      <div style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 70, marginTop: -80 }}>
        <Img
          src={staticFile("logo/santiago-ways-blanco.png")}
          style={{ width: 640, opacity: logo, transform: `translateY(${(1 - logo) * 24}px)` }}
        />
        <div
          style={{
            fontFamily: fuente,
            fontWeight: 900,
            fontSize: 92,
            color: c.blanco,
            letterSpacing: "-0.01em",
            opacity: frase,
            transform: `translateY(${(1 - frase) * 24}px)`,
          }}
        >
          {texto}
        </div>
      </div>
    </AbsoluteFill>
  );
};
