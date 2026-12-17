import React from "react";
import { AbsoluteFill, Composition, Easing, interpolate, Sequence, useCurrentFrame } from "remotion";
import "../fuentes";
import voz from "../../public/febrero/voz-en/01.json";
import { c, curva, FPS, fuente, s2f } from "../enero/marca";
import { Montaje, type Toma, Velo } from "../enero/Montaje";
import { CierreMarca, DURACION_CIERRE } from "../enero/CierreMarca";
import { CartelaEntrada, SubtitulosKaraoke, TitularEditorial } from "../webinar/Estilo";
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
const TITULAR = 4.2;
const FIN = V.duracion + 0.2 + PREGUNTA;
export const DURACION_F01EN = s2f(FIN) + DURACION_CIERRE;
const palabra = (t: string) => V.segmentos.flatMap((s) => s.palabras).find((p) => p.t.includes(t))!;

const TOMAS: Toma[] = [
  { src: "febrero/banco/f0446.jpg", ini: 0, fin: 2.6, encuadre: "50% 55%", zoom: [1.2, 1.06] },
  { src: "febrero/banco/f178.jpg", ini: 2.4, fin: 4.2, encuadre: "50% 40%", zoom: [1.18, 1.04] },
  { src: "febrero/banco/s301.mp4", ini: 4.2, fin: 5.9, encuadre: "50% 50%", zoom: [1.15, 1.03] },
  { src: "febrero/banco/catedral-quintana.mp4", ini: 5.9, fin: 7.6, velocidad: 0.9, zoom: [1.15, 1.02] },
  { src: "febrero/banco/soportales-obradoiro.mp4", ini: 7.6, fin: 9.2, zoom: [1.15, 1.03] },
  { src: "febrero/banco/s151.mp4", ini: 9.2, fin: 10.6, encuadre: "55% 50%", zoom: [1.15, 1.03] },
  { src: "febrero/banco/s152.mp4", ini: 10.6, fin: 12.6, encuadre: "60% 50%", zoom: [1.15, 1.02] },
  { src: "febrero/banco/s149.mp4", ini: 12.6, fin: 14.4, encuadre: "45% 50%", zoom: [1.15, 1.02] },
  { src: "febrero/banco/catedral-berenguela.mp4", ini: 14.4, fin: 15.8, zoom: [1.15, 1.03] },
  { src: "febrero/banco/s303.mp4", ini: 15.8, fin: V.duracion + 0.2, encuadre: "50% 50%", zoom: [1.16, 1.0] },
  { src: "febrero/banco/plaza-obradoiro.mp4", ini: V.duracion + 0.2, fin: FIN + 0.5, velocidad: 0.68, zoom: [1.0, 1.1] },
];

/** Segundos de cada corte: ahí entra el destello y suena el golpe de aire. */
export const CORTES_F01EN = TOMAS.slice(1).map((t) => t.ini);

/** Destello cálido en cada corte, como una fuga de luz de cámara. */
const Destellos: React.FC = () => {
  const f = useCurrentFrame();
  const o = Math.max(0, ...CORTES_F01EN.map((t, i) => interpolate(f, [s2f(t) - 5, s2f(t), s2f(t) + 9], [0, 1, 0], cl) * (i % 2 ? 0.55 : 0.8)));
  const x = (Math.floor(f / 7) * 37) % 100;
  return (
    <AbsoluteFill
      style={{
        pointerEvents: "none",
        opacity: o,
        mixBlendMode: "screen",
        background: `radial-gradient(ellipse 70% 55% at ${x}% 40%, rgba(255,220,160,0.95), rgba(255,170,90,0.35) 50%, transparent 75%)`,
      }}
    />
  );
};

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
            THE NEXT ONE
          </div>
          <div style={pill(true)}>2032</div>
        </div>
      </div>
    </AbsoluteFill>
  );
};

export const Feb01EN: React.FC<{ limpio?: boolean }> = ({ limpio = false }) => {
  // Sin subtítulos mientras está el titular: empiezan cuando se va.
  const sinHook: Voz = {
    ...V,
    segmentos: V.segmentos
      .map((s) => ({ ...s, palabras: s.palabras.filter((p) => p.ini >= TITULAR - 0.1) }))
      .filter((s) => s.palabras.length > 0)
      .map((s) => ({ ...s, ini: s.palabras[0].ini, voz: s.palabras.map((p) => p.t).join(" ") })),
  };
  return (
    <AbsoluteFill style={{ backgroundColor: c.grafito, fontFamily: fuente }}>
      <Montaje tomas={TOMAS} fundido={12} />
      <Velo />
      <Destellos />
      <Sequence durationInFrames={s2f(2.6)} name="Apertura">
        <Apertura />
      </Sequence>
      <Sequence durationInFrames={s2f(TITULAR)} name="Titular">
        <TitularEditorial etiqueta="HOLY YEAR 2027" texto={"The Holy Door\nhas just [opened]"} hasta={s2f(TITULAR)} tam={76} />
      </Sequence>
      <Sequence from={s2f(V.segmentos[3].ini)} durationInFrames={s2f(FIN - V.segmentos[3].ini)} name="Degradado negro">
        <AbsoluteFill style={{ background: "linear-gradient(to bottom, rgba(0,0,0,0.65), rgba(0,0,0,0.25) 55%, rgba(0,0,0,0.5))" }} />
      </Sequence>
      <Sequence from={s2f(V.segmentos[3].ini)} durationInFrames={s2f(V.duracion + 0.2 - V.segmentos[3].ini)} name="2027 a 2032">
        <Hasta2032 />
      </Sequence>
      {!limpio && <SubtitulosKaraoke voz={sinHook} arriba={1240} tam={56} />}
      <Sequence from={s2f(V.duracion + 0.2)} durationInFrames={s2f(PREGUNTA)} name="Pregunta">
        <CartelaEntrada texto={"Will you walk [through it?]"} hasta={s2f(PREGUNTA)} tam={56} centrado arriba={880} />
      </Sequence>
      <Sequence from={s2f(FIN)} name="Cierre de marca">
        <CierreMarca />
      </Sequence>
    </AbsoluteFill>
  );
};

export const ComposicionFeb01EN: React.FC = () => (
  <Composition id="Feb01HolyDoorEN" component={Feb01EN} durationInFrames={DURACION_F01EN} fps={FPS} width={1080} height={1920} />
);
