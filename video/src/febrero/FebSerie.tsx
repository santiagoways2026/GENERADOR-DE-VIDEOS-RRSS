import React from "react";
import { AbsoluteFill, Composition, Easing, interpolate, Sequence, useCurrentFrame } from "remotion";
import "../fuentes";
import v03 from "../../public/febrero/voz/03.json";
import v06 from "../../public/febrero/voz/06.json";
import v07 from "../../public/febrero/voz/07.json";
import v08 from "../../public/febrero/voz/08.json";
import e03 from "../../public/febrero/voz-en/03.json";
import e06 from "../../public/febrero/voz-en/06.json";
import e07 from "../../public/febrero/voz-en/07.json";
import e08 from "../../public/febrero/voz-en/08.json";
import { c, curva, FPS, fuente, s2f } from "../enero/marca";
import { Montaje, type Toma, Velo } from "../enero/Montaje";
import { CierreMarca, DURACION_CIERRE } from "../enero/CierreMarca";
import { CartelaEntrada, SubtitulosKaraoke, TitularEditorial } from "../webinar/Estilo";
import type { Voz } from "../enero/subtitulos";

/**
 * Febrero 03, 06, 07 y 08: piezas de voz en off con animación.
 * Misma estructura que Feb02: titular en el gancho (sin subtítulos), animación propia,
 * frase final sin voz y cierre de marca.
 */
const Idioma = React.createContext<"es" | "en">("es");
const useEN = () => React.useContext(Idioma) === "en";
const ease = Easing.bezier(...curva);
const cl = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const B = "febrero/banco/";
const FRASE = 2.6;
const CORTE_FIN = (v: Voz) => v.duracion + 0.3;

/** Destello cálido en cada corte. */
const Destellos: React.FC<{ cortes: number[] }> = ({ cortes }) => {
  const f = useCurrentFrame();
  const o = Math.max(0, ...cortes.map((t, i) => interpolate(f, [s2f(t) - 5, s2f(t), s2f(t) + 9], [0, 1, 0], cl) * (i % 2 ? 0.45 : 0.7)));
  return (
    <AbsoluteFill style={{ pointerEvents: "none", opacity: o, mixBlendMode: "screen", background: "radial-gradient(ellipse 70% 55% at 50% 40%, rgba(255,220,160,0.95), rgba(255,170,90,0.3) 50%, transparent 75%)" }} />
  );
};

const Degradado: React.FC = () => (
  <AbsoluteFill style={{ background: "linear-gradient(to bottom, rgba(0,0,0,0.65), rgba(0,0,0,0.2) 45%, transparent 60%, rgba(0,0,0,0.35))" }} />
);

type Pieza = {
  id: string;
  voz: Voz;
  tomas: Toma[];
  cortes: number[];
  etiqueta: string;
  titular: string;
  final: string;
  capa?: React.FC<{ voz: Voz }>;
  titularGrande?: React.ReactNode;
  subArriba?: number;
  idioma?: "es" | "en";
};

const fin = (p: Pieza) => CORTE_FIN(p.voz) + FRASE;
const duracion = (p: Pieza) => s2f(fin(p)) + DURACION_CIERRE;

const Pieza: React.FC<{ p: Pieza; limpio?: boolean }> = ({ p, limpio = false }) => {
  const V = p.voz;
  const T = V.segmentos[0].fin + 0.2;
  const sub: Voz = {
    ...V,
    segmentos: V.segmentos
      .map((s) => ({ ...s, palabras: s.palabras.filter((w) => w.ini >= T - 0.1) }))
      .filter((s) => s.palabras.length > 0)
      .map((s) => ({ ...s, ini: s.palabras[0].ini, voz: s.palabras.map((w) => w.t).join(" ") })),
  };
  const Capa = p.capa;
  return (
    <Idioma.Provider value={p.idioma ?? "es"}>
    <AbsoluteFill style={{ backgroundColor: c.grafito, fontFamily: fuente }}>
      <Montaje tomas={p.tomas} fundido={10} />
      <Velo />
      <Degradado />
      <Destellos cortes={p.cortes} />
      {Capa && <Capa voz={V} />}
      <Sequence durationInFrames={s2f(T)} name="Titular">
        {p.titularGrande ?? <TitularEditorial etiqueta={p.etiqueta} texto={p.titular} hasta={s2f(T)} tam={74} />}
      </Sequence>
      {!limpio && <SubtitulosKaraoke voz={sub} arriba={p.subArriba ?? 1300} tam={54} />}
      <Sequence from={s2f(CORTE_FIN(V))} durationInFrames={s2f(FRASE)} name="Frase final">
        <AbsoluteFill style={{ background: "rgba(0,0,0,0.35)" }} />
        <CartelaEntrada texto={p.final} hasta={s2f(FRASE)} tam={56} centrado arriba={880} />
      </Sequence>
      <Sequence from={s2f(fin(p))} name="Cierre de marca">
        <CierreMarca />
      </Sequence>
    </AbsoluteFill>
    </Idioma.Provider>
  );
};

/* ---------- 03 · Qué pasa en Santiago este mes: calendario ---------- */
const V03 = v03 as Voz;
const Calendario: React.FC<{ voz: Voz }> = ({ voz }) => {
  const f = useCurrentFrame();
  const S = voz.segmentos;
  const grupos: { dias: number[]; en: number }[] = [
    { dias: [6, 13, 20, 27], en: S[1].ini },
    { dias: [11], en: S[2].ini },
    { dias: [19], en: S[3].ini },
  ];
  const aparece = interpolate(f, [4, 26], [0, 1], { ...cl, easing: ease });
  const sale = interpolate(f, [s2f(CORTE_FIN(voz)) - 6, s2f(CORTE_FIN(voz)) + 4], [1, 0], cl);
  // Durante el gancho se ve grande en el centro; después baja a la mitad inferior y se encoge.
  const baja = interpolate(f, [s2f(S[1].ini) - 8, s2f(S[1].ini) + 10], [0, 1], { ...cl, easing: ease });
  const activo = (d: number) => {
    const g = grupos.find((x) => x.dias.includes(d));
    if (!g) return 0;
    const k = g.dias.indexOf(d);
    const t = s2f(g.en) + k * 5;
    // En el gancho se encienden tres de golpe, uno tras otro.
    const gancho = d === 6 || d === 11 || d === 19 ? interpolate(f, [30 + [6, 11, 19].indexOf(d) * 9, 38 + [6, 11, 19].indexOf(d) * 9], [0, 1], cl) : 0;
    return Math.max(gancho, interpolate(f, [t, t + 8], [0, 1], cl));
  };
  const foco = (d: number) => {
    const g = grupos.find((x) => x.dias.includes(d));
    if (!g) return 0;
    const i = grupos.indexOf(g);
    const desde = s2f(g.en);
    const hasta = s2f(i < 2 ? grupos[i + 1].en : S[4].ini);
    return interpolate(f, [desde, desde + 8, hasta - 4, hasta + 4], [0, 1, 1, 0], cl);
  };
  const dias = Array.from({ length: 28 }, (_, i) => i + 1); // febrero 2027 empieza en lunes
  return (
    <AbsoluteFill style={{ opacity: aparece * sale }}>
      <div style={{ position: "absolute", left: 90, width: 900, top: 760 + baja * 330, transform: `scale(${1 - baja * 0.12})`, transformOrigin: "50% 0%", backgroundColor: "rgba(255,255,255,0.94)", borderRadius: 26, padding: "34px 30px", boxShadow: "0 20px 50px rgba(0,0,0,0.35)" }}>
        <div style={{ fontWeight: 900, fontSize: 44, color: c.grafito, marginBottom: 20, letterSpacing: 2 }}>{useEN() ? "FEBRUARY 2027" : "FEBRERO 2027"}</div>
        <div style={{ display: "grid", gridTemplateColumns: "repeat(7, 1fr)", gap: 10 }}>
          {(useEN() ? ["M", "T", "W", "T ", "F", "S", "S "] : ["L", "M", "X", "J", "V", "S", "D"]).map((d) => (
            <div key={d} style={{ textAlign: "center", fontWeight: 800, fontSize: 26, color: c.verde }}>{d}</div>
          ))}
          {dias.map((d, i) => {
            const dib = interpolate(f, [4 + i * 0.8, 12 + i * 0.8], [0, 1], cl);
            const a = activo(d);
            const z = foco(d);
            return (
              <div key={d} style={{ opacity: dib, height: 84, borderRadius: 14, display: "flex", alignItems: "center", justifyContent: "center", fontWeight: 800, fontSize: 36, color: a > 0.5 ? c.blanco : c.grafito, backgroundColor: `rgba(122,166,6,${a})`, transform: `scale(${1 + z * 0.18})`, boxShadow: z > 0 ? `0 0 0 ${z * 5}px rgba(176,248,8,0.8)` : "none" }}>
                {d}
              </div>
            );
          })}
        </div>
      </div>
    </AbsoluteFill>
  );
};
const P03: Pieza = {
  id: "Feb03AgendaSantiago",
  voz: V03,
  etiqueta: "XACOBEO · FEBRERO",
  titular: "Febrero en Santiago\ntiene [tres cosas]",
  final: "Guárdalo si vas a [estar por allí]",
  capa: Calendario,
  subArriba: 620,
  cortes: [3.95, 9.84, 14.01, 18.17],
  tomas: [
    { src: `${B}basilica.mp4`, ini: 0, fin: 3.95, zoom: [1.1, 1.0], encuadre: "50% 50%" },
    { src: `${B}v58.mp4`, ini: 3.95, fin: 9.84, zoom: [1.12, 1.02] },
    { src: `${B}v22.mp4`, ini: 9.84, fin: 14.01, zoom: [1.15, 1.03] },
    { src: `${B}calle167.mp4`, ini: 14.01, fin: 18.17, zoom: [1.12, 1.03], encuadre: "50% 50%" },
    { src: `${B}basilica.mp4`, ini: 18.17, fin: CORTE_FIN(V03) + FRASE + 0.5, zoom: [1.0, 1.1], encuadre: "60% 50%" },
  ],
};

/* ---------- 06 · Lo que llevas encima: etiquetas ---------- */
const V06 = v06 as Voz;
const palabraEn = (v: Voz, t: string) => v.segmentos.flatMap((s) => s.palabras).find((w) => w.t.toLowerCase().includes(t.toLowerCase()))!.ini;
const Etiquetas: React.FC<{ voz: Voz }> = ({ voz }) => {
  const f = useCurrentFrame();
  const en = useEN();
  const items = en ? [
    { t: "20 L pack", en: palabraEn(voz, "pack"), x: 90, y: 560 },
    { t: "Water", en: palabraEn(voz, "water"), x: 560, y: 680 },
    { t: "Light rain jacket", en: palabraEn(voz, "rain"), x: 120, y: 800 },
    { t: "Credencial", en: palabraEn(voz, "credencial"), x: 520, y: 920 },
    { t: "Broken-in boots", en: palabraEn(voz, "Boots"), x: 100, y: 560 },
    { t: "Two poles", en: palabraEn(voz, "poles"), x: 480, y: 700 },
  ] : [
    { t: "Mochila de 20 L", en: palabraEn(voz, "Mochila"), x: 90, y: 560 },
    { t: "Agua", en: palabraEn(voz, "agua"), x: 560, y: 680 },
    { t: "Chubasquero fino", en: palabraEn(voz, "chubasquero"), x: 120, y: 800 },
    { t: "Credencial", en: palabraEn(voz, "credencial"), x: 520, y: 920 },
    { t: "Botas ya domadas", en: palabraEn(voz, "Botas"), x: 100, y: 560 },
    { t: "Dos bastones", en: palabraEn(voz, "bastones"), x: 480, y: 700 },
  ];
  const gancho = en ? ["20 L", "Water", "Credencial"] : ["Mochila", "Agua", "Credencial"];
  return (
    <AbsoluteFill>
      {items.map((k, i) => {
        const grupo = i < 4 ? [voz.segmentos[1].ini - 0.1, voz.segmentos[2].ini] : [voz.segmentos[2].ini, voz.segmentos[3].ini];
        const enG = gancho.findIndex((g) => k.t.startsWith(g));
        const ventanaGancho = enG >= 0 ? interpolate(f, [s2f(0.9 + enG * 0.5), s2f(0.9 + enG * 0.5) + 8, s2f(voz.segmentos[0].fin + 0.1), s2f(voz.segmentos[0].fin + 0.4)], [0, 1, 1, 0], cl) : 0;
        const e = interpolate(f, [s2f(k.en) - 3, s2f(k.en) + 8, s2f(grupo[1]) - 5, s2f(grupo[1]) + 3], [0, 1, 1, 0], cl);
        const o = Math.max(e, ventanaGancho);
        const y = ventanaGancho > e ? 1280 + enG * 100 : k.y;
        const x = ventanaGancho > e ? 300 : k.x;
        return (
          <div key={k.t} style={{ position: "absolute", left: x, top: y, opacity: o, transform: `translateX(${(1 - o) * -40}px)`, display: "flex", alignItems: "center", gap: 14 }}>
            <div style={{ width: 18, height: 18, borderRadius: 9, backgroundColor: c.verde, boxShadow: "0 0 0 6px rgba(176,248,8,0.35)" }} />
            <div style={{ width: 50 * o, height: 3, backgroundColor: c.blanco }} />
            <div style={{ backgroundColor: c.blanco, color: c.grafito, fontWeight: 800, fontSize: 42, padding: "12px 24px", borderRadius: 14, boxShadow: "0 10px 26px rgba(0,0,0,0.3)" }}>{k.t}</div>
          </div>
        );
      })}
    </AbsoluteFill>
  );
};
const P06: Pieza = {
  id: "Feb06LoQueLlevas",
  voz: V06,
  etiqueta: "EN UNA ETAPA",
  titular: "Esto es todo lo que\nllevas [encima]",
  final: "Guárdalo para cuando [hagas la mochila]",
  capa: Etiquetas,
  cortes: [4.09, 8.26, 11.2, 14.58],
  tomas: [
    { src: `${B}mojon_pareja.mp4`, ini: 0, fin: 4.09, zoom: [1.12, 1.02], encuadre: "55% 50%" },
    { src: `${B}mochila_logo.mp4`, ini: 4.09, fin: 8.26, zoom: [1.1, 1.02], encuadre: "40% 50%" },
    { src: `${B}botas.mp4`, ini: 8.26, fin: 11.2, zoom: [1.15, 1.03], encuadre: "45% 50%" },
    { src: `${B}atando.mp4`, ini: 11.2, fin: 14.58, zoom: [1.12, 1.03], encuadre: "45% 50%" },
    { src: `${B}maletas.mp4`, ini: 14.58, fin: CORTE_FIN(V06), zoom: [1.1, 1.02], encuadre: "50% 50%" },
    { src: `${B}v68.mp4`, ini: CORTE_FIN(V06), fin: CORTE_FIN(V06) + FRASE + 0.5, zoom: [1.0, 1.08] },
  ],
};

/* ---------- 07 · Cuándo reservar cada mes: rejilla ---------- */
const V07 = v07 as Voz;
const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
const MESES = ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"];
const Rejilla: React.FC<{ voz: Voz }> = ({ voz }) => {
  const f = useCurrentFrame();
  const S = voz.segmentos;
  const lleno = [4, 5, 8];
  const tramos: { m: number[]; d: number; h: number }[] = [
    { m: [4, 5, 8], d: S[1].ini, h: S[2].ini },
    { m: [6, 7, 8], d: S[2].ini, h: S[3].ini },
    { m: [9, 10, 11], d: S[3].ini, h: S[4].ini },
  ];
  const aparece = interpolate(f, [2, 18], [0, 1], { ...cl, easing: ease });
  const sale = interpolate(f, [s2f(CORTE_FIN(voz)) - 6, s2f(CORTE_FIN(voz)) + 4], [1, 0], cl);
  const baja = interpolate(f, [s2f(S[1].ini) - 8, s2f(S[1].ini) + 10], [0, 1], { ...cl, easing: ease });
  return (
    <AbsoluteFill style={{ opacity: aparece * sale }}>
      <div style={{ position: "absolute", left: 90, width: 900, top: 820 + baja * 180, display: "grid", gridTemplateColumns: "repeat(4, 1fr)", gap: 16 }}>
        {(useEN() ? MONTHS : MESES).map((m, i) => {
          const marca = lleno.includes(i) ? interpolate(f, [s2f(1.3) + lleno.indexOf(i) * 4, s2f(1.3) + lleno.indexOf(i) * 4 + 6], [0, 1], cl) : 0;
          const z = Math.max(0, ...tramos.filter((t) => t.m.includes(i)).map((t) => interpolate(f, [s2f(t.d), s2f(t.d) + 8, s2f(t.h) - 4, s2f(t.h) + 4], [0, 1, 1, 0], cl)));
          const dim = tramos.some((t) => f >= s2f(t.d) && f < s2f(t.h)) ? 0.55 + z * 0.45 : 1;
          return (
            <div key={m} style={{ height: 120, borderRadius: 18, display: "flex", alignItems: "center", justifyContent: "center", fontWeight: 900, fontSize: 40, opacity: dim, transform: `scale(${1 + z * 0.12})`, backgroundColor: marca > 0.5 ? c.verde : "rgba(255,255,255,0.94)", color: c.grafito, boxShadow: z > 0 ? `0 0 0 ${z * 6}px ${c.blanco}, 0 0 ${z * 30}px rgba(255,255,255,0.6)` : "0 10px 24px rgba(0,0,0,0.25)" }}>
              {m.toUpperCase()}
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};
const P07: Pieza = {
  id: "Feb07CuandoReservar",
  voz: V07,
  etiqueta: "AÑO SANTO 2027",
  titular: "Estos tres meses\nya se están [llenando]",
  final: "¿Cuál es [tu mes?]",
  capa: Rejilla,
  subArriba: 620,
  cortes: [3.22, 7.0, 11.18, 17.1, 22.32],
  tomas: [
    { src: `${B}v196.mp4`, ini: 0, fin: 3.22, zoom: [1.12, 1.02] },
    { src: `${B}v46.mp4`, ini: 3.22, fin: 7.0, zoom: [1.12, 1.02] },
    { src: `${B}v193.mp4`, ini: 7.0, fin: 11.18, zoom: [1.1, 1.02] },
    { src: `${B}sonriendo.mp4`, ini: 11.18, fin: 17.1, zoom: [1.12, 1.02], encuadre: "50% 50%" },
    { src: `${B}v99.mp4`, ini: 17.1, fin: 22.32, zoom: [1.1, 1.02] },
    { src: `${B}v196.mp4`, ini: 22.32, fin: CORTE_FIN(V07) + FRASE + 0.5, zoom: [1.0, 1.08] },
  ],
};

/* ---------- 08 · Semana Santa en Año Santo: fechas grandes ---------- */
const V08 = v08 as Voz;
const FechasGrandes: React.FC = () => {
  const f = useCurrentFrame();
  const en = useEN();
  const e = interpolate(f, [0, 16], [0, 1], { ...cl, easing: ease });
  const z = interpolate(f, [0, s2f(4.4)], [1, 1.25], cl);
  return (
    <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", opacity: e }}>
      <div style={{ transform: `scale(${z}) translateY(${(1 - e) * 40}px)`, textAlign: "center" }}>
        <div style={{ fontWeight: 900, fontSize: 230, lineHeight: 0.95, color: c.blanco, textShadow: "0 12px 40px rgba(0,0,0,0.45)" }}>21-28</div>
        <div style={{ display: "inline-block", marginTop: 20, backgroundColor: c.verde, color: c.blanco, fontWeight: 900, fontSize: 84, padding: "6px 36px", borderRadius: 14, letterSpacing: 6 }}>{en ? "MARCH" : "MARZO"}</div>
        <div style={{ marginTop: 26, fontWeight: 800, fontSize: 40, color: c.blanco, letterSpacing: 4 }}>{en ? "EASTER · HOLY YEAR" : "SEMANA SANTA · AÑO SANTO"}</div>
      </div>
    </AbsoluteFill>
  );
};
const P08: Pieza = {
  id: "Feb08SemanaSanta",
  voz: V08,
  etiqueta: "",
  titular: "",
  titularGrande: <FechasGrandes />,
  final: "Si lo estás pensando, [es ahora]",
  cortes: [4.73, 8.84, 11.5, 14.61],
  tomas: [
    { src: `${B}v58.mp4`, ini: 0, fin: 4.73, zoom: [1.2, 1.05] },
    { src: `${B}v46.mp4`, ini: 4.73, fin: 8.84, zoom: [1.12, 1.02] },
    { src: `${B}plaza_gente.mp4`, ini: 8.84, fin: 11.5, zoom: [1.12, 1.03], encuadre: "50% 50%" },
    { src: `${B}calle183.mp4`, ini: 11.5, fin: 14.61, zoom: [1.12, 1.03], encuadre: "50% 50%" },
    { src: `${B}llegada.mp4`, ini: 14.61, fin: CORTE_FIN(V08) + FRASE + 0.5, zoom: [1.05, 1.12], encuadre: "60% 50%" },
  ],
};

/** Lleva los tiempos de la versión ES a la EN, tramo a tramo según dónde empieza cada frase. */
const EN = (p: Pieza, voz: unknown, cambios: Partial<Pieza>): Pieza => {
  const v = voz as Voz;
  const xs = [0, ...p.voz.segmentos.map((s) => s.ini), CORTE_FIN(p.voz), CORTE_FIN(p.voz) + 100];
  const ys = [0, ...v.segmentos.map((s) => s.ini), CORTE_FIN(v), CORTE_FIN(v) + 100];
  const m = (t: number) => interpolate(t, xs, ys);
  return { ...p, ...cambios, voz: v, idioma: "en", id: cambios.id!, cortes: p.cortes.map(m), tomas: p.tomas.map((t) => ({ ...t, ini: m(t.ini), fin: m(t.fin) })) };
};
const P03en = EN(P03, e03, { id: "Feb03WhatsOnEN", etiqueta: "HOLY YEAR · FEBRUARY", titular: "February in Santiago\nhas [three dates]", final: "Save it if you will [be there]" });
const P06en = EN(P06, e06, { id: "Feb06WhatYouCarryEN", etiqueta: "ON A STAGE", titular: "This is everything\nyou [carry]", final: "Save it for [packing day]" });
const P07en = EN(P07, e07, { id: "Feb07WhenToBookEN", etiqueta: "HOLY YEAR 2027", titular: "These three months\nare [filling up]", final: "Which is [your month?]" });
const P08en = EN(P08, e08, { id: "Feb08EasterEN", final: "Thinking about it? [Now]" });
export const PIEZAS_FEB = [P03, P06, P07, P08, P03en, P06en, P07en, P08en];
export const CORTES_FEB: Record<string, number[]> = Object.fromEntries(PIEZAS_FEB.map((p) => [p.id, p.cortes]));

export const ComposicionesSerie: React.FC = () => (
  <>
    {PIEZAS_FEB.map((p) => (
      <Composition key={p.id} id={p.id} component={({ limpio }: { limpio?: boolean }) => <Pieza p={p} limpio={limpio} />} durationInFrames={duracion(p)} fps={FPS} width={1080} height={1920} />
    ))}
  </>
);
