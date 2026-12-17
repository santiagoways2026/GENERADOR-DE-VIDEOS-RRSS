import React from "react";
import { AbsoluteFill, Composition, Img, OffthreadVideo, staticFile } from "remotion";
import "../fuentes";
import { c, fuente } from "../enero/marca";

/** Propuestas de titular y cierre para elegir (fotogramas fijos). */
const bosque = "#184834";
const fondoVideo = (src: string, desenfoque = 0) => (
  <OffthreadVideo src={staticFile(src)} muted style={{ width: "100%", height: "100%", objectFit: "cover", filter: desenfoque ? `blur(${desenfoque}px)` : undefined }} />
);

const TitularA: React.FC = () => (
  <>
    <AbsoluteFill style={{ background: "linear-gradient(rgba(46,46,45,0.75), rgba(46,46,45,0) 42%)" }} />
    <div style={{ position: "absolute", top: 230, left: 72, right: 72, fontFamily: fuente }}>
      <div style={{ display: "inline-block", backgroundColor: c.verde, color: c.blanco, fontWeight: 800, fontSize: 30, letterSpacing: 3, padding: "8px 18px", borderRadius: 8 }}>AÑO SANTO 2027</div>
      <div style={{ marginTop: 22, color: c.blanco, fontWeight: 900, fontSize: 84, lineHeight: 1.08, textShadow: "0 4px 18px rgba(0,0,0,0.35)" }}>
        La mejor época<br />para hacer<br />
        <span style={{ backgroundImage: `linear-gradient(transparent 58%, ${c.verde} 58%, ${c.verde} 92%, transparent 92%)` }}>el Camino</span>
      </div>
    </div>
  </>
);

const TitularB: React.FC = () => (
  <div style={{ position: "absolute", top: 250, left: 72, fontFamily: fuente }}>
    <div style={{ display: "inline-block", backgroundColor: c.blanco, color: bosque, fontWeight: 800, fontSize: 66, padding: "16px 28px", borderRadius: "6px 6px 0 0" }}>La mejor época</div>
    <br />
    <div style={{ display: "inline-block", backgroundColor: c.verde, color: c.blanco, fontWeight: 900, fontSize: 48, letterSpacing: 1, padding: "14px 28px", borderRadius: "0 6px 6px 6px", textTransform: "uppercase" }}>para hacer el Camino</div>
  </div>
);

const TitularC: React.FC = () => (
  <div style={{ position: "absolute", top: 240, left: 0, right: 0, display: "flex", justifyContent: "center", fontFamily: fuente }}>
    <div style={{ transform: "rotate(-3deg)", backgroundColor: c.blanco, borderRadius: 28, padding: "28px 40px 34px", display: "flex", alignItems: "center", gap: 26, boxShadow: "0 18px 40px rgba(46,46,45,0.3)" }}>
      <Img src={staticFile("logo/isotipo-verde.png")} style={{ width: 96 }} />
      <div style={{ color: c.grafito, fontWeight: 800, fontSize: 56, lineHeight: 1.15 }}>
        La mejor época para<br />hacer <span style={{ color: c.verde }}>el Camino</span>
        <svg width="100%" height="18" viewBox="0 0 300 18" preserveAspectRatio="none" style={{ display: "block" }}>
          <path d="M150 12 Q 225 2 298 9" stroke={c.verde} strokeWidth={6} fill="none" strokeLinecap="round" />
        </svg>
      </div>
    </div>
  </div>
);

const CierreA: React.FC = () => (
  <>
    <AbsoluteFill style={{ background: `linear-gradient(rgba(122,166,6,0.15), rgba(98,138,4,0.92) 70%)` }} />
    <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", fontFamily: fuente, gap: 30, top: 200 }}>
      <Img src={staticFile("logo/santiago-ways-blanco.png")} style={{ width: 560 }} />
      <div style={{ width: 120, height: 4, borderRadius: 2, backgroundColor: c.blanco, opacity: 0.8 }} />
      <div style={{ color: c.blanco, fontWeight: 600, fontSize: 46 }}>Nos vemos en el Camino</div>
    </AbsoluteFill>
  </>
);

const CierreB: React.FC = () => (
  <AbsoluteFill style={{ backgroundColor: c.blanco, alignItems: "center", justifyContent: "center", fontFamily: fuente, gap: 34 }}>
    <Img src={staticFile("logo/santiago-ways-verde.png")} style={{ width: 640 }} />
    <div style={{ width: 120, height: 4, borderRadius: 2, backgroundColor: c.verde }} />
    <div style={{ color: c.grafito, fontWeight: 600, fontSize: 42, letterSpacing: 1 }}>santiagoways.com</div>
  </AbsoluteFill>
);

const CierreC: React.FC = () => (
  <AbsoluteFill style={{ backgroundColor: c.verde, alignItems: "center", justifyContent: "center", fontFamily: fuente }}>
    <div style={{ color: c.blanco, fontWeight: 900, fontSize: 130, lineHeight: 1 }}>¡Buen</div>
    <div style={{ color: c.blanco, fontWeight: 900, fontSize: 130, lineHeight: 1.05 }}>Camino!</div>
    <Img src={staticFile("logo/santiago-ways-blanco.png")} style={{ width: 380, marginTop: 70, opacity: 0.95 }} />
  </AbsoluteFill>
);

const VARIANTES: Record<string, { fondo: string; desenfoque?: number; C: React.FC }> = {
  "titular-a": { fondo: "habla/mejor-epoca.mov", C: TitularA },
  "titular-b": { fondo: "habla/mejor-epoca.mov", C: TitularB },
  "titular-c": { fondo: "habla/mejor-epoca.mov", C: TitularC },
  "cierre-a": { fondo: "enero/clips/vertical-v190.mp4", desenfoque: 6, C: CierreA },
  "cierre-b": { fondo: "", C: CierreB },
  "cierre-c": { fondo: "", C: CierreC },
};

const Propuesta: React.FC<{ v: string }> = ({ v }) => {
  const { fondo, desenfoque, C } = VARIANTES[v];
  return (
    <AbsoluteFill style={{ backgroundColor: c.grafito }}>
      {fondo && fondoVideo(fondo, desenfoque)}
      <C />
    </AbsoluteFill>
  );
};

export const ComposicionesPropuestas: React.FC = () => (
  <>
    {Object.keys(VARIANTES).map((v) => (
      <Composition key={v} id={`Propuesta-${v}`} component={Propuesta} defaultProps={{ v }} durationInFrames={60} fps={30} width={1080} height={1920} />
    ))}
  </>
);
