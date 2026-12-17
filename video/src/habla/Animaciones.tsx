import React from "react";
import { AbsoluteFill, Easing, interpolate, random, useCurrentFrame, useVideoConfig } from "remotion";
import { c, curva, fuente } from "../enero/marca";

/** Animaciones propias para las piezas habladas. Todo sale del fotograma. */
const ease = Easing.bezier(...curva);
const cl = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const sombra = "0 10px 30px rgba(46,46,45,0.25)";

const useEntrada = (sale = 8) => {
  const f = useCurrentFrame();
  const { durationInFrames: d } = useVideoConfig();
  return {
    f,
    d,
    t: interpolate(f, [0, 10], [0, 1], { ...cl, easing: ease }),
    o: interpolate(f, [0, 8, d - sale, d], [0, 1, 1, 0], cl),
  };
};

/** Pastilla de texto. */
const Pildora: React.FC<{ texto: string; verde?: boolean; tam?: number; style?: React.CSSProperties }> = ({
  texto, verde, tam = 54, style,
}) => (
  <div
    style={{
      backgroundColor: verde ? c.verde : c.blanco,
      color: verde ? c.blanco : c.grafito,
      fontFamily: fuente, fontWeight: 800, fontSize: tam,
      padding: "12px 28px", borderRadius: 16, boxShadow: sombra, whiteSpace: "nowrap", ...style,
    }}
  >
    {texto}
  </div>
);

/** «no es el verano»: la palabra se tacha con un trazo. */
export const Tachado: React.FC<{ antes: string; palabra: string }> = ({ antes, palabra }) => {
  const { f, t, o } = useEntrada();
  const raya = interpolate(f, [38, 52], [0, 1], { ...cl, easing: ease });
  const sacude = f > 52 && f < 62 ? Math.sin(f * 2.2) * 4 : 0;
  return (
    <AbsoluteFill style={{ opacity: o, alignItems: "center", top: 250 }}>
      <div style={{ transform: `translateY(${(1 - t) * 20}px)`, display: "flex", flexDirection: "column", alignItems: "center", gap: 18 }}>
        <Pildora texto={antes} tam={56} />
        <div style={{ position: "relative", transform: `translateX(${sacude}px) rotate(-2deg)` }}>
          <Pildora texto={palabra} verde tam={84} />
          <div style={{ position: "absolute", left: -10, top: "50%", height: 12, borderRadius: 6, width: `calc(${raya * 100}% + 20px)`, backgroundColor: c.grafito, transform: "rotate(-6deg)" }} />
        </div>
      </div>
    </AbsoluteFill>
  );
};

/** Copos de nieve cayendo sobre el plano. */
export const Nieve: React.FC = () => {
  const { f, o } = useEntrada(10);
  return (
    <AbsoluteFill style={{ opacity: o, pointerEvents: "none" }}>
      {Array.from({ length: 70 }).map((_, i) => {
        const x = random(`x${i}`) * 1080;
        const v = 2 + random(`v${i}`) * 4;
        const r = 4 + random(`r${i}`) * 9;
        const y = ((random(`y${i}`) * 2100 + f * v) % 2100) - 100;
        return (
          <div key={i} style={{ position: "absolute", left: x + Math.sin((f + i * 9) / 20) * 22, top: y, width: r, height: r, borderRadius: r, backgroundColor: c.blanco, opacity: 0.55 + random(`o${i}`) * 0.4, filter: "blur(1px)" }} />
        );
      })}
    </AbsoluteFill>
  );
};

/** Sol que asoma y gira con los meses favoritos. */
export const SolMeses: React.FC<{ meses: string[] }> = ({ meses }) => {
  const { f, o } = useEntrada();
  const sube = interpolate(f, [0, 18], [60, 0], { ...cl, easing: ease });
  return (
    <AbsoluteFill style={{ opacity: o, alignItems: "center", top: 230 }}>
      <svg width={220} height={220} viewBox="-110 -110 220 220" style={{ transform: `translateY(${sube}px)` }}>
        <g transform={`rotate(${f * 2})`}>
          {Array.from({ length: 12 }).map((_, i) => (
            <rect key={i} x={-7} y={-104} width={14} height={30} rx={7} fill="#F6C343" transform={`rotate(${i * 30})`} />
          ))}
        </g>
        <circle r={58} fill="#F6C343" />
        <circle r={58} fill="none" stroke={c.blanco} strokeWidth={6} opacity={0.5} />
      </svg>
      <div style={{ display: "flex", gap: 20, marginTop: 10 }}>
        {meses.map((m, i) => {
          const s = interpolate(f, [8 + i * 6, 20 + i * 6], [0, 1], { ...cl, easing: Easing.out(Easing.back(1.4)) });
          return <Pildora key={m} texto={m} verde tam={64} style={{ transform: `scale(${s})` }} />;
        })}
      </div>
    </AbsoluteFill>
  );
};

/** Barras que se llenan: los meses que se agotan antes. Pantalla completa. */
export const Llenado: React.FC<{ titulo: string; meses: string[]; completo?: string }> = ({ titulo, meses, completo = "completo" }) => {
  const { f, o, t } = useEntrada();
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: c.verdeOscuro, alignItems: "center", fontFamily: fuente }}>
      <div style={{ marginTop: 300, fontSize: 64, fontWeight: 800, color: c.blanco, textAlign: "center", lineHeight: 1.2, transform: `translateY(${(1 - t) * 20}px)` }}>
        {titulo.split("\n").map((l, i) => <div key={i}>{l}</div>)}
      </div>
      <div style={{ marginTop: 70, display: "flex", flexDirection: "column", gap: 44, width: 800 }}>
        {meses.map((m, i) => {
          const lleno = interpolate(f, [14 + i * 10, 58 + i * 10], [0, 1], { ...cl, easing: Easing.inOut(Easing.cubic) });
          const ok = lleno >= 1;
          return (
            <div key={m}>
              <div style={{ display: "flex", justifyContent: "space-between", fontSize: 44, fontWeight: 800, color: c.blanco, marginBottom: 12 }}>
                <span>{m}</span>
                <span style={{ color: ok ? c.brote : "rgba(255,255,255,0.7)", fontSize: 36 }}>{ok ? completo : `${Math.round(lleno * 100)} %`}</span>
              </div>
              <div style={{ height: 40, borderRadius: 20, backgroundColor: "rgba(255,255,255,0.22)", overflow: "hidden" }}>
                <div style={{ height: "100%", width: `${lleno * 100}%`, borderRadius: 20, backgroundColor: c.blanco }} />
              </div>
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

/** Tarjeta de calendario con el día rodeado a mano. */
export const DiaRodeado: React.FC<{ mes: string; dia: number; primerDia: number; dias: number; nota: string; semana?: string[] }> = ({
  mes, dia, primerDia, dias, nota, semana = ["L", "M", "X", "J", "V", "S", "D"],
}) => {
  const { f, o, t } = useEntrada();
  const traza = interpolate(f, [22, 44], [0, 1], { ...cl, easing: ease });
  const celdas = [...Array(primerDia).fill(null), ...Array.from({ length: dias }, (_, i) => i + 1)];
  return (
    <AbsoluteFill style={{ opacity: o, alignItems: "center", top: 220, fontFamily: fuente }}>
      <div style={{ backgroundColor: c.blanco, borderRadius: 22, padding: "26px 30px", boxShadow: sombra, transform: `translateY(${(1 - t) * 30}px) rotate(-2deg)`, width: 600 }}>
        <div style={{ fontSize: 46, fontWeight: 800, color: c.verdeOscuro, marginBottom: 12 }}>{mes}</div>
        <div style={{ display: "grid", gridTemplateColumns: "repeat(7, 1fr)", rowGap: 8, textAlign: "center" }}>
          {semana.map((d, k) => (
            <div key={k} style={{ fontSize: 24, fontWeight: 800, color: k === 6 ? c.verde : "#8A8A86" }}>{d}</div>
          ))}
          {celdas.map((n, i) => (
            <div key={i} style={{ position: "relative", fontSize: 30, fontWeight: n === dia ? 800 : 600, color: n === dia ? c.grafito : "#55554F", height: 46, lineHeight: "46px" }}>
              {n ?? ""}
              {n === dia && (
                <svg style={{ position: "absolute", left: -14, top: -10 }} width={100} height={66} viewBox="0 0 100 66">
                  <ellipse cx={50} cy={33} rx={44} ry={28} fill="none" stroke={c.verde} strokeWidth={6} strokeLinecap="round" strokeDasharray={240} strokeDashoffset={240 * (1 - traza)} transform="rotate(-8 50 33)" />
                </svg>
              )}
            </div>
          ))}
        </div>
      </div>
      <Pildora texto={nota} verde tam={48} style={{ marginTop: 24, opacity: interpolate(f, [40, 50], [0, 1], cl) }} />
    </AbsoluteFill>
  );
};

/** Pantalla final: guárdalo y los doce meses saltando para elegir. */
export const TuMes: React.FC<{ arriba: string; pregunta: string; meses?: string[] }> = ({
  arriba,
  pregunta,
  meses = ["ENE", "FEB", "MAR", "ABR", "MAY", "JUN", "JUL", "AGO", "SEP", "OCT", "NOV", "DIC"],
}) => {
  const { f, o, t } = useEntrada();
  const foco = Math.floor(f / 5) % 12;
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: c.verde, alignItems: "center", fontFamily: fuente }}>
      <div style={{ marginTop: 270, display: "flex", alignItems: "center", gap: 18, transform: `translateY(${(1 - t) * 20}px)` }}>
        <svg width={56} height={70} viewBox="0 0 56 70">
          <path d="M4 4 H52 V66 L28 48 L4 66 Z" fill={c.blanco} transform={`translate(0 ${Math.max(0, 8 - f) * 2})`} />
        </svg>
        <div style={{ fontSize: 60, fontWeight: 800, color: c.blanco }}>{arriba}</div>
      </div>
      <div style={{ marginTop: 40, fontSize: 82, fontWeight: 900, color: c.blanco, textAlign: "center" }}>{pregunta}</div>
      <div style={{ marginTop: 60, display: "grid", gridTemplateColumns: "repeat(3, 230px)", gap: 24 }}>
        {meses.map((m, i) => {
          const s = interpolate(f, [6 + i * 2, 16 + i * 2], [0, 1], { ...cl, easing: Easing.out(Easing.back(1.6)) });
          const on = f > 30 && i === foco;
          return (
            <div key={m} style={{ transform: `scale(${s * (on ? 1.08 : 1)})`, backgroundColor: on ? c.grafito : c.blanco, color: on ? c.blanco : c.grafito, borderRadius: 18, textAlign: "center", padding: "22px 0", fontSize: 50, fontWeight: 800, boxShadow: sombra }}>
              {m}
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

/** Capas de ropa que se apilan una a una cuando se nombran (segundos desde el inicio de la escena). */
export const Capas: React.FC<{ titulo: string; capas: { t: string; en: number }[] }> = ({ titulo, capas }) => {
  const { f, o, t } = useEntrada();
  const { fps } = useVideoConfig();
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: c.verdeOscuro, alignItems: "center", fontFamily: fuente }}>
      <div style={{ marginTop: 300, fontSize: 64, fontWeight: 800, color: c.blanco, textAlign: "center", lineHeight: 1.2, transform: `translateY(${(1 - t) * 20}px)` }}>
        {titulo.split("\n").map((l, i) => <div key={i}>{l}</div>)}
      </div>
      <div style={{ marginTop: 80, display: "flex", flexDirection: "column-reverse", gap: 24, width: 760 }}>
        {capas.map((k, i) => {
          const e = interpolate(f, [k.en * fps - 4, k.en * fps + 8], [0, 1], { ...cl, easing: ease });
          return (
            <div key={k.t} style={{ opacity: e, transform: `translateY(${(1 - e) * 40}px)`, display: "flex", alignItems: "center", gap: 24, backgroundColor: i === capas.length - 1 ? c.verde : c.blanco, color: i === capas.length - 1 ? c.blanco : c.grafito, borderRadius: 20, padding: "26px 36px", fontSize: 50, fontWeight: 800, boxShadow: sombra }}>
              <span style={{ fontSize: 36, opacity: 0.6 }}>{i + 1}</span>
              {k.t}
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};
