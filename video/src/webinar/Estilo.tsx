import React from "react";
import { Easing, getInputProps, interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import { c, curva, fuente, seguro } from "../enero/marca";
import { marcar } from "../enero/Texto";
import type { Voz } from "../enero/subtitulos";

/**
 * Estilo de los shorts del webinar, copiado del vídeo de referencia:
 * cartela blanca de entrada, etiqueta verde oscuro fija arriba y subtítulos
 * de 1 a 3 palabras con la palabra que suena en una pastilla verde.
 */
const sombra = "0 2px 8px rgba(46,46,45,0.55), 0 0 22px rgba(46,46,45,0.35)";
const ease = Easing.bezier(...curva);
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

/** Caja blanca de entrada con la palabra clave en pastilla verde. */
export const CartelaEntrada: React.FC<{
  texto: string;
  hasta: number;
  tam?: number;
  centrado?: boolean;
  arriba?: number;
}> = ({ texto, hasta, tam = 66, centrado = false, arriba = 270 }) => {
  const f = useCurrentFrame();
  const t = interpolate(f, [0, 8], [0, 1], { ...clamp, easing: ease });
  const sale = interpolate(f, [hasta - 8, hasta], [1, 0], clamp);
  return (
    <div
      style={{
        position: "absolute",
        top: arriba,
        left: seguro.izquierda,
        right: seguro.derecha,
        display: "flex",
        justifyContent: "center",
        opacity: t * sale,
        transform: `translateY(${(1 - t) * 18}px) scale(${0.96 + 0.04 * t})`,
      }}
    >
      <div
        style={{
          backgroundColor: c.blanco,
          borderRadius: 22,
          padding: "26px 34px 30px",
          fontFamily: fuente,
          fontWeight: 800,
          fontSize: tam,
          lineHeight: 1.22,
          color: c.grafito,
          textAlign: centrado ? "center" : "left",
          maxWidth: 760,
          boxShadow: "0 10px 30px rgba(46,46,45,0.18)",
        }}
      >
        {texto.split("\n").map((linea, l) => (
          <div key={l}>
            {marcar(linea).map((p, i) =>
              p.clave ? (
                <span
                  key={i}
                  style={{
                    backgroundColor: c.verde,
                    color: c.blanco,
                    borderRadius: 10,
                    padding: "0 12px 4px",
                    margin: "0 6px",
                  }}
                >
                  {p.texto}
                </span>
              ) : (
                <span key={i}>{` ${p.texto} `}</span>
              ),
            )}
          </div>
        ))}
      </div>
    </div>
  );
};

/** Etiqueta verde oscuro con antetítulo pequeño y nombre grande. */
export const Etiqueta: React.FC<{ antetitulo: string; titulo: string }> = ({
  antetitulo,
  titulo,
}) => {
  const f = useCurrentFrame();
  const t = interpolate(f, [0, 10], [0, 1], { ...clamp, easing: ease });
  return (
    <div
      style={{
        position: "absolute",
        top: 262,
        left: seguro.izquierda + 20,
        right: seguro.derecha + 20,
        backgroundColor: c.sendero,
        borderRadius: 16,
        padding: "16px 26px 18px",
        fontFamily: fuente,
        color: c.blanco,
        clipPath: `inset(0 ${100 - t * 100}% 0 0 round 16px)`,
        boxShadow: "0 8px 24px rgba(46,46,45,0.25)",
      }}
    >
      <div style={{ fontSize: 26, fontWeight: 700, opacity: 0.9 }}>
        {antetitulo}
      </div>
      <div style={{ fontSize: 52, fontWeight: 800, lineHeight: 1.1 }}>
        {titulo}
      </div>
    </div>
  );
};

type Ficha = { t: string; ini: number; fin: number };

/** Agrupa las palabras de 1 a 3, cortando en signos de puntuación. */
const grupos = (voz: Voz): Ficha[][] => {
  const out: Ficha[][] = [];
  for (const s of voz.segmentos) {
    let cur: Ficha[] = [];
    for (const p of s.palabras) {
      cur.push(p);
      const corta =
        /[.,?!:;]$/.test(p.t) ||
        cur.length === 3 ||
        cur.map((x) => x.t).join(" ").length > 16;
      if (corta) {
        out.push(cur);
        cur = [];
      }
    }
    if (cur.length) out.push(cur);
  }
  return out;
};

/** Subtítulos palabra a palabra: la que suena va en pastilla verde. */
export const SubtitulosKaraoke: React.FC<{
  voz: Voz;
  arriba?: number;
  tam?: number;
}> = ({ voz, arriba = 640, tam = 62 }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const gs = React.useMemo(() => grupos(voz), [voz]);
  // Con --props='{"sinSubs":true}' el vídeo sale sin subtítulos.
  const sinSubs = Boolean(getInputProps().sinSubs);
  const gi = gs.findIndex(
    (g, i) =>
      t >= g[0].ini - 0.05 &&
      t < (gs[i + 1] ? gs[i + 1][0].ini - 0.05 : g[g.length - 1].fin + 0.4),
  );
  if (sinSubs || gi < 0) return null;
  const g = gs[gi];
  const desde = Math.round((g[0].ini - 0.05) * fps);
  const e = interpolate(frame, [desde, desde + 4], [0.85, 1], {
    ...clamp,
    easing: ease,
  });
  return (
    <div
      style={{
        position: "absolute",
        top: arriba,
        left: seguro.izquierda,
        right: seguro.derecha,
        display: "flex",
        justifyContent: "center",
        flexWrap: "wrap",
        gap: "6px 14px",
        fontFamily: fuente,
        fontWeight: 800,
        fontSize: tam,
        transform: `scale(${e})`,
      }}
    >
      {g.map((p, i) => {
        const activa =
          t >= p.ini - 0.03 && (i === g.length - 1 || t < g[i + 1].ini - 0.03);
        return (
          <span
            key={i}
            style={{
              color: c.blanco,
              backgroundColor: activa ? c.verde : "transparent",
              borderRadius: 10,
              padding: "0 12px 4px",
              textShadow: activa ? "none" : sombra,
            }}
          >
            {p.t.replace(/[.,;:]$/, "")}
          </span>
        );
      })}
    </div>
  );
};

/**
 * Titular editorial (propuesta A): etiqueta verde pequeña, titular grande en
 * blanco sin caja y la palabra clave subrayada con un trazo verde que se dibuja.
 */
export const TitularEditorial: React.FC<{
  etiqueta: string;
  texto: string;
  hasta: number;
  arriba?: number;
  tam?: number;
}> = ({ etiqueta, texto, hasta, arriba = 230, tam = 84 }) => {
  const f = useCurrentFrame();
  const t = interpolate(f, [0, 10], [0, 1], { ...clamp, easing: ease });
  const t2 = interpolate(f, [5, 15], [0, 1], { ...clamp, easing: ease });
  const raya = interpolate(f, [14, 28], [0, 1], { ...clamp, easing: ease });
  const sale = interpolate(f, [hasta - 8, hasta], [1, 0], clamp);
  return (
    <>
      <div style={{ position: "absolute", inset: 0, background: "linear-gradient(rgba(46,46,45,0.72), rgba(46,46,45,0) 42%)", opacity: t * sale }} />
      <div style={{ position: "absolute", top: arriba, left: 72, right: 72, fontFamily: fuente, opacity: sale }}>
        <div style={{ display: "inline-block", backgroundColor: c.verde, color: c.blanco, fontWeight: 800, fontSize: 30, letterSpacing: 3, padding: "8px 18px", borderRadius: 8, opacity: t, transform: `translateY(${(1 - t) * 14}px)` }}>
          {etiqueta}
        </div>
        <div style={{ marginTop: 22, color: c.blanco, fontWeight: 900, fontSize: tam, lineHeight: 1.08, textShadow: "0 4px 18px rgba(0,0,0,0.35)", opacity: t2, transform: `translateY(${(1 - t2) * 18}px)` }}>
          {texto.split("\n").map((linea, l) => (
            <div key={l}>
              {marcar(linea).map((p, i) => (
                <React.Fragment key={i}>
                  {i > 0 ? " " : ""}
                  {p.clave ? (
                    <span style={{ backgroundImage: `linear-gradient(transparent 58%, ${c.verde} 58%, ${c.verde} 92%, transparent 92%)`, backgroundRepeat: "no-repeat", backgroundSize: `${raya * 100}% 100%` }}>
                      {p.texto}
                    </span>
                  ) : (
                    p.texto
                  )}
                </React.Fragment>
              ))}
            </div>
          ))}
        </div>
      </div>
    </>
  );
};
