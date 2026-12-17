import "../fuentes";
import React from "react";
import { AbsoluteFill, Audio, Composition, Easing, Img, interpolate, OffthreadVideo, Sequence, staticFile, useCurrentFrame } from "remotion";
import { brand, EFECTOS, easeOut, paleta } from "../brand/theme";

/**
 * Vídeo de Navidad de agradecimiento al equipo (diciembre de 2026).
 * Misma estructura y música que el vídeo de Canva "¿Cuántos sueños crees que
 * puedes cumplir?" (el audio trae el aplauso real del equipo en el segundo 20),
 * rehecho con el brandbook 2027: Montserrat, minúscula de frase, subrayado SW,
 * blanco y verdes, logo verde al cierre. Hilo: peregrinos dibujados con gorro
 * de Navidad que se van sumando al Camino con cada reseña y acaban formando un
 * árbol con el isotipo de estrella.
 */

const FPS = 30;
const TOTAL = Math.round(44.86 * FPS);
const W = 1920;
const H = 1080;
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const salida = Easing.bezier(...easeOut);
const s = (seg: number) => Math.round(seg * FPS);

/* ------------------------------------------------------------------ *
 * Peregrino dibujado
 * ------------------------------------------------------------------ */

const TINTA = paleta.grafito;

/** Monigote de peregrino: cabeza, mochila verde, bastón y gorro de Navidad. */
const Peregrino: React.FC<{ x: number; y: number; esc?: number; fase: number; anda: number; aplaude?: number; opacidad?: number; baston?: boolean }> = ({ x, y, esc = 1, fase, anda, aplaude = 0, opacidad = 1, baston = true }) => {
  // de pie, las piernas algo abiertas; andando, el paso
  const paso = Math.sin(fase) * 26 * anda;
  const apertura = 9 * (1 - anda);
  const bote = Math.abs(Math.sin(fase)) * 3 * anda;
  const pierna = (ang: number) => {
    const r = (ang * Math.PI) / 180;
    return { x2: 50 + Math.sin(r) * 50, y2: 92 + Math.cos(r) * 50 };
  };
  const p1 = pierna(paso + apertura);
  const p2 = pierna(-paso - apertura);
  // brazos andando: balanceo; aplaudiendo: manos que se juntan delante del pecho
  const brazoAnda = (base: number, lado: number) => {
    const ang = base + Math.sin(fase + (lado > 0 ? Math.PI : 0)) * 22 * anda;
    const r = (ang * Math.PI) / 180;
    return { x: 50 + Math.sin(r) * 38, y: 46 + Math.cos(r) * 38 };
  };
  const golpe = Math.pow((Math.sin(fase * 2.4) + 1) / 2, 2); // 1 = manos juntas
  const abre = 11 * (1 - golpe);
  const manoA = { x: 80, y: 46 - abre };
  const manoB = { x: 80, y: 50 + abre };
  const mezcla = (a: { x: number; y: number }, b: { x: number; y: number }) => ({ x: a.x * (1 - aplaude) + b.x * aplaude, y: a.y * (1 - aplaude) + b.y * aplaude });
  const b1 = mezcla(brazoAnda(-24, 1), manoA);
  const b2 = mezcla(brazoAnda(18, -1), manoB);
  const codo = (m: { x: number; y: number }, dy: number) => ({ x: 50 + (m.x - 50) * 0.45 + 6 * aplaude, y: 46 + (m.y - 46) * 0.5 + dy * aplaude });
  const c1 = codo(b1, 16);
  const c2 = codo(b2, 22);
  return (
    <svg
      viewBox="-30 -40 160 200"
      width={160 * esc}
      height={200 * esc}
      style={{ position: "absolute", left: x - 80 * esc, top: y - 192 * esc, overflow: "visible", opacity: opacidad }}
    >
      <g transform={`translate(0 ${-bote})`} strokeLinecap="round" strokeLinejoin="round" fill="none">
        {/* mochila */}
        <rect x={30} y={40} width={22} height={40} rx={7} fill={paleta.verdeWays} transform="translate(-6 0)" />
        {/* piernas */}
        <line x1={50} y1={92} x2={p1.x2} y2={p1.y2} stroke={TINTA} strokeWidth={6} />
        <line x1={50} y1={92} x2={p2.x2} y2={p2.y2} stroke={TINTA} strokeWidth={6} />
        {/* cuerpo */}
        <line x1={50} y1={36} x2={50} y2={92} stroke={TINTA} strokeWidth={6} />
        {/* brazos, con codo */}
        <polyline points={`50,46 ${c2.x},${c2.y} ${b2.x},${b2.y}`} stroke={TINTA} strokeWidth={5.5} />
        <polyline points={`50,46 ${c1.x},${c1.y} ${b1.x},${b1.y}`} stroke={TINTA} strokeWidth={5.5} />
        {/* bastón en la mano de delante mientras anda */}
        {baston ? <line x1={b1.x} y1={b1.y - 22} x2={b1.x + 3} y2={b1.y + 60} stroke={paleta.sendero} strokeWidth={4.5} opacity={1 - aplaude} /> : null}
        {/* cabeza, mirando hacia donde camina */}
        <circle cx={52} cy={22} r={13} fill={brand.white} stroke={TINTA} strokeWidth={5} />
        <circle cx={58} cy={21} r={1.8} fill={TINTA} stroke="none" />
        {/* gorro de Navidad */}
        <path d="M 38 15 Q 52 -2 66 15 Z" fill={paleta.verdeWays} stroke="none" />
        <path d="M 44 7 Q 40 -12 22 -6" stroke={paleta.verdeWays} strokeWidth={9} />
        <rect x={36} y={12} width={32} height={7} rx={3.5} fill={brand.white} stroke={TINTA} strokeWidth={2} />
        <circle cx={21} cy={-6} r={5} fill={brand.white} stroke={TINTA} strokeWidth={2} />
      </g>
    </svg>
  );
};

/* ------------------------------------------------------------------ *
 * Textos
 * ------------------------------------------------------------------ */

/** Titular del brandbook: grafito, ExtraBold, la parte entre corchetes en placa verde Ways. */
const Titular: React.FC<{ texto: string; tam?: number; color?: string; contorno?: boolean }> = ({ texto, tam = 84, color = paleta.grafito, contorno = false }) => (
  <div style={{ fontSize: tam, fontWeight: 800, lineHeight: 1.15, letterSpacing: "-0.02em", color, textAlign: "center" }}>
    {texto.split(/(\[[^\]]+\])/).filter(Boolean).map((t, n) =>
      t.startsWith("[") ? (
        <span key={n} style={{ display: "inline-block", color: brand.white, backgroundColor: paleta.verdeWays, borderRadius: 14, padding: "0px 20px 8px", margin: "0 4px", rotate: "-1.5deg" }}>
          {t.slice(1, -1)}
        </span>
      ) : (
        <span key={n} style={{ whiteSpace: "pre", WebkitTextStroke: contorno ? `3px ${paleta.grafito}` : undefined, paintOrder: "stroke fill" }}>
          {t}
        </span>
      ),
    )}
  </div>
);

/** Entrada y salida estándar: fundido con desplazamiento corto, sin rebote. */
const useEntrada = (dur: number, desde = 0) => {
  const f = useCurrentFrame() - desde;
  const e = interpolate(f, [0, 14], [0, 1], { ...clamp, easing: salida });
  const sal = interpolate(f, [dur - 10, dur], [1, 0], { ...clamp, easing: Easing.in(Easing.cubic) });
  return { o: Math.min(e, sal), y: (1 - e) * 26 };
};

const Frase: React.FC<{ texto: string; dur: number; top?: number; tam?: number }> = ({ texto, dur, top = 300, tam }) => {
  const { o, y } = useEntrada(dur);
  return (
    <div style={{ position: "absolute", top, left: 120, right: 120, opacity: o, translate: `0px ${y}px` }}>
      <Titular texto={texto} tam={tam} />
    </div>
  );
};

/* ------------------------------------------------------------------ *
 * Escena del Camino: la línea y los peregrinos que se van sumando
 * ------------------------------------------------------------------ */

const SUELO = 960;
/** Cuándo entra cada peregrino (s) y dónde se para (x). */
const LLEGADAS = [0.2, 2.6, 3.9, 5.2, 6.5, 7.8, 9.1].map((t, i) => ({ t, x: 1600 - i * 215, esc: [1.4, 1.3, 1.45, 1.25, 1.38, 1.3, 1.42][i], baston: i % 3 !== 1 }));
const VEL = 420; // px/s

const estadoPeregrino = (i: number, seg: number) => {
  const { t, x } = LLEGADAS[i];
  const dt = seg - t;
  if (dt < 0) return null;
  const recorrido = x + 120;
  const dur = recorrido / VEL;
  const avance = Math.min(1, dt / dur);
  const px = -120 + recorrido * avance;
  // frena los últimos 0,35 s para no pararse en seco
  const anda = interpolate(dt, [dur - 0.35, dur], [1, 0], clamp);
  return { px, anda, fase: dt * 8 + i * 1.3 };
};

const Camino: React.FC<{ desde: number; aplauso?: [number, number]; lineaDesde?: number }> = ({ desde, aplauso, lineaDesde = 0 }) => {
  const f = useCurrentFrame() + desde;
  const seg = f / FPS;
  const linea = interpolate(seg, [lineaDesde, lineaDesde + 1.4], [0, 1], { ...clamp, easing: salida });
  const ap = aplauso ? Math.min(interpolate(seg, [aplauso[0], aplauso[0] + 0.3], [0, 1], clamp), interpolate(seg, [aplauso[1] - 0.3, aplauso[1]], [1, 0], clamp)) : 0;
  return (
    <AbsoluteFill>
      <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
        <line x1={0} y1={SUELO + 2} x2={W * linea} y2={SUELO + 2} stroke={paleta.sendero} strokeWidth={5} strokeLinecap="round" strokeDasharray="2 18" />
      </svg>
      {LLEGADAS.map((_, i) => {
        const e = estadoPeregrino(i, seg);
        if (!e) return null;
        return <Peregrino key={i} x={e.px} y={SUELO} esc={LLEGADAS[i].esc} baston={LLEGADAS[i].baston} fase={e.fase + (ap ? seg * 4 + i * 0.7 : 0)} anda={e.anda * (1 - ap)} aplaude={ap} />;
      })}
    </AbsoluteFill>
  );
};

/* ------------------------------------------------------------------ *
 * Reseñas reales (las mismas del vídeo de Canva)
 * ------------------------------------------------------------------ */

const RESENAS = [
  { texto: "«La organización, cuidado, amor de esta empresa se sienta en cada momento.»", firma: "Eugenia · Trustpilot" },
  { texto: "“Thank you to team SW for giving us a lifetime memory.”", firma: "Tripadvisor" },
  { texto: "«Ogni volta che abbiamo avuto bisogno di aiuto, ci hanno risposto presto. […] Non dimenticheremo questa avventura mai!»", firma: "Alberto · Google" },
  { texto: "“Sehr gute und professionelle Organisation.”", firma: "Kai · Google" },
  { texto: "«Profissionalismo e disponibilidade. […] Foram incansáveis.»", firma: "Alexandra · Trustpilot" },
  { texto: "«Fue la experiencia más extraordinaria de mi vida.»", firma: "Johana · Google" },
];

const Estrella: React.FC<{ tam: number; color: string }> = ({ tam, color }) => (
  <svg width={tam} height={tam} viewBox="0 0 24 24">
    <path d="M12 2.5l2.9 6.1 6.6.8-4.9 4.6 1.3 6.6L12 17.3l-5.9 3.3 1.3-6.6-4.9-4.6 6.6-.8z" fill={color} />
  </svg>
);

const Resena: React.FC<{ r: (typeof RESENAS)[number]; dur: number }> = ({ r, dur }) => {
  const { o, y } = useEntrada(dur);
  return (
    <div style={{ position: "absolute", top: 150, left: 0, right: 0, display: "flex", justifyContent: "center", opacity: o, translate: `0px ${y}px` }}>
      <div style={{ width: 1360, backgroundColor: brand.white, borderRadius: 22, boxShadow: "0 8px 32px rgba(46, 46, 45, 0.12)", padding: "40px 56px 44px", display: "flex", flexDirection: "column", gap: 18 }}>
        <div style={{ display: "flex", gap: 6 }}>
          {[0, 1, 2, 3, 4].map((k) => (
            <Estrella key={k} tam={44} color={paleta.verdeWays} />
          ))}
        </div>
        <div style={{ fontSize: 52, fontWeight: 600, lineHeight: 1.3, color: paleta.grafito }}>{r.texto}</div>
        <div style={{ fontSize: 30, fontWeight: 500, color: paleta.gris }}>{r.firma}</div>
      </div>
    </div>
  );
};

/* ------------------------------------------------------------------ *
 * Fotos y vídeos
 * ------------------------------------------------------------------ */

const Foto: React.FC<{ src: string; dur: number; pos?: string }> = ({ src, dur, pos = "50% 40%" }) => {
  const f = useCurrentFrame();
  const z = interpolate(f, [0, dur], [1.03, 1.1]);
  return (
    <AbsoluteFill style={{ overflow: "hidden" }}>
      <Img src={staticFile(src)} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: pos, scale: String(z) }} />
    </AbsoluteFill>
  );
};

/** Clip vertical de móvil en ventana redondeada (pequeño, para que no se vea pixelado). */
const Ventana: React.FC<{ src: string; x: number; w: number; dur: number; retraso?: number; desde?: number; arriba?: number }> = ({ src, x, w, dur, retraso = 0, desde = 0, arriba }) => {
  const f = useCurrentFrame() - retraso;
  const e = interpolate(f, [0, 16], [0, 1], { ...clamp, easing: salida });
  const sal = interpolate(f, [dur - retraso - 10, dur - retraso], [1, 0], clamp);
  const h = (w * 16) / 9;
  return (
    <div
      style={{
        position: "absolute",
        left: x,
        top: arriba ?? (H - h) / 2 - 30,
        width: w,
        height: h,
        borderRadius: 28,
        overflow: "hidden",
        boxShadow: "0 8px 32px rgba(46, 46, 45, 0.18)",
        border: `6px solid ${brand.white}`,
        opacity: Math.min(e, sal),
        translate: `0px ${(1 - e) * 30}px`,
      }}
    >
      {f >= 0 ? (
        src.endsWith(".jpg") ? (
          <Img src={staticFile(src)} style={{ width: "100%", height: "100%", objectFit: "cover", scale: String(1.02 + f * 0.0006) }} />
        ) : (
          <OffthreadVideo src={staticFile(src)} muted trimBefore={desde} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
        )
      ) : null}
    </div>
  );
};

/** Fondo de las ventanas: brote muy suave con nieve verde cayendo. */
const Nieve: React.FC<{ n?: number; color?: string; opacidad?: number }> = ({ n = 46, color = paleta.verdeWays, opacidad = 0.35 }) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      {Array.from({ length: n }).map((_, i) => {
        const semilla = (i * 9301 + 49297) % 233280;
        const r = semilla / 233280;
        const x = (r * 1.7 * W + i * 137) % W;
        const vel = 0.9 + ((i * 7) % 10) / 10;
        const tam = 6 + ((i * 13) % 9);
        const y = ((f * vel * 1.6 + i * 97) % (H + 40)) - 20;
        const deriva = Math.sin((f + i * 20) / 40) * 14;
        return <div key={i} style={{ position: "absolute", left: x + deriva, top: y, width: tam, height: tam, borderRadius: "50%", backgroundColor: color, opacity: opacidad }} />;
      })}
    </AbsoluteFill>
  );
};

/* ------------------------------------------------------------------ *
 * Árbol: el Camino dibuja un árbol de Navidad y los peregrinos lo llenan
 * ------------------------------------------------------------------ */

const ARBOL: [number, number][] = [
  [600, 800],
  [1320, 720],
  [690, 630],
  [1230, 550],
  [780, 470],
  [1140, 390],
  [870, 310],
  [1050, 240],
  [960, 190],
];
const largo = (pts: [number, number][]) => pts.slice(1).reduce((a, p, i) => a + Math.hypot(p[0] - pts[i][0], p[1] - pts[i][1]), 0);
const LARGO = largo(ARBOL);
const puntoEn = (frac: number): [number, number] => {
  let d = frac * LARGO;
  for (let i = 1; i < ARBOL.length; i++) {
    const [ax, ay] = ARBOL[i - 1];
    const [bx, by] = ARBOL[i];
    const l = Math.hypot(bx - ax, by - ay);
    if (d <= l) return [ax + ((bx - ax) * d) / l, ay + ((by - ay) * d) / l];
    d -= l;
  }
  return ARBOL[ARBOL.length - 1];
};

const Arbol: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  const seg = f / FPS;
  const dib = interpolate(seg, [0, 1.6], [0, 1], { ...clamp, easing: salida });
  const estrella = interpolate(seg, [1.5, 2.1], [0, 1], { ...clamp, easing: salida });
  const brillo = 0.5 + 0.5 * Math.sin(seg * 3);
  const salidaTodo = interpolate(f, [dur - 10, dur], [1, 0], clamp);
  const N = 9;
  return (
    <AbsoluteFill style={{ opacity: salidaTodo }}>
      <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
        <polyline
          points={ARBOL.map((p) => p.join(",")).join(" ")}
          fill="none"
          stroke={paleta.sendero}
          strokeWidth={9}
          strokeLinecap="round"
          strokeLinejoin="round"
          strokeDasharray={`${LARGO * dib} ${LARGO}`}
        />
        {Array.from({ length: 22 }).map((_, k) => {
          const fr = (k + 0.5) / 22;
          if (dib < fr) return null;
          const [lx, ly] = puntoEn(fr);
          const parp = 0.55 + 0.45 * Math.sin(seg * 4 + k * 1.7);
          return <circle key={k} cx={lx} cy={ly + 12} r={8} fill={k % 2 ? paleta.verdeWays : paleta.sendero} opacity={parp} />;
        })}
        {/* tronco */}
        <line x1={960} y1={812} x2={960} y2={860} stroke={paleta.sendero} strokeWidth={14} strokeLinecap="round" opacity={dib} />
      </svg>
      {Array.from({ length: N }).map((_, i) => {
        const frac = 0.03 + (i / (N - 1)) * 0.86;
        if (dib < frac) return null;
        const [x, y] = puntoEn(frac);
        const t = seg - frac * 1.6;
        const e = interpolate(t, [0, 0.35], [0, 1], { ...clamp, easing: salida });
        return <Peregrino key={i} x={x} y={y + 8 - (1 - e) * 16} esc={0.72 - frac * 0.22} fase={seg * 5 + i} anda={0.35} opacidad={e} />;
      })}
      <div
        style={{
          position: "absolute",
          left: 960 - 60,
          top: 92,
          width: 120,
          height: 120,
          opacity: estrella,
          scale: String(0.85 + 0.15 * estrella),
          filter: `drop-shadow(0 0 ${18 + brillo * 18}px rgba(122,166,6,${0.35 + brillo * 0.25}))`,
        }}
      >
        <Img src={staticFile("logo/isotipo-verde.png")} style={{ width: "100%", height: "100%", objectFit: "contain" }} />
      </div>
      <Sequence from={s(1.9)}>
        <div style={{ position: "absolute", top: 900, left: 0, right: 0 }}>
          <Entrada>
            <Titular texto="Gracias por hacer [cada Camino] posible" tam={64} />
          </Entrada>
        </div>
      </Sequence>
    </AbsoluteFill>
  );
};

const Entrada: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const f = useCurrentFrame();
  const e = interpolate(f, [0, 14], [0, 1], { ...clamp, easing: salida });
  return <div style={{ opacity: e, translate: `0px ${(1 - e) * 24}px` }}>{children}</div>;
};

/* ------------------------------------------------------------------ *
 * Cierre: logo verde sobre blanco
 * ------------------------------------------------------------------ */

const Cierre: React.FC = () => {
  const f = useCurrentFrame();
  const e = interpolate(f, [0, 18], [0, 1], { ...clamp, easing: salida });
  const t = interpolate(f, [14, 30], [0, 1], { ...clamp, easing: salida });
  return (
    <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", gap: 40 }}>
      <Img src={staticFile("logo/santiago-ways-verde.png")} style={{ height: 150, opacity: e, translate: `0px ${(1 - e) * 20}px` }} />
      <div style={{ fontSize: 40, fontWeight: 700, color: paleta.sendero, opacity: t, translate: `0px ${(1 - t) * 16}px` }}>Feliz Navidad y feliz 2027</div>
    </AbsoluteFill>
  );
};

/* ------------------------------------------------------------------ *
 * Montaje
 * ------------------------------------------------------------------ */

/** Tramo con fundido de entrada a blanco, para los cambios de bloque. */
const Fundido: React.FC<{ dur: number; children: React.ReactNode; entra?: number; sale?: number }> = ({ dur, children, entra = 8, sale = 8 }) => {
  const f = useCurrentFrame();
  const o = Math.min(interpolate(f, [0, entra], [0, 1], clamp), interpolate(f, [dur - sale, dur], [1, 0], clamp));
  return <AbsoluteFill style={{ opacity: o }}>{children}</AbsoluteFill>;
};

/** Peregrinos de verdad: clientes y Camino. Duración en segundos; los .mp4 son vídeo. */
const FOTOS: { src: string; seg: number; pos?: string; desde?: number }[] = [
  { src: "s2/b/pareja-sendero.mp4", seg: 1.0 },
  { src: "navidad/cli-95.jpg", seg: 0.8 },
  { src: "navidad/fuente.mp4", seg: 1.1 },
  { src: "navidad/cli-203.jpg", seg: 0.8, pos: "50% 35%" },
  { src: "xacobeo/stock/bosque-peregrinos.mp4", seg: 1.0 },
  { src: "navidad/cli-44.jpg", seg: 0.8 },
  { src: "navidad/cli-78.jpg", seg: 0.8 },
];

/** Concha blanca pequeña arriba a la derecha, sobre foto o vídeo (brandbook). */
const ConchaBlanca: React.FC = () => (
  <Img src={staticFile("logo/isotipo-verde.png")} style={{ position: "absolute", top: 56, right: 64, height: 72, filter: "brightness(0) invert(1) drop-shadow(0 2px 8px rgba(46,46,45,0.35))" }} />
);

export const GraciasEquipo: React.FC = () => {
  const T = {
    titulo: [0, 2.6],
    resenas: [2.6, 10.4],
    consigues: [10.4, 12.2],
    fotos: [12.2, 18.5],
    aplauso: [18.5, 20.0],
    equipo1: [20.0, 24.5],
    equipo2: [24.5, 29.0],
    fiestas: [29.0, 31.0],
    grupo: [31.0, 38.0],
    arbol: [38.0, 41.9],
    cierre: [41.9, 44.86],
  } as const;
  const seq = (k: keyof typeof T) => ({ from: s(T[k][0]), durationInFrames: s(T[k][1]) - s(T[k][0]) });
  const dur = (k: keyof typeof T) => s(T[k][1]) - s(T[k][0]);
  const resDur = s(1.3);
  const fotoIni = FOTOS.map((_, i) => s(FOTOS.slice(0, i).reduce((a, p) => a + p.seg, 0)));

  return (
    <AbsoluteFill style={{ backgroundColor: brand.white, fontFamily: "Montserrat, sans-serif" }}>
      <Audio src={staticFile("navidad/audio.m4a")} />

      {/* 1. Pregunta y el primer peregrino echando a andar */}
      <Sequence {...seq("titulo")} name="Pregunta">
        <Frase texto="¿Cuántos [sueños] puedes llegar a cumplir?" dur={dur("titulo")} top={300} />
      </Sequence>

      {/* 2. Reseñas: con cada una se suma un peregrino al Camino */}
      {RESENAS.map((r, i) => (
        <Sequence key={i} from={s(T.resenas[0]) + i * resDur} durationInFrames={resDur} name={`Reseña ${i + 1}`}>
          <Resena r={r} dur={resDur} />
        </Sequence>
      ))}

      {/* 3. Consigues que esto pase */}
      <Sequence {...seq("consigues")} name="Consigues">
        <Frase texto="Consigues que [esto pase]" dur={dur("consigues")} top={330} />
      </Sequence>

      {/* El Camino vive debajo de los bloques 1 a 3 */}
      <Sequence from={0} durationInFrames={s(T.consigues[1])} name="Camino">
        <Camino desde={0} />
      </Sequence>

      {/* 4. Peregrinos de verdad */}
      <Sequence {...seq("fotos")} name="Fotos">
        {FOTOS.map((p, i) => {
          const d = (i === FOTOS.length - 1 ? dur("fotos") : fotoIni[i + 1]) - fotoIni[i];
          return (
            <Sequence key={i} from={fotoIni[i]} durationInFrames={d}>
              {p.src.endsWith(".mp4") ? (
                <AbsoluteFill>
                  <OffthreadVideo src={staticFile(p.src)} muted style={{ width: "100%", height: "100%", objectFit: "cover" }} />
                </AbsoluteFill>
              ) : (
                <Foto src={p.src} pos={p.pos} dur={d} />
              )}
            </Sequence>
          );
        })}
        <ConchaBlanca />
      </Sequence>

      {/* 5. Aplauso: los peregrinos se paran y aplauden */}
      <Sequence {...seq("aplauso")} name="Aplauso">
        <Fundido dur={dur("aplauso")} sale={4}>
          <AbsoluteFill style={{ backgroundColor: paleta.brote }} />
          <Nieve />
          <Frase texto="Así que mereces un [gran aplauso]" dur={dur("aplauso") + 20} top={96} tam={72} />
          <Ventana src="navidad/aplauso-puerta.mp4" x={(W - 400) / 2} w={400} dur={dur("aplauso") + 20} arriba={250} />
        </Fundido>
      </Sequence>

      {/* 6. El equipo, en ventanas (los vídeos de móvil son pequeños) */}
      <Sequence {...seq("equipo1")} name="Equipo 1">
        <Fundido dur={dur("equipo1")} entra={4} sale={1}>
          <AbsoluteFill style={{ backgroundColor: paleta.brote }} />
          <Nieve />
          <Frase texto="Por los momentos [vividos]" dur={dur("equipo1") + 20} top={96} tam={72} />
          {/* la carrera de las empresas, en polaroids que caen una a una */}
          <Polaroid src="navidad/carrera-corriendo.jpg" desde={s(0.1)} giro={-6} dx={-560} dy={0} ancho={520} top={250} aspecto="4 / 3" />
          <Polaroid src="navidad/webinar-v.jpg" desde={s(0.7)} giro={4} dx={-120} dy={0} ancho={360} top={270} aspecto="3 / 4" pos="50% 40%" />
          <Polaroid src="navidad/carrera-amigas.jpg" desde={s(1.3)} giro={5} dx={570} dy={0} ancho={520} top={240} aspecto="4 / 3" pos="50% 30%" />
          <Polaroid src="navidad/aenaga.jpg" desde={s(1.9)} giro={-3} dx={420} dy={0} ancho={560} top={620} aspecto="16 / 9" pos="82% 40%" />
          <Polaroid src="navidad/webinar-h.jpg" desde={s(2.5)} giro={3} dx={-470} dy={0} ancho={520} top={600} aspecto="4 / 3" pos="50% 60%" />
          <Polaroid src="navidad/carrera-grupo.jpg" desde={s(3.1)} giro={-1.5} dx={0} dy={0} ancho={700} top={380} aspecto="4 / 3" />
        </Fundido>
      </Sequence>
      <Sequence {...seq("equipo2")} name="Equipo 2">
        <Fundido dur={dur("equipo2")} entra={1} sale={8}>
          <AbsoluteFill style={{ backgroundColor: paleta.brote }} />
          <Nieve />
          <Frase texto="y los que viviremos en la [nueva oficina]" dur={dur("equipo2")} top={96} tam={72} />
          <Ventana src="navidad/recepcion-cinta.jpg" x={310} w={400} dur={dur("equipo2")} retraso={6} arriba={250} />
          <Ventana src="navidad/cinta.mp4" x={760} w={400} dur={dur("equipo2")} arriba={250} />
          <Ventana src="navidad/brindis.mp4" x={1210} w={400} dur={dur("equipo2")} retraso={10} arriba={250} />
        </Fundido>
      </Sequence>

      {/* 7. Durante estas fiestas y siempre */}
      <Sequence {...seq("fiestas")} name="Fiestas">
        <Nieve n={60} opacidad={0.5} />
        <Frase texto="Durante estas fiestas [y siempre]" dur={dur("fiestas")} top={440} />
      </Sequence>

      {/* 8. Todo el equipo */}
      <Sequence {...seq("grupo")} name="Grupo">
        <Fundido dur={dur("grupo")} entra={1} sale={10}>
          <GrupoEquipo dur={dur("grupo")} />
        </Fundido>
        <Audio src={staticFile("sfx/click.wav")} volume={0.6 * EFECTOS} />
        <Sequence from={POLA[0]}>
          <Audio src={staticFile("sfx/click.wav")} volume={0.6 * EFECTOS} />
        </Sequence>
        <Sequence from={POLA[1]}>
          <Audio src={staticFile("sfx/click.wav")} volume={0.6 * EFECTOS} />
        </Sequence>
        <Sequence from={POLA[2]}>
          <Audio src={staticFile("sfx/click.wav")} volume={0.6 * EFECTOS} />
        </Sequence>
      </Sequence>

      {/* 9. El árbol que dibuja el Camino */}
      <Sequence {...seq("arbol")} name="Árbol">
        <Nieve n={40} opacidad={0.3} />
        <Arbol dur={dur("arbol")} />
      </Sequence>

      {/* 10. Cierre */}
      <Sequence {...seq("cierre")} name="Cierre">
        <Cierre />
      </Sequence>
    </AbsoluteFill>
  );
};

/** Momentos (en fotogramas desde el inicio del bloque del grupo) en que se "dispara" cada foto del equipo. */
const POLA = [s(3.0), s(4.1), s(5.2)];

/** Foto del equipo como polaroid: fogonazo, cae girada y se revela. */
const Polaroid: React.FC<{ src: string; desde: number; giro: number; dx: number; dy: number; ancho?: number; top?: number; aspecto?: string; pos?: string }> = ({ src, desde, giro, dx, dy, ancho = 1060, top = 150, aspecto = "16 / 9", pos = "50% 50%" }) => {
  const f = useCurrentFrame() - desde;
  if (f < 0) return null;
  const e = interpolate(f, [0, 16], [0, 1], { ...clamp, easing: salida });
  const rev = interpolate(f, [2, 34], [0, 1], { ...clamp, easing: salida });
  return (
    <div
      style={{
        position: "absolute",
        left: (W - ancho) / 2 + dx,
        top: top + dy - (1 - e) * 60,
        width: ancho,
        backgroundColor: brand.white,
        padding: `${ancho * 0.025}px ${ancho * 0.025}px ${ancho * 0.09}px`,
        borderRadius: 6,
        boxShadow: "0 18px 48px rgba(46, 46, 45, 0.30)",
        rotate: `${giro * e + (1 - e) * giro * 2}deg`,
        scale: String(1.08 - 0.08 * e),
        opacity: e,
      }}
    >
      <div style={{ width: "100%", aspectRatio: aspecto, overflow: "hidden", backgroundColor: paleta.niebla }}>
        <Img
          src={staticFile(src)}
          style={{
            width: "100%",
            height: "100%",
            objectFit: "cover",
            objectPosition: pos,
            filter: `saturate(${0.1 + 0.9 * rev}) contrast(${0.5 + 0.5 * rev}) brightness(${1.7 - 0.7 * rev}) sepia(${0.4 * (1 - rev)})`,
          }}
        />
      </div>
    </div>
  );
};

const GrupoEquipo: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  const z = interpolate(f, [0, dur], [1.0, 1.08]);
  const t = Math.min(interpolate(f, [s(1.4), s(1.4) + 14], [0, 1], { ...clamp, easing: salida }), interpolate(f, [POLA[0] - 8, POLA[0]], [1, 0], clamp));
  // cámara de fotos: fogonazo y la foto que se revela (de lavada y clara a color pleno)
  const flash = interpolate(f, [0, 2, 12], [1, 1, 0], clamp);
  const rev = interpolate(f, [4, 40], [0, 1], { ...clamp, easing: salida });
  const marco = interpolate(f, [30, 46], [1, 0], { ...clamp, easing: salida });
  const apartado = interpolate(f, [POLA[0], POLA[0] + 14], [0, 1], { ...clamp, easing: salida });
  const flash2 = (d: number) => interpolate(f, [d, d + 1, d + 9], [0, 0.9, 0], clamp);
  const filtro = `saturate(${0.15 + 0.85 * rev}) contrast(${0.55 + 0.45 * rev}) brightness(${1.6 - 0.6 * rev}) sepia(${0.35 * (1 - rev)})`;
  return (
    <AbsoluteFill style={{ overflow: "hidden", backgroundColor: brand.white }}>
      <AbsoluteFill style={{ padding: `${marco * 44}px ${marco * 44}px ${marco * 150}px`, backgroundColor: brand.white }}>
        <div style={{ width: "100%", height: "100%", overflow: "hidden", borderRadius: marco * 6 }}>
          <OffthreadVideo src={staticFile("navidad/grupo.mp4")} muted style={{ width: "100%", height: "100%", objectFit: "cover", scale: String(z), filter: filtro }} />
        </div>
      </AbsoluteFill>
      {/* al llegar las polaroids, el vídeo se aparta: desenfocado y algo más claro */}
      <AbsoluteFill style={{ backdropFilter: `blur(${apartado * 14}px)`, backgroundColor: `rgba(250, 255, 238, ${apartado * 0.35})` }} />
      <Nieve n={50} color={brand.white} opacidad={0.7} />
      <Polaroid src="navidad/inauguracion.jpg" desde={POLA[0]} giro={2.5} dx={0} dy={20} ancho={1000} aspecto="950 / 394" />
      <Polaroid src="navidad/equipo-foto1.jpg" desde={POLA[1]} giro={-3} dx={-130} dy={-10} ancho={980} />
      <Polaroid src="navidad/equipo-foto2.jpg" desde={POLA[2]} giro={4} dx={140} dy={40} ancho={980} />
      <ConchaBlanca />
      <AbsoluteFill style={{ backgroundColor: brand.white, opacity: Math.max(flash, flash2(POLA[0]), flash2(POLA[1]), flash2(POLA[2])) }} />
      <div style={{ position: "absolute", top: 90, left: 0, right: 0, opacity: t, translate: `0px ${(1 - t) * 24}px` }}>
        <Titular texto="Gracias, [equipo]" tam={96} color={brand.white} contorno />
      </div>
    </AbsoluteFill>
  );
};

export const ComposicionGraciasEquipo: React.FC = () => (
  <Composition id="GraciasEquipo" component={GraciasEquipo} durationInFrames={TOTAL} fps={FPS} width={W} height={H} />
);
