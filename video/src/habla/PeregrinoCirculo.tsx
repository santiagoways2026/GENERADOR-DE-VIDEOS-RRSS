import React from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import { c, curva } from "../enero/marca";

/**
 * Ilustración propia: un peregrino llega por el camino de noche, se para y
 * traza un círculo en el suelo con el bastón; luego se queda dentro.
 * Todo el movimiento sale de interpolate() sobre el fotograma.
 */
const ease = Easing.bezier(...curva);
const cl = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

export const PeregrinoCirculo: React.FC = () => {
  const f = useCurrentFrame();
  const { durationInFrames: d } = useVideoConfig();
  const entra = interpolate(f, [0, 8, d - 8, d], [0, 1, 1, 0], cl);
  // Camina hasta el centro (0-40), dibuja el círculo (40-100), se queda.
  const x = interpolate(f, [0, 40], [-260, 0], { ...cl, easing: ease });
  const paso = f < 40 ? Math.sin(f * 0.6) : 0;
  const circulo = interpolate(f, [40, 100], [0, 1], { ...cl, easing: Easing.inOut(Easing.quad) });
  const ang = circulo * Math.PI * 2;
  // Punta del bastón recorre la elipse del suelo mientras dibuja.
  const rx = 230, ry = 70;
  const punta = f >= 40 && f <= 100 ? { x: Math.cos(ang) * rx, y: Math.sin(ang) * ry } : { x: x + 70, y: 0 };
  const longitud = Math.PI * (3 * (rx + ry) - Math.sqrt((3 * rx + ry) * (rx + 3 * ry)));
  const niebla = 0.5 + 0.1 * Math.sin(f / 18);
  return (
    <AbsoluteFill style={{ opacity: entra, background: `linear-gradient(${c.grafito}, #3A4A2A 62%, #2E3A22)` }}>
      <svg viewBox="-540 -960 1080 1920" width="100%" height="100%">
        {/* Luna y niebla */}
        <circle cx={260} cy={-560} r={70} fill={c.brote} opacity={0.9} />
        <ellipse cx={0} cy={180} rx={760} ry={120} fill={c.niebla} opacity={niebla * 0.25} />
        {/* Camino */}
        <path d="M -120 -40 L 120 -40 L 520 960 L -520 960 Z" fill={c.sendero} opacity={0.9} />
        <path d="M 0 -40 L 0 960" stroke={c.verde} strokeWidth={6} strokeDasharray="40 50" opacity={0.35} />
        {/* Árboles */}
        {[-430, -330, 340, 450].map((tx, i) => (
          <g key={i} transform={`translate(${tx} ${-60 - (i % 2) * 40})`}>
            <rect x={-10} y={0} width={20} height={120} fill="#22301A" />
            <path d="M 0 -170 L 80 20 L -80 20 Z" fill="#2B3D1E" />
          </g>
        ))}
        <g transform="translate(0 190) scale(1.05)">
          {/* Círculo trazado en el suelo */}
          <ellipse
            cx={0} cy={0} rx={rx} ry={ry}
            fill="none" stroke={c.verde} strokeWidth={10} strokeLinecap="round"
            strokeDasharray={longitud} strokeDashoffset={longitud * (1 - circulo)}
            filter="drop-shadow(0 0 12px rgba(176,248,8,0.6))"
          />
          {/* Peregrino */}
          <g transform={`translate(${x} ${paso * -4})`}>
            {/* Piernas */}
            <line x1={-14} y1={-90} x2={-14 - paso * 16} y2={0} stroke={c.grafito} strokeWidth={18} strokeLinecap="round" />
            <line x1={14} y1={-90} x2={14 + paso * 16} y2={0} stroke={c.grafito} strokeWidth={18} strokeLinecap="round" />
            {/* Mochila */}
            <rect x={-62} y={-210} width={46} height={92} rx={14} fill={c.verdeOscuro} />
            {/* Cuerpo */}
            <rect x={-34} y={-220} width={68} height={140} rx={30} fill={c.verde} />
            {/* Concha */}
            <circle cx={10} cy={-160} r={12} fill={c.brote} />
            {/* Cabeza y sombrero */}
            <circle cx={0} cy={-262} r={34} fill="#F2D3B8" />
            <ellipse cx={0} cy={-286} rx={58} ry={14} fill={c.grafito} />
            <rect x={-28} y={-318} width={56} height={34} rx={12} fill={c.grafito} />
            {/* Brazo y bastón hasta la punta */}
            <line x1={20} y1={-190} x2={punta.x - x} y2={punta.y} stroke="#8A6A3E" strokeWidth={10} strokeLinecap="round" />
            <circle cx={20} cy={-190} r={13} fill="#F2D3B8" />
          </g>
        </g>
      </svg>
    </AbsoluteFill>
  );
};
