import React from "react";
import { AbsoluteFill, Composition, Easing, interpolate, Sequence, useCurrentFrame } from "remotion";
import "../fuentes";
import voz from "../../public/febrero/voz/01.json";
import { c, curva, FPS, fuente, s2f } from "../enero/marca";
import { Montaje, type Toma, Velo } from "../enero/Montaje";
import { CierreMarca, DURACION_CIERRE } from "../enero/CierreMarca";
import { SubtitulosKaraoke, TitularEditorial } from "../webinar/Estilo";
import type { Voz } from "../enero/subtitulos";

/**
 * Febrero 01 · La Puerta Santa está abierta (IA, voz en off).
 * Hook: la puerta de piedra cerrada se abre con un barrido de luz cálida.
 * Cierre: tres segundos de pregunta sin voz, y la cartela de marca.
 */
const V = voz as Voz;
const ease = Easing.bezier(...curva);
const cl = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const PREGUNTA = 3;
const FIN = V.duracion + 0.2 + PREGUNTA;
export const DURACION_F01 = s2f(FIN) + DURACION_CIERRE;
const palabra = (t: string) => V.segmentos.flatMap((s) => s.palabras).find((p) => p.t.includes(t))!;

const TOMAS: Toma[] = [
  { src: "enero/fotos/puerta-santa.jpg", ini: 0, fin: 2.6, encuadre: "50% 60%", zoom: [1.18, 1.06] },
  { src: "enero/clips/vertical-v24.mp4", ini: 2.4, fin: 5.0, velocidad: 0.8, zoom: [1.02, 1.1] },
  { src: "enero/clips/vertical-v190.mp4", ini: 5.0, fin: 7.9, velocidad: 0.85 },
  { src: "enero/clips/vertical-v22.mp4", ini: 7.9, fin: 10.0, velocidad: 0.9 },
  { src: "enero/clips/santiago-153.mp4", ini: 10.0, fin: 12.6, velocidad: 0.85, encuadre: "46% 50%" },
  { src: "enero/clips/santiago-159.mp4", ini: 12.6, fin: 15.6, velocidad: 0.75, encuadre: "64% 50%" },
  { src: "enero/fotos/pinaculos.jpg", ini: 15.6, fin: V.duracion + 0.2, encuadre: "40% 50%", zoom: [1.12, 1.0] },
  { src: "enero/fotos/puerta-santa.jpg", ini: V.duracion + 0.2, fin: FIN + 0.5, encuadre: "50% 55%", zoom: [1.0, 1.1] },
];

/** La puerta cerrada: dos hojas de piedra que se separan con un barrido de luz. */
const Apertura: React.FC = () => {
  const f = useCurrentFrame();
  const abre = interpolate(f, [10, 40], [0, 1], { ...cl, easing: Easing.inOut(Easing.cubic) });
  const luz = interpolate(f, [8, 30, 60], [0, 1, 0], cl);
  const sale = interpolate(f, [62, 78], [1, 0], cl);
  const hoja = (lado: 1 | -1): React.CSSProperties => ({
    position: "absolute",
    top: 0,
    bottom: 0,
    width: "50%",
    [lado === -1 ? "left" : "right"]: 0,
    transform: `translateX(${lado * abre * 100}%)`,
    background: "linear-gradient(90deg, #3a3631, #514a41 50%, #3a3631)",
    boxShadow: "inset 0 0 120px rgba(0,0,0,0.55)",
  });
  return (
    <AbsoluteFill style={{ opacity: sale }}>
      <div style={hoja(-1)} />
      <div style={hoja(1)} />
      <AbsoluteFill
        style={{
          opacity: luz,
          background: `radial-gradient(ellipse ${30 + abre * 50}% 90% at 50% 50%, rgba(255,214,150,0.85), rgba(255,190,110,0.25) 55%, transparent 75%)`,
          mixBlendMode: "screen",
        }}
      />
    </AbsoluteFill>
  );
};

/** 2027 y, cuando suena, el salto hasta 2032. */
const Hasta2032: React.FC = () => {
  const f = useCurrentFrame();
  const t0 = s2f(palabra("2027").ini - V.segmentos[3].ini);
  const t1 = s2f(palabra("2032").ini - V.segmentos[3].ini);
  const a = interpolate(f, [t0 - 4, t0 + 8], [0, 1], { ...cl, easing: ease });
  const b = interpolate(f, [t1 - 6, t1 + 8], [0, 1], { ...cl, easing: ease });
  const raya = interpolate(f, [t1 - 14, t1], [0, 1], { ...cl, easing: ease });
  const pill = (verde: boolean): React.CSSProperties => ({
    fontFamily: fuente,
    fontWeight: 900,
    fontSize: 110,
    padding: "10px 38px",
    borderRadius: 22,
    backgroundColor: verde ? c.verde : c.blanco,
    color: verde ? c.blanco : c.grafito,
    boxShadow: "0 12px 34px rgba(0,0,0,0.3)",
  });
  return (
    <AbsoluteFill style={{ alignItems: "center", top: 300 }}>
      <div style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 26 }}>
        <div style={{ ...pill(false), opacity: a, transform: `translateY(${(1 - a) * 24}px)` }}>2027</div>
        <div style={{ width: 8, height: 90 * raya, borderRadius: 4, backgroundColor: c.blanco, opacity: a }} />
        <div style={{ display: "flex", flexDirection: "column", alignItems: "center", opacity: b, transform: `translateY(${(1 - b) * 24}px)` }}>
          <div style={{ fontFamily: fuente, fontWeight: 800, fontSize: 40, color: c.blanco, letterSpacing: 3, marginBottom: 12, textShadow: "0 2px 12px rgba(0,0,0,0.5)" }}>
            LA SIGUIENTE
          </div>
          <div style={pill(true)}>2032</div>
        </div>
      </div>
    </AbsoluteFill>
  );
};

export const Feb01: React.FC = () => {
  const sinHook: Voz = { ...V, segmentos: V.segmentos.filter((s) => s.ini > 2) };
  return (
    <AbsoluteFill style={{ backgroundColor: c.grafito, fontFamily: fuente }}>
      <Montaje tomas={TOMAS} fundido={12} />
      <Velo />
      <Sequence durationInFrames={s2f(2.6)} name="Apertura">
        <Apertura />
      </Sequence>
      <Sequence durationInFrames={s2f(2.4)} name="Titular">
        <TitularEditorial etiqueta="AÑO SANTO 2027" texto={"Ya está\n[abierta]"} hasta={s2f(2.4)} tam={92} />
      </Sequence>
      <Sequence from={s2f(V.segmentos[3].ini)} durationInFrames={s2f(V.duracion + 0.2 - V.segmentos[3].ini)} name="2027 a 2032">
        <Hasta2032 />
      </Sequence>
      <SubtitulosKaraoke voz={sinHook} arriba={1240} tam={56} />
      <Sequence from={s2f(V.duracion + 0.2)} durationInFrames={s2f(PREGUNTA)} name="Pregunta">
        <TitularEditorial etiqueta="PUERTA SANTA" texto={"¿La cruzas\n[este año?]"} hasta={s2f(PREGUNTA)} arriba={620} tam={96} />
      </Sequence>
      <Sequence from={s2f(FIN)} name="Cierre de marca">
        <CierreMarca />
      </Sequence>
    </AbsoluteFill>
  );
};

export const ComposicionesFebrero: React.FC = () => (
  <Composition id="Feb01PuertaSanta" component={Feb01} durationInFrames={DURACION_F01} fps={FPS} width={1080} height={1920} />
);
