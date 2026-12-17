import "../fuentes";
import React from "react";
import { AbsoluteFill, Audio, Composition, Easing, Img, interpolate, OffthreadVideo, Sequence, staticFile, useCurrentFrame } from "remotion";
import { brand, EFECTOS, easeOut, paleta } from "../brand/theme";

/**
 * Vídeo de Navidad de agradecimiento al equipo (diciembre de 2026).
 * El vídeo es un Camino: un peregrino dibujado (con gorro de Navidad) recorre
 * un paisaje verde de principio a fin; con cada reseña se le suma un compañero,
 * los mojones van contando los kilómetros y, en cada tramo, aparecen los
 * recuerdos (clientes, el equipo de growth haciendo el Camino, la carrera, la
 * nueva oficina, la foto de grupo). Llegan a Santiago en el km 0: "Buen Camino,
 * gracias por acompañarnos".
 * Música: la del vídeo de Canva "¿Cuántos sueños crees que puedes cumplir?",
 * alargada a 85 s repitiendo su parte tranquila; el aplauso real del equipo
 * cae en el segundo 60. Brandbook 2027: Montserrat, minúscula de frase,
 * subrayado SW, blanco y verdes, concha blanca sobre foto, logo verde al cierre.
 */

const FPS = 30;
const TOTAL = Math.round(84.94 * FPS);
const W = 1920;
const H = 1080;
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const salida = Easing.bezier(...easeOut);
const s = (seg: number) => Math.round(seg * FPS);

/** Tramos del vídeo, en segundos. */
const T = {
  titulo: [0, 4.5],
  resenas: [4.5, 13.5],
  consigues: [13.5, 16.5],
  clientes: [16.5, 25.5],
  growth: [25.5, 33.5],
  vividos: [33.5, 42.5],
  oficina: [42.5, 52.0],
  grupo: [52.0, 60.0],
  aplauso: [60.0, 69.0],
  fiestas: [69.0, 73.5],
  llegada: [73.5, 80.6],
  cierre: [80.6, 84.94],
} as const;
type Tramo = keyof typeof T;

/* ------------------------------------------------------------------ *
 * La marcha: cuánto avanza el Camino en cada fotograma
 * ------------------------------------------------------------------ */

const VEL = 250; // px/s del suelo
/** 1 andando, 0 parados: arrancan, se paran a aplaudir y se paran al llegar a Santiago. */
const marcha = (seg: number) =>
  Math.min(
    interpolate(seg, [0.6, 1.4], [0, 1], clamp),
    interpolate(seg, [59.3, 60.1, 68.7, 69.4], [1, 0, 0, 1], clamp),
    interpolate(seg, [76.0, 77.2], [1, 0], clamp),
  );
const DIST: number[] = [0];
for (let f = 1; f <= TOTAL + 2; f++) DIST.push(DIST[f - 1] + (marcha((f - 1) / FPS) * VEL) / FPS);
const dist = (f: number) => DIST[Math.max(0, Math.min(DIST.length - 1, Math.round(f)))];
const distEn = (seg: number) => dist(seg * FPS);

/** Aplausos: en el aplauso real del audio y al llegar a Santiago. */
const aplausoEn = (seg: number) => Math.max(interpolate(seg, [60.1, 60.4, 68.4, 68.8], [0, 1, 1, 0], clamp), interpolate(seg, [77.5, 77.8, 79.8, 80.2], [0, 1, 1, 0], clamp));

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


const Entrada: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const f = useCurrentFrame();
  const e = interpolate(f, [0, 14], [0, 1], { ...clamp, easing: salida });
  return <div style={{ opacity: e, translate: `0px ${(1 - e) * 24}px` }}>{children}</div>;
};


/* ------------------------------------------------------------------ *
 * El paisaje del Camino
 * ------------------------------------------------------------------ */

const SUELO = 860; // donde empieza la tierra
const SENDA = [900, 976]; // la senda por la que andan

const altura = (wx: number, base: number, amp: number, per: number, semilla: number) => base - amp * (0.6 * Math.sin(wx / per + semilla) + 0.4 * Math.sin(wx / (per * 0.43) + semilla * 2.1));
const colina = (off: number, base: number, amp: number, per: number, semilla: number) => {
  let d = `M 0 ${H}`;
  for (let x = 0; x <= W + 24; x += 24) d += ` L ${x} ${altura(x + off, base, amp, per, semilla).toFixed(1)}`;
  return `${d} L ${W + 24} ${H} Z`;
};
const azar = (n: number) => {
  const v = Math.sin(n * 127.1 + 311.7) * 43758.5453;
  return v - Math.floor(v);
};

/** Pino de verde sendero con nieve en las puntas. */
const Pino: React.FC<{ x: number; y: number; alto: number }> = ({ x, y, alto }) => {
  const a = alto;
  const capa = (k: number) => {
    const top = y - a + k * a * 0.26;
    const ancho = a * (0.28 + k * 0.12);
    return `${x},${top} ${x - ancho},${top + a * 0.42} ${x + ancho},${top + a * 0.42}`;
  };
  return (
    <g>
      <rect x={x - a * 0.05} y={y - a * 0.12} width={a * 0.1} height={a * 0.16} fill={paleta.sendero} />
      {[0, 1, 2].map((k) => (
        <polygon key={k} points={capa(k)} fill={paleta.sendero} />
      ))}
      <polygon points={`${x},${y - a} ${x - a * 0.1},${y - a * 0.86} ${x + a * 0.1},${y - a * 0.86}`} fill={brand.white} />
    </g>
  );
};

/** Mojón del Camino: piedra clara con la concha blanca sobre verde sendero y los km. */
const Mojon: React.FC<{ x: number; km: number }> = ({ x, km }) => (
  <div style={{ position: "absolute", left: x - 60, top: SENDA[0] - 168, width: 120, height: 172, backgroundColor: paleta.niebla, borderRadius: "16px 16px 4px 4px", boxShadow: "0 8px 32px rgba(46, 46, 45, 0.12)", display: "flex", flexDirection: "column", alignItems: "center", paddingTop: 14, gap: 12 }}>
    <div style={{ width: 70, height: 70, borderRadius: 8, backgroundColor: paleta.sendero, display: "flex", alignItems: "center", justifyContent: "center" }}>
      <Img src={staticFile("logo/isotipo-verde.png")} style={{ height: 50, filter: "brightness(0) invert(1)" }} />
    </div>
    <div style={{ fontSize: 28, fontWeight: 800, color: paleta.grafito, lineHeight: 1, whiteSpace: "nowrap" }}>km {km}</div>
  </div>
);

/** Mojones: en qué segundo pasa cada uno por delante (x 1250) y qué km marca. */
const MOJONES = [
  { t: 2.4, km: 100 },
  { t: 7.2, km: 88 },
  { t: 14.8, km: 72 },
  { t: 21.0, km: 61 },
  { t: 29.0, km: 47 },
  { t: 38.0, km: 33 },
  { t: 47.0, km: 21 },
  { t: 71.6, km: 6 },
];
const PARADA = 77.2; // llegan a Santiago
const CATEDRAL_X = distEn(PARADA) + 1150;
const KM0_X = distEn(PARADA) + 930;

/** Catedral dibujada, en verde sendero con ventanas blancas y nieve en lo alto. */
const Catedral: React.FC<{ x: number; luz: number }> = ({ x, luz }) => {
  const torre = (x0: number) => (
    <g>
      <rect x={x0} y={150} width={130} height={410} />
      <rect x={x0 + 15} y={90} width={100} height={62} />
      <rect x={x0 + 30} y={42} width={70} height={50} />
      <polygon points={`${x0 + 65},-14 ${x0 + 34},42 ${x0 + 96},42`} />
    </g>
  );
  const ventana = (x0: number, y0: number, w: number, h: number) => <path d={`M ${x0} ${y0 + h} L ${x0} ${y0 + w / 2} A ${w / 2} ${w / 2} 0 0 1 ${x0 + w} ${y0 + w / 2} L ${x0 + w} ${y0 + h} Z`} />;
  return (
    <svg viewBox="0 -30 560 600" width={504} height={540} style={{ position: "absolute", left: x, top: SUELO + 20 - 540 + 27, overflow: "visible" }}>
      <g fill={paleta.sendero}>
        {torre(40)}
        {torre(390)}
        <rect x={170} y={262} width={220} height={298} />
        <polygon points="160,266 280,168 400,266" />
        <rect x={255} y={116} width={50} height={60} />
        <polygon points="280,70 252,118 308,118" />
        <rect x={10} y={540} width={540} height={24} rx={4} />
      </g>
      <g fill={brand.white} opacity={0.75 + 0.25 * luz}>
        {ventana(85, 200, 40, 70)}
        {ventana(435, 200, 40, 70)}
        {ventana(85, 320, 40, 70)}
        {ventana(435, 320, 40, 70)}
        {ventana(86, 100, 30, 40)}
        {ventana(446, 100, 30, 40)}
        {ventana(240, 300, 80, 120)}
        {ventana(250, 456, 60, 84)}
        <circle cx={280} cy={226} r={18} />
      </g>
      {/* nieve en las cornisas */}
      <g stroke={brand.white} strokeWidth={6} strokeLinecap="round">
        <line x1={44} y1={150} x2={166} y2={150} />
        <line x1={394} y1={150} x2={516} y2={150} />
        <line x1={58} y1={90} x2={152} y2={90} />
        <line x1={408} y1={90} x2={502} y2={90} />
        <line x1={174} y1={264} x2={386} y2={264} />
      </g>
    </svg>
  );
};

const Paisaje: React.FC = () => {
  const f = useCurrentFrame();
  const seg = f / FPS;
  const d = dist(f);
  const lejos = d * 0.12;
  const medio = d * 0.35;
  const cerca = d * 1.3;
  // pinos sobre las colinas medias
  const PASO = 330;
  const k0 = Math.floor((medio - 200) / PASO);
  const pinos = Array.from({ length: 9 }).map((_, i) => {
    const k = k0 + i;
    if (azar(k) < 0.3) return null;
    const wx = k * PASO + azar(k + 7) * 160;
    const x = wx - medio;
    return <Pino key={k} x={x} y={altura(wx, 772, 42, 180, 1.3) + 6} alto={90 + azar(k + 3) * 60} />;
  });
  // matas del primer plano
  const PASO2 = 720;
  const j0 = Math.floor((cerca - 300) / PASO2);
  const matas = Array.from({ length: 5 }).map((_, i) => {
    const k = j0 + i;
    const x = k * PASO2 + azar(k + 11) * 300 - cerca;
    return <ellipse key={k} cx={x} cy={H + 18} rx={150 + azar(k) * 80} ry={60 + azar(k + 5) * 20} fill={paleta.sendero} opacity={0.9} />;
  });
  const luz = 0.5 + 0.5 * Math.sin(seg * 3);
  return (
    <AbsoluteFill>
      <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
        <defs>
          <linearGradient id="cielo" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0.45" stopColor={brand.white} />
            <stop offset="0.8" stopColor={paleta.brote} />
          </linearGradient>
          <linearGradient id="tierra" x1="0" y1="0" x2="1" y2="1">
            <stop offset="0" stopColor="#7AA606" />
            <stop offset="1" stopColor="#628A04" />
          </linearGradient>
        </defs>
        <rect width={W} height={H} fill="url(#cielo)" />
        <path d={colina(lejos, 660, 64, 260, 0.4)} fill={paleta.verdeWays} opacity={0.16} />
        <path d={colina(medio, 772, 42, 180, 1.3)} fill={paleta.verdeWays} opacity={0.38} />
        {pinos}
      </svg>
      {/* la catedral, que solo asoma al final */}
      {CATEDRAL_X - d < W + 40 ? <Catedral x={CATEDRAL_X - d} luz={luz} /> : null}
      <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
        <rect y={SUELO} width={W} height={H - SUELO} fill="url(#tierra)" />
        <rect y={SENDA[0]} width={W} height={SENDA[1] - SENDA[0]} fill={paleta.brote} />
        <line x1={0} y1={SENDA[0]} x2={W} y2={SENDA[0]} stroke={paleta.sendero} strokeWidth={3} strokeDasharray="4 26" strokeDashoffset={d} opacity={0.5} />
        <line x1={0} y1={SENDA[1]} x2={W} y2={SENDA[1]} stroke={paleta.sendero} strokeWidth={3} strokeDasharray="4 26" strokeDashoffset={d} opacity={0.5} />
      </svg>
      {MOJONES.map((m) => {
        const x = distEn(m.t) + 1250 - d;
        return x > -120 && x < W + 120 ? <Mojon key={m.km} x={x} km={m.km} /> : null;
      })}
      {KM0_X - d < W + 120 ? <Mojon x={KM0_X - d} km={0} /> : null}
      <Peregrinos />
      <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
        {matas}
      </svg>
    </AbsoluteFill>
  );
};

/* ------------------------------------------------------------------ *
 * El grupo: el peregrino y los compañeros que se le suman
 * ------------------------------------------------------------------ */

const LIDER = { x: 560, y: 948, esc: 1.0 };
/** Un compañero por reseña: segundo en que entra y su sitio en el grupo. */
const COMPANEROS = [
  { x: 455, y: 918, esc: 0.84 },
  { x: 405, y: 972, esc: 1.02 },
  { x: 340, y: 918, esc: 0.84 },
  { x: 280, y: 972, esc: 1.02 },
  { x: 215, y: 918, esc: 0.84 },
  { x: 150, y: 972, esc: 1.02 },
].map((c, i) => ({ ...c, t: T.resenas[0] + 0.15 + i * 1.5, baston: i % 3 !== 1 }));
const ALCANCE = 330; // px/s con los que alcanzan al grupo

const Peregrinos: React.FC = () => {
  const f = useCurrentFrame();
  const seg = f / FPS;
  const d = dist(f);
  const m = marcha(seg);
  const ap = aplausoEn(seg);
  const extra = ap > 0 ? seg * 6 : 0;
  const lista: { y: number; el: React.ReactNode }[] = [];
  lista.push({ y: LIDER.y, el: <Peregrino key="lider" x={LIDER.x} y={LIDER.y} esc={LIDER.esc} fase={d / 26 + extra} anda={m * (1 - ap)} aplaude={ap} /> });
  COMPANEROS.forEach((c, i) => {
    const dt = seg - c.t;
    if (dt < 0) return;
    const recorrido = c.x + 160;
    const dur = recorrido / ALCANCE;
    const av = Math.min(1, dt / dur);
    const px = -160 + recorrido * av;
    const anda = av < 1 ? 1 : m;
    const fase = (d + Math.min(dt, dur) * ALCANCE) / 26 + i * 1.3 + extra;
    lista.push({ y: c.y, el: <Peregrino key={i} x={px} y={c.y} esc={c.esc} baston={c.baston} fase={fase} anda={anda * (1 - ap)} aplaude={ap} /> });
  });
  return <>{lista.sort((a, b) => a.y - b.y).map((p) => p.el)}</>;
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
 * Recuerdos: fotos y vídeos en el cielo del Camino
 * ------------------------------------------------------------------ */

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


/** Peregrinos de verdad: clientes y Camino, en una postal grande. */
const CLIENTES: { src: string; pos?: string }[] = [
  { src: "s2/b/pareja-sendero.mp4" },
  { src: "navidad/cli-95.jpg" },
  { src: "navidad/fuente.mp4" },
  { src: "navidad/cli-188.jpg" },
  { src: "navidad/cli-203.jpg", pos: "50% 35%" },
  { src: "xacobeo/stock/bosque-peregrinos.mp4" },
  { src: "navidad/cli-44.jpg" },
  { src: "navidad/cli-37.jpg", pos: "50% 45%" },
  { src: "navidad/cli-78.jpg" },
  { src: "navidad/cli-155.jpg", pos: "50% 40%" },
];

const Postal: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  const e = interpolate(f, [0, 16], [0, 1], { ...clamp, easing: salida });
  const sal = interpolate(f, [dur - 12, dur], [1, 0], clamp);
  const cada = dur / CLIENTES.length;
  return (
    <div
      style={{
        position: "absolute",
        left: 650,
        top: 80,
        width: 1120,
        height: 630,
        borderRadius: 22,
        overflow: "hidden",
        border: `8px solid ${brand.white}`,
        boxShadow: "0 8px 32px rgba(46, 46, 45, 0.12)",
        opacity: Math.min(e, sal),
        translate: `0px ${(1 - e) * 30}px`,
        rotate: `${-1.2 + e * 0.6}deg`,
        backgroundColor: paleta.niebla,
      }}
    >
      {CLIENTES.map((c, i) => {
        const desde = Math.round(i * cada);
        const hasta = Math.round((i + 1) * cada);
        if (f < desde || f >= hasta) return null;
        const z = interpolate(f, [desde, hasta], [1.03, 1.1]);
        return c.src.endsWith(".mp4") ? (
          <Sequence key={i} from={desde} durationInFrames={hasta - desde} layout="none">
            <OffthreadVideo src={staticFile(c.src)} muted style={{ width: "100%", height: "100%", objectFit: "cover", scale: String(z) }} />
          </Sequence>
        ) : (
          <Img key={i} src={staticFile(c.src)} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: c.pos ?? "50% 50%", scale: String(z) }} />
        );
      })}
      <Img src={staticFile("logo/isotipo-verde.png")} style={{ position: "absolute", top: 26, right: 30, height: 58, filter: "brightness(0) invert(1) drop-shadow(0 2px 8px rgba(46,46,45,0.35))" }} />
    </div>
  );
};

/** Nieve verde muy suave, cayendo sobre todo el Camino. */
const Nieve: React.FC<{ n?: number; color?: string; opacidad?: number }> = ({ n = 46, color = paleta.verdeWays, opacidad = 0.35 }) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      {Array.from({ length: n }).map((_, i) => {
        const r = azar(i + 1);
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
 * Cierre: logo verde sobre blanco
 * ------------------------------------------------------------------ */

const Cierre: React.FC = () => {
  const f = useCurrentFrame();
  const fondo = interpolate(f, [0, 14], [0, 1], clamp);
  const e = interpolate(f, [10, 28], [0, 1], { ...clamp, easing: salida });
  const t = interpolate(f, [24, 40], [0, 1], { ...clamp, easing: salida });
  return (
    <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", gap: 40, backgroundColor: `rgba(255,255,255,${fondo})` }}>
      <Img src={staticFile("logo/santiago-ways-verde.png")} style={{ height: 150, opacity: e, translate: `0px ${(1 - e) * 20}px` }} />
      <div style={{ fontSize: 44, fontWeight: 700, color: paleta.sendero, opacity: t, translate: `0px ${(1 - t) * 16}px` }}>Feliz Navidad y feliz 2027</div>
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


/** Concha blanca pequeña arriba a la derecha, sobre foto o vídeo (brandbook). */
const ConchaBlanca: React.FC = () => (
  <Img src={staticFile("logo/isotipo-verde.png")} style={{ position: "absolute", top: 56, right: 64, height: 72, filter: "brightness(0) invert(1) drop-shadow(0 2px 8px rgba(46,46,45,0.35))" }} />
);


/** Efecto de sonido suave en un segundo concreto. */
const Sfx: React.FC<{ en: number; src: string; vol: number }> = ({ en, src, vol }) => (
  <Sequence from={s(en)} durationInFrames={s(3.5)} layout="none">
    <Audio src={staticFile(`sfx/${src}`)} volume={vol * EFECTOS} />
  </Sequence>
);

const Titulo: React.FC<{ texto: string; tramo: Tramo; top?: number; tam?: number; desde?: number }> = ({ texto, tramo, top = 52, tam = 62, desde = 0 }) => (
  <Sequence from={s(T[tramo][0] + desde)} durationInFrames={s(T[tramo][1]) - s(T[tramo][0] + desde)} name={`Título ${tramo}`}>
    <Frase texto={texto} dur={s(T[tramo][1]) - s(T[tramo][0] + desde)} top={top} tam={tam} />
  </Sequence>
);

export const GraciasEquipo: React.FC = () => {
  const seq = (k: Tramo) => ({ from: s(T[k][0]), durationInFrames: s(T[k][1]) - s(T[k][0]) });
  const dur = (k: Tramo) => s(T[k][1]) - s(T[k][0]);
  const resDur = s(1.5);
  const g = s(1.2); // cadencia de las polaroids
  const v = s(1.25);

  // sonidos: pops en los textos, whoosh en los cambios de tramo, papel al caer cada foto, campanillas
  const pops = [0.1, ...RESENAS.map((_, i) => T.resenas[0] + i * 1.5), T.consigues[0], T.growth[0], T.vividos[0], T.oficina[0], T.aplauso[0], T.fiestas[0]];
  const whoosh = [T.clientes[0], T.growth[0], T.vividos[0], T.oficina[0], T.grupo[0]];
  const papel = [...[0, 1, 2, 3, 4, 5].map((i) => T.growth[0] + 0.5 + i * 1.2), ...[0, 1, 2, 3, 4, 5].map((i) => T.vividos[0] + 0.5 + i * 1.25)];

  return (
    <AbsoluteFill style={{ backgroundColor: brand.white, fontFamily: "Montserrat, sans-serif" }}>
      <Audio src={staticFile("navidad/musica-larga.m4a")} />
      {pops.map((t, i) => (
        <Sfx key={`p${i}`} en={t} src="pop.wav" vol={0.45} />
      ))}
      {whoosh.map((t, i) => (
        <Sfx key={`w${i}`} en={t - 0.15} src="whoosh-corto.wav" vol={0.35} />
      ))}
      {papel.map((t, i) => (
        <Sfx key={`pa${i}`} en={t} src="papel.wav" vol={0.5} />
      ))}
      <Sfx en={0.4} src="campanas.wav" vol={0.35} />
      <Sfx en={T.fiestas[0] + 0.1} src="campanas.wav" vol={0.3} />
      <Sfx en={PARADA + 0.1} src="campanas.wav" vol={0.45} />
      <Sfx en={T.llegada[0] + 5.0} src="campanilla.wav" vol={0.3} />

      {/* El Camino entero, de fondo, con el peregrino y su grupo */}
      <Paisaje />
      <Nieve n={40} opacidad={0.22} />

      {/* 1. Pregunta: el peregrino echa a andar */}
      <Titulo texto="¿Cuántos [sueños] puedes llegar a cumplir?" tramo="titulo" top={250} tam={84} />

      {/* 2. Reseñas: con cada una se suma un compañero */}
      {RESENAS.map((r, i) => (
        <Sequence key={i} from={s(T.resenas[0]) + i * resDur} durationInFrames={resDur} name={`Reseña ${i + 1}`}>
          <Resena r={r} dur={resDur} />
        </Sequence>
      ))}

      {/* 3. Consigues que esto pase */}
      <Titulo texto="Consigues que [esto pase]" tramo="consigues" top={280} tam={84} />

      {/* 4. Los peregrinos de verdad, en una postal */}
      <Sequence {...seq("clientes")} name="Clientes">
        <Postal dur={dur("clientes")} />
      </Sequence>

      {/* 5. El equipo de growth haciendo el Camino */}
      <Titulo texto="Y algunos lo [caminamos]" tramo="growth" />
      <Sequence {...seq("growth")} name="Growth">
        <Fundido dur={dur("growth")} entra={1} sale={10}>
          <Polaroid src="navidad/growth-botas.jpg" desde={s(0.5)} giro={-4} dx={150} dy={0} ancho={640} top={170} aspecto="4 / 3" />
          <Polaroid src="navidad/growth-mochila.jpg" desde={s(0.5) + g} giro={3} dx={330} dy={0} ancho={400} top={150} aspecto="3 / 4" pos="50% 40%" />
          <Polaroid src="navidad/growth-burro-mojon.jpg" desde={s(0.5) + 2 * g} giro={-2} dx={20} dy={0} ancho={400} top={160} aspecto="3 / 4" />
          <Polaroid src="navidad/growth-burro.jpg" desde={s(0.5) + 3 * g} giro={5} dx={280} dy={0} ancho={640} top={190} aspecto="4 / 3" pos="55% 50%" />
          <Polaroid src="navidad/growth-descanso.jpg" desde={s(0.5) + 4 * g} giro={-3} dx={120} dy={0} ancho={660} top={175} aspecto="4 / 3" pos="60% 50%" />
          <Polaroid src="navidad/growth-catedral.jpg" desde={s(0.5) + 5 * g} giro={2} dx={210} dy={0} ancho={420} top={140} aspecto="3 / 4" pos="50% 60%" />
        </Fundido>
      </Sequence>

      {/* 6. Los momentos vividos: la carrera de las empresas, el webinar, AENAGA */}
      <Titulo texto="Por los momentos [vividos]" tramo="vividos" />
      <Sequence {...seq("vividos")} name="Vividos">
        <Fundido dur={dur("vividos")} entra={1} sale={10}>
          <Polaroid src="navidad/carrera-corriendo.jpg" desde={s(0.5)} giro={-5} dx={-200} dy={0} ancho={520} top={170} aspecto="4 / 3" />
          <Polaroid src="navidad/webinar-v.jpg" desde={s(0.5) + v} giro={4} dx={300} dy={0} ancho={330} top={150} aspecto="3 / 4" pos="50% 40%" />
          <Polaroid src="navidad/carrera-amigas.jpg" desde={s(0.5) + 2 * v} giro={5} dx={590} dy={0} ancho={480} top={210} aspecto="4 / 3" pos="50% 30%" />
          <Polaroid src="navidad/aenaga.jpg" desde={s(0.5) + 3 * v} giro={-3} dx={420} dy={0} ancho={560} top={380} aspecto="16 / 9" pos="82% 40%" />
          <Polaroid src="navidad/webinar-h.jpg" desde={s(0.5) + 4 * v} giro={3} dx={-260} dy={0} ancho={480} top={330} aspecto="4 / 3" pos="50% 60%" />
          <Polaroid src="navidad/carrera-grupo.jpg" desde={s(0.5) + 5 * v} giro={-1.5} dx={130} dy={0} ancho={620} top={220} aspecto="4 / 3" />
        </Fundido>
      </Sequence>

      {/* 7. La nueva oficina, en ventanas (los vídeos de móvil van pequeños) */}
      <Titulo texto="Y los que viviremos en la [nueva oficina]" tramo="oficina" />
      <Sequence from={s(T.oficina[0])} durationInFrames={s(4.8)} name="Oficina 1">
        <Ventana src="navidad/recepcion-cinta.jpg" x={660} w={290} dur={s(4.8)} arriba={170} />
        <Ventana src="navidad/cinta.mp4" x={1010} w={290} dur={s(4.8)} retraso={6} arriba={170} />
        <Ventana src="navidad/brindis.mp4" x={1360} w={290} dur={s(4.8)} retraso={12} arriba={170} />
      </Sequence>
      <Sequence from={s(T.oficina[0] + 4.8)} durationInFrames={s(T.oficina[1]) - s(T.oficina[0] + 4.8)} name="Oficina 2">
        <Ventana src="navidad/tarta.mp4" x={830} w={290} dur={s(T.oficina[1]) - s(T.oficina[0] + 4.8)} arriba={170} />
        <Ventana src="navidad/llegada.mp4" x={1190} w={290} dur={s(T.oficina[1]) - s(T.oficina[0] + 4.8)} retraso={6} arriba={170} />
      </Sequence>

      {/* 8. Todo el equipo: la foto que se revela y las polaroids */}
      <Sequence {...seq("grupo")} name="Grupo">
        <Fundido dur={dur("grupo")} entra={6} sale={10}>
          <GrupoEquipo dur={dur("grupo")} />
        </Fundido>
        <Audio src={staticFile("sfx/click.wav")} volume={0.6 * EFECTOS} />
        {POLA.map((p) => (
          <Sequence key={p} from={p} layout="none">
            <Audio src={staticFile("sfx/click.wav")} volume={0.6 * EFECTOS} />
            <Sequence from={6} layout="none">
              <Audio src={staticFile("sfx/papel.wav")} volume={0.45 * EFECTOS} />
            </Sequence>
          </Sequence>
        ))}
      </Sequence>

      {/* 9. El aplauso: el grupo se para y aplaude (el aplauso real va en la música) */}
      <Titulo texto="Así que mereces un [gran aplauso]" tramo="aplauso" />
      <Sequence from={s(T.aplauso[0])} durationInFrames={s(6.3)} name="Aplauso">
        <Ventana src="navidad/foto-equipo.mp4" x={660} w={290} dur={s(6.3)} retraso={8} arriba={170} />
        <Ventana src="navidad/aplauso-puerta.mp4" x={1010} w={290} dur={s(6.3)} arriba={170} />
        <Ventana src="navidad/saludo.mp4" x={1360} w={290} dur={s(6.3)} retraso={14} arriba={170} />
      </Sequence>

      {/* 10. Durante estas fiestas y siempre: vuelven a andar, nieva más */}
      <Sequence {...seq("fiestas")} name="Nieve fiestas">
        <Fundido dur={dur("fiestas")} entra={20} sale={20}>
          <Nieve n={50} opacidad={0.3} />
        </Fundido>
      </Sequence>
      <Titulo texto="Durante estas fiestas [y siempre]" tramo="fiestas" top={270} tam={84} />

      {/* 11. Llegada a Santiago, km 0 */}
      <Sequence from={s(PARADA + 0.2)} durationInFrames={s(T.llegada[1]) - s(PARADA + 0.2) + 20} name="Buen Camino">
        <div style={{ position: "absolute", top: 70, left: 0, right: 0 }}>
          <Entrada>
            <Titular texto="Buen [Camino]" tam={128} />
          </Entrada>
        </div>
      </Sequence>
      <Sequence from={s(PARADA + 1.1)} durationInFrames={s(T.llegada[1]) - s(PARADA + 1.1) + 20} name="Gracias">
        <div style={{ position: "absolute", top: 262, left: 0, right: 0 }}>
          <Entrada>
            <Titular texto="Gracias por acompañarnos" tam={60} color={paleta.sendero} />
          </Entrada>
        </div>
      </Sequence>

      {/* 12. Cierre */}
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
