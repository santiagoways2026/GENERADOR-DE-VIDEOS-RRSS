import React from "react";
import {
  AbsoluteFill,
  Easing,
  Img,
  interpolate,
  Sequence,
  staticFile,
  useCurrentFrame,
} from "remotion";
import { Audio } from "@remotion/media";
import { c, curva, fuente } from "../enero/marca";

/**
 * Cierre de los shorts del webinar: el último fotograma congelado y
 * difuminado, cartela «Watch the full webinar on our YouTube», la miniatura
 * del webinar con el botón de play y un cursor que entra y hace clic.
 */
export const DURACION_CIERRE = 120; // 4 s

const ease = Easing.bezier(...curva);
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

/** Botón de reproducir rojo, como el de un vídeo de YouTube. */
const Play: React.FC<{ escala: number }> = ({ escala }) => (
  <div
    style={{
      position: "absolute",
      left: "50%",
      top: "50%",
      width: 150,
      height: 104,
      marginLeft: -75,
      marginTop: -52,
      borderRadius: 28,
      backgroundColor: "#FF0000",
      transform: `scale(${escala})`,
      display: "flex",
      alignItems: "center",
      justifyContent: "center",
      boxShadow: "0 6px 20px rgba(0,0,0,0.35)",
    }}
  >
    <div
      style={{
        width: 0,
        height: 0,
        borderTop: "22px solid transparent",
        borderBottom: "22px solid transparent",
        borderLeft: "38px solid white",
        marginLeft: 8,
      }}
    />
  </div>
);

/** Flecha de ratón dibujada en SVG. */
const Cursor: React.FC<{ x: number; y: number; pulsa: number }> = ({
  x,
  y,
  pulsa,
}) => (
  <svg
    width={84}
    height={84}
    viewBox="0 0 24 24"
    style={{
      position: "absolute",
      left: x,
      top: y,
      transform: `scale(${1 - 0.18 * pulsa})`,
      transformOrigin: "10% 10%",
      filter: "drop-shadow(0 4px 8px rgba(0,0,0,0.45))",
    }}
  >
    <path
      d="M3 2 L3 20 L8 15.5 L11.5 22.5 L14.5 21 L11 14 L18 14 Z"
      fill="white"
      stroke="#2E2E2D"
      strokeWidth={1.4}
      strokeLinejoin="round"
    />
  </svg>
);

export const Cierre: React.FC<{ fondo: string; miniatura: string }> = ({
  fondo,
  miniatura,
}) => {
  const f = useCurrentFrame();
  const entra = interpolate(f, [0, 12], [0, 1], { ...clamp, easing: ease });
  const mini = interpolate(f, [10, 24], [0, 1], { ...clamp, easing: ease });
  // El cursor entra desde abajo a la derecha y llega al play en el fotograma 58.
  const llega = interpolate(f, [30, 58], [0, 1], {
    ...clamp,
    easing: Easing.bezier(0.3, 0, 0.2, 1),
  });
  const cx = interpolate(llega, [0, 1], [900, 525]);
  const cy = interpolate(llega, [0, 1], [1500, 980]);
  const pulsa = interpolate(f, [60, 64, 70], [0, 1, 0], clamp);
  const onda = interpolate(f, [62, 82], [0, 1], clamp);
  const play = 1 + 0.12 * interpolate(f, [62, 68, 76], [0, 1, 0], clamp);
  return (
    <AbsoluteFill style={{ fontFamily: fuente }}>
      {/* Pausa difuminada: último fotograma congelado. */}
      <AbsoluteFill
        style={{
          filter: `blur(${18 * entra}px) brightness(${1 - 0.35 * entra})`,
          transform: "scale(1.06)",
        }}
      >
        <Img
          src={staticFile(fondo)}
          style={{ width: "100%", height: "100%", objectFit: "cover" }}
        />
      </AbsoluteFill>
      <div
        style={{
          position: "absolute",
          top: 300,
          left: 90,
          right: 150,
          backgroundColor: c.verde,
          borderRadius: 22,
          padding: "28px 34px 32px",
          color: c.blanco,
          fontWeight: 800,
          fontSize: 64,
          lineHeight: 1.18,
          textAlign: "center",
          opacity: entra,
          transform: `translateY(${(1 - entra) * 24}px)`,
          boxShadow: "0 10px 30px rgba(46,46,45,0.3)",
        }}
      >
        Watch the full webinar on our YouTube
      </div>
      {/* Captura de la tarjeta del webinar en YouTube (miniatura, título y canal). */}
      <div
        style={{
          position: "absolute",
          top: 720,
          left: 96,
          width: 840,
          height: 572,
          borderRadius: 26,
          overflow: "hidden",
          backgroundColor: c.blanco,
          boxShadow: "0 14px 40px rgba(0,0,0,0.45)",
          opacity: mini,
          transform: `scale(${0.9 + 0.1 * mini})`,
        }}
      >
        <Img
          src={staticFile(miniatura)}
          style={{ width: "100%", height: "100%", objectFit: "contain" }}
        />
        <div
          style={{
            position: "absolute",
            left: 0,
            top: 0,
            width: "100%",
            height: "86%",
          }}
        >
          <Play escala={play} />
        </div>
      </div>
      {onda > 0 && onda < 1 ? (
        <div
          style={{
            position: "absolute",
            left: 516 - 90 * onda,
            top: 966 - 90 * onda,
            width: 180 * onda,
            height: 180 * onda,
            borderRadius: "50%",
            border: `6px solid rgba(255,255,255,${1 - onda})`,
          }}
        />
      ) : null}
      {f >= 30 ? <Cursor x={cx} y={cy} pulsa={pulsa} /> : null}
      <Sequence from={61} durationInFrames={10}>
        <Audio src={staticFile("webinar/sfx/click.wav")} volume={0.7} />
      </Sequence>
    </AbsoluteFill>
  );
};
