import React from "react";
import { AbsoluteFill, Composition, Easing, interpolate, Sequence, useCurrentFrame } from "remotion";
import "../fuentes";
import voz from "../../public/febrero/voz/02.json";
import { c, curva, FPS, fuente, s2f } from "../enero/marca";
import { Montaje, type Toma, Velo } from "../enero/Montaje";
import { CierreMarca, DURACION_CIERRE } from "../enero/CierreMarca";
import { CartelaEntrada, SubtitulosKaraoke, TitularEditorial } from "../webinar/Estilo";
import type { Voz } from "../enero/subtitulos";

/**
 * Febrero 02 · Regala un Camino (voz en off y animación).
 * Hook: una caja de regalo sencilla, sin lazos ni rojos, que se deshace en el sendero.
 * Sin precios. Cierre: «y tú solo lo cuentas», sin voz.
 */
const V = voz as Voz;
const ease = Easing.bezier(...curva);
const cl = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const TITULAR = 2.6;
const FRASE = 2.5;
const FIN = 13.6 + FRASE;
export const DURACION_F02 = s2f(FIN) + DURACION_CIERRE;
export const CORTES_F02 = [1.8, 4.2, 5.9, 7.1, 8.3, 9.5, 10.9, 12.1, 13.6];
const palabra = (t: string) => V.segmentos.flatMap((s) => s.palabras).find((p) => p.t.includes(t))!;
const B = "febrero/banco/";

const TOMAS: Toma[] = [
  { src: `${B}v193.mp4`, ini: 1.8, fin: 4.2, zoom: [1.2, 1.04] },
  { src: `${B}p61.mp4`, ini: 4.2, fin: 5.9, encuadre: "50% 50%", zoom: [1.15, 1.03] },
  { src: `${B}f141.jpg`, ini: 5.9, fin: 7.1, encuadre: "45% 50%", zoom: [1.18, 1.05] },
  { src: `${B}v26.mp4`, ini: 7.1, fin: 8.3, zoom: [1.15, 1.03] },
  { src: `${B}v33.mp4`, ini: 8.3, fin: 9.5, zoom: [1.15, 1.03] },
  { src: `${B}v146.mp4`, ini: 9.5, fin: 10.9, zoom: [1.15, 1.03] },
  { src: `${B}s154.mp4`, ini: 10.9, fin: 12.1, encuadre: "50% 50%", zoom: [1.12, 1.03] },
  { src: `${B}s155.mp4`, ini: 12.1, fin: 13.6, encuadre: "50% 50%", zoom: [1.12, 1.03] },
  { src: `${B}s297.mp4`, ini: 13.6, fin: FIN + 0.5, encuadre: "50% 50%", velocidad: 0.8, zoom: [1.0, 1.1] },
];

/** Destello cálido en cada corte. */
const Destellos: React.FC = () => {
  const f = useCurrentFrame();
  const o = Math.max(0, ...CORTES_F02.slice(1).map((t, i) => interpolate(f, [s2f(t) - 5, s2f(t), s2f(t) + 9], [0, 1, 0], cl) * (i % 2 ? 0.5 : 0.75)));
  const x = (Math.floor(f / 7) * 37) % 100;
  return (
    <AbsoluteFill style={{ pointerEvents: "none", opacity: o, mixBlendMode: "screen", background: `radial-gradient(ellipse 70% 55% at ${x}% 40%, rgba(255,220,160,0.95), rgba(255,170,90,0.35) 50%, transparent 75%)` }} />
  );
};

/** Caja de regalo sencilla sobre la mesa: se abre la tapa y se deshace en luz hacia el sendero. */
const Regalo: React.FC = () => {
  const f = useCurrentFrame();
  const entra = interpolate(f, [0, 14], [0, 1], { ...cl, easing: ease });
  const tapa = interpolate(f, [30, 48], [0, 1], { ...cl, easing: ease });
  const deshace = interpolate(f, [50, 78], [0, 1], { ...cl, easing: Easing.in(Easing.cubic) });
  return (
    <AbsoluteFill style={{ opacity: 1 - deshace }}>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 35%, #f4e7d3, #d9bf99 55%, #a7825a)" }} />
      <div style={{ position: "absolute", left: 0, right: 0, top: 1240, height: 680, background: "linear-gradient(#8a6440, #6d4c2f)" }} />
      <div style={{ position: "absolute", left: 340, top: 900, width: 400, transform: `translateY(${(1 - entra) * 40}px) scale(${1 + deshace * 0.3})`, opacity: entra, filter: `blur(${deshace * 14}px)` }}>
        <div style={{ height: 70, borderRadius: 10, background: c.verde, transformOrigin: "10% 100%", transform: `translateY(${-tapa * 70}px) rotate(${-tapa * 16}deg)`, boxShadow: "0 8px 20px rgba(0,0,0,0.25)" }} />
        <div style={{ height: 300, borderRadius: "0 0 14px 14px", background: "linear-gradient(90deg, #6e9606, #7AA606 50%, #6e9606)", boxShadow: "0 30px 50px rgba(0,0,0,0.3)" }}>
          <div style={{ margin: "0 auto", width: 60, height: "100%", background: c.blanco, opacity: 0.9 }} />
        </div>
        <div style={{ position: "absolute", left: 0, right: 0, top: -40, height: 200, opacity: tapa, background: "radial-gradient(ellipse at 50% 100%, rgba(255,230,170,0.95), transparent 70%)", mixBlendMode: "screen" }} />
      </div>
    </AbsoluteFill>
  );
};

/** Lo que incluye, marcado cuando la voz lo nombra. */
const Incluye: React.FC = () => {
  const f = useCurrentFrame();
  const base = V.segmentos[2].ini;
  const items = [
    { t: "5 días caminando", en: palabra("Cinco").ini },
    { t: "Hoteles elegidos uno a uno", en: palabra("hoteles").ini },
    { t: "Equipaje de hotel a hotel", en: palabra("equipaje").ini },
  ];
  const sale = interpolate(f, [s2f(V.segmentos[2].fin - base) - 4, s2f(V.segmentos[2].fin - base) + 8], [1, 0], cl);
  return (
    <AbsoluteFill style={{ alignItems: "center", top: 270, opacity: sale }}>
      <div style={{ display: "flex", flexDirection: "column", gap: 22, width: 820 }}>
        {items.map((k) => {
          const e = interpolate(f, [s2f(k.en - base) - 3, s2f(k.en - base) + 9], [0, 1], { ...cl, easing: ease });
          const check = interpolate(f, [s2f(k.en - base) + 6, s2f(k.en - base) + 16], [0, 1], { ...cl, easing: ease });
          return (
            <div key={k.t} style={{ opacity: e, transform: `translateX(${(1 - e) * -60}px)`, display: "flex", alignItems: "center", gap: 22, backgroundColor: c.blanco, borderRadius: 18, padding: "20px 28px", boxShadow: "0 12px 30px rgba(0,0,0,0.3)" }}>
              <svg width={52} height={52} viewBox="0 0 52 52">
                <circle cx={26} cy={26} r={26} fill={c.verde} />
                <path d="M14 27 l8 8 l16 -18" fill="none" stroke={c.blanco} strokeWidth={6} strokeLinecap="round" strokeLinejoin="round" strokeDasharray={40} strokeDashoffset={40 * (1 - check)} />
              </svg>
              <span style={{ fontFamily: fuente, fontWeight: 800, fontSize: 46, color: c.grafito }}>{k.t}</span>
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

export const Feb02: React.FC<{ limpio?: boolean }> = ({ limpio = false }) => {
  const sinTitulo: Voz = {
    ...V,
    segmentos: V.segmentos
      .map((s) => ({ ...s, palabras: s.palabras.filter((p) => p.ini >= TITULAR - 0.1) }))
      .filter((s) => s.palabras.length > 0)
      .map((s) => ({ ...s, ini: s.palabras[0].ini, voz: s.palabras.map((p) => p.t).join(" ") })),
  };
  return (
    <AbsoluteFill style={{ backgroundColor: c.grafito, fontFamily: fuente }}>
      <Montaje tomas={TOMAS} fundido={10} />
      <Velo />
      <Destellos />
      <Sequence durationInFrames={s2f(2.7)} name="Regalo">
        <Regalo />
      </Sequence>
      <Sequence durationInFrames={s2f(TITULAR)} name="Titular">
        <TitularEditorial etiqueta="REGALA UN CAMINO" texto={"Hay regalos que acaban\nen un [cajón]"} hasta={s2f(TITULAR)} tam={74} />
      </Sequence>
      <Sequence from={s2f(V.segmentos[2].ini)} durationInFrames={s2f(V.segmentos[2].fin - V.segmentos[2].ini + 0.5)} name="Degradado negro">
        <AbsoluteFill style={{ background: "linear-gradient(to bottom, rgba(0,0,0,0.6), rgba(0,0,0,0.15) 50%, transparent)" }} />
      </Sequence>
      <Sequence from={s2f(V.segmentos[2].ini)} durationInFrames={s2f(V.segmentos[2].fin - V.segmentos[2].ini + 0.5)} name="Incluye">
        <Incluye />
      </Sequence>
      {!limpio && <SubtitulosKaraoke voz={sinTitulo} arriba={1240} tam={56} />}
      <Sequence from={s2f(13.6)} durationInFrames={s2f(FRASE)} name="Frase final">
        <AbsoluteFill style={{ background: "rgba(0,0,0,0.35)" }} />
        <CartelaEntrada texto={"Y tú solo [lo cuentas]"} hasta={s2f(FRASE)} tam={56} centrado arriba={880} />
      </Sequence>
      <Sequence from={s2f(FIN)} name="Cierre de marca">
        <CierreMarca />
      </Sequence>
    </AbsoluteFill>
  );
};

export const ComposicionFeb02: React.FC = () => (
  <Composition id="Feb02RegalaCamino" component={Feb02} durationInFrames={DURACION_F02} fps={FPS} width={1080} height={1920} />
);
