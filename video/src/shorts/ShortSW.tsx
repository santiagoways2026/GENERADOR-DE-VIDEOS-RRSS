import { AbsoluteFill, Audio, Composition, Easing, Img, Interactive, interpolate, OffthreadVideo, Sequence, staticFile, useCurrentFrame } from "remotion";
import "../fuentes";
import { brand, easeOut, fontFamily, format, fps, paleta, EFECTOS } from "../brand/theme";
import datos from "./shorts_sw.json";

/**
 * Plantilla obligatoria de shorts (diciembre de 2026): la del short de
 * Portomarín (docs/referencias/short-portomarin-*.jpg).
 *
 * - Titular de apertura en tarjeta blanca arriba a la izquierda, tres líneas,
 *   la parte clave en placa verde Ways.
 * - Recurso a pantalla completa de lo que se dice, cortes secos.
 * - Cartela de lugar: barra verde sendero con antetítulo y nombre.
 * - Subtítulos de una a tres palabras, la que suena en placa verde Ways.
 * - Sin cartela final.
 *
 * Todo dentro de la zona segura de TikTok/Instagram (CLAUDE.md).
 */

type Palabra = { t: string; en: number; fin: number };
type Plano = { src: string; desde: number; dur: number; en: number; zoom: number };
type Recurso = { src: string; desde: number; dur: number; en: number; velocidad?: number; encuadre?: string; mapa?: boolean };
type Cartela = { en: number; dur: number; principal: string; secundaria: string };
type Short = {
  id: string;
  tituloCaja: string[];
  duracion: number;
  planos: Plano[];
  recursos: Recurso[];
  palabras: Palabra[];
  cartelas: Cartela[];
  tituloDur?: number;
  /** Altura de la línea de subtítulos (centro), en px. */
  subY?: number;
};

const SHORTS = datos as unknown as Short[];
const f = (s: number) => Math.round(s * fps);
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const salida = Easing.bezier(...easeOut);

// Zona segura (CLAUDE.md): arriba 219, lados 85-1018; los gráficos con margen 96 y arriba 230.
const IZQ = 96;
const ARRIBA = 240;

export const ShortSW: React.FC<{ id: string }> = ({ id }) => {
  const d = SHORTS.find((s) => s.id === id)!;
  const durTit = d.tituloDur ?? 3.0;
  return (
    <AbsoluteFill style={{ backgroundColor: paleta.grafito, fontFamily }}>
      {d.planos.map((p, i) => (
        <Sequence key={`p${i}`} from={f(p.en)} durationInFrames={f(p.en + p.dur) - f(p.en)} name={`Toma ${i + 1}`}>
          <Toma p={p} dur={f(p.en + p.dur) - f(p.en)} />
        </Sequence>
      ))}
      {d.recursos.map((r, i) => (
        <Sequence key={`r${i}`} from={f(r.en)} durationInFrames={f(r.en + r.dur) - f(r.en)} name={`Recurso ${i + 1}`}>
          <RecursoPantalla r={r} dur={f(r.en + r.dur) - f(r.en)} />
        </Sequence>
      ))}
      {d.cartelas.map((c, i) => (
        <Sequence key={`c${i}`} from={f(c.en)} durationInFrames={f(c.dur)} name={`Cartela ${i + 1}`}>
          <CartelaLugar c={c} dur={f(c.dur)} />
        </Sequence>
      ))}
      <Sequence durationInFrames={f(durTit)} name="Titular">
        <Titular lineas={d.tituloCaja} dur={f(durTit)} />
      </Sequence>
      <Subtitulos palabras={d.palabras} desde={durTit} y={d.subY ?? 1290} />
      {/* Efectos discretos: un pop al entrar cada cartela. */}
      {d.cartelas.map((c, i) => (
        <Sequence key={`s${i}`} from={f(c.en)} durationInFrames={f(1)}>
          <Audio src={staticFile("sfx/pop.wav")} volume={0.3 * EFECTOS} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};

/** La persona hablando, con su voz. Acercamiento lento. */
const Toma: React.FC<{ p: Plano; dur: number }> = ({ p, dur }) => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill style={{ overflow: "hidden" }}>
      <OffthreadVideo
        src={staticFile(p.src)}
        trimBefore={f(p.desde)}
        volume={(fr) => interpolate(fr, [0, 2, dur - 2, dur], [0, 1, 1, 0], clamp)}
        style={{ width: "100%", height: "100%", objectFit: "cover", scale: interpolate(frame, [0, dur], [p.zoom, p.zoom * 1.03], clamp), transformOrigin: "50% 35%" }}
      />
    </AbsoluteFill>
  );
};

/** Recurso a pantalla completa, en seco. La voz sigue debajo. */
const RecursoPantalla: React.FC<{ r: Recurso; dur: number }> = ({ r, dur }) => {
  const frame = useCurrentFrame();
  const estilo: React.CSSProperties = {
    width: "100%",
    height: "100%",
    objectFit: "cover",
    objectPosition: r.encuadre ?? "50% 50%",
    scale: r.mapa ? 1 : interpolate(frame, [0, dur], [1.0, 1.06], clamp),
  };
  return (
    <AbsoluteFill style={{ overflow: "hidden" }}>
      {/\.(jpe?g|png)$/i.test(r.src) ? (
        <Img src={staticFile(r.src)} style={estilo} />
      ) : (
        <OffthreadVideo src={staticFile(r.src)} trimBefore={f(r.desde)} playbackRate={r.velocidad ?? 1} muted style={estilo} />
      )}
    </AbsoluteFill>
  );
};

/** Tarjeta blanca del titular: grafito y la parte entre corchetes en placa verde Ways. */
const Titular: React.FC<{ lineas: string[]; dur: number }> = ({ lineas, dur }) => {
  const frame = useCurrentFrame();
  const e = interpolate(frame, [0, 12], [0, 1], { ...clamp, easing: salida });
  const s = interpolate(frame, [dur - 8, dur], [1, 0], { ...clamp, easing: Easing.in(Easing.cubic) });
  const limpio = (l: string) => l.replace(/[[\]]/g, "");
  // Una línea por renglón, sin partir: la letra se ajusta a la más larga.
  const tam = Math.min(76, ...lineas.map((l) => Math.floor(760 / (limpio(l).length * 0.62))));
  return (
    <Interactive.Div name="Titular" style={{ position: "absolute", top: ARRIBA, left: IZQ, opacity: Math.min(e, s), translate: `0px ${(1 - e) * 24}px` }}>
      <div style={{ backgroundColor: brand.white, borderRadius: 22, boxShadow: "0 8px 32px rgba(46, 46, 45, 0.12)", padding: "24px 34px 30px", display: "flex", flexDirection: "column", alignItems: "flex-start", gap: 4 }}>
        {lineas.map((l, k) => (
          <div key={k} style={{ fontSize: tam, lineHeight: 1.12, fontWeight: 800, letterSpacing: "-0.01em", whiteSpace: "nowrap", color: paleta.grafito }}>
            {l.split(/(\[[^\]]+\])/).filter(Boolean).map((t, n) =>
              t.startsWith("[") ? (
                <span key={n} style={{ display: "inline-block", color: brand.white, backgroundColor: paleta.verdeWays, borderRadius: 10, padding: "0 14px 4px" }}>{t.slice(1, -1)}</span>
              ) : (
                <span key={n} style={{ whiteSpace: "pre" }}>{t}</span>
              ),
            )}
          </div>
        ))}
      </div>
    </Interactive.Div>
  );
};

/** Barra verde sendero con antetítulo y nombre; entra con barrido lateral. */
const CartelaLugar: React.FC<{ c: Cartela; dur: number }> = ({ c, dur }) => {
  const frame = useCurrentFrame();
  const barrido = interpolate(frame, [0, 27], [100, 0], { ...clamp, easing: salida });
  const texto = interpolate(frame, [8, 20], [0, 1], clamp);
  const s = interpolate(frame, [dur - 8, dur], [1, 0], { ...clamp, easing: Easing.in(Easing.cubic) });
  const tam = Math.min(60, Math.floor(820 / (c.principal.length * 0.62)));
  return (
    <Interactive.Div name="Cartela" style={{ position: "absolute", top: ARRIBA, left: IZQ, right: IZQ + 30, opacity: s }}>
      <div style={{ backgroundColor: paleta.sendero, borderRadius: 14, boxShadow: "0 8px 32px rgba(46, 46, 45, 0.12)", padding: "18px 30px 22px", clipPath: `inset(0 ${barrido}% 0 0 round 14px)` }}>
        <div style={{ opacity: texto, fontSize: 28, fontWeight: 600, color: "rgba(255, 255, 255, 0.85)" }}>{c.secundaria}</div>
        <div style={{ opacity: texto, fontSize: tam, lineHeight: 1.1, fontWeight: 800, color: brand.white, whiteSpace: "nowrap" }}>{c.principal}</div>
      </div>
    </Interactive.Div>
  );
};

/** Grupos de una a tres palabras; se corta en pausas y signos. */
function grupos(p: Palabra[]): Palabra[][] {
  const out: Palabra[][] = [];
  let g: Palabra[] = [];
  p.forEach((w, i) => {
    g.push(w);
    const sig = p[i + 1];
    const largo = g.map((x) => x.t).join(" ").length;
    if (!sig || g.length >= 3 || largo > 16 || /[.,?!:;]$/.test(w.t) || sig.en - w.fin > 0.3) {
      out.push(g);
      g = [];
    }
  });
  return out;
}

const Subtitulos: React.FC<{ palabras: Palabra[]; desde: number; y: number }> = ({ palabras, desde, y }) => {
  const frame = useCurrentFrame();
  const t = frame / fps;
  if (t < desde) return null;
  const gs = grupos(palabras.filter((w) => w.fin > desde));
  const g = gs.find((x, i) => t >= x[0].en - 0.05 && t < (gs[i + 1]?.[0].en ?? x[x.length - 1].fin + 0.4) - 0.05);
  if (!g) return null;
  const txt = g.map((w) => w.t).join(" ");
  const tam = Math.min(66, Math.floor(600 / (txt.length * 0.6)));
  return (
    <div style={{ position: "absolute", left: 225, right: 225, top: y - tam * 0.7, display: "flex", justifyContent: "center", gap: 12, whiteSpace: "nowrap" }}>
      {g.map((w, i) => {
        const activa = t >= w.en - 0.05 && (i === g.length - 1 || t < g[i + 1].en - 0.05);
        return (
          <span
            key={i}
            style={{
              fontSize: tam,
              fontWeight: 800,
              color: brand.white,
              padding: "0 10px 4px",
              borderRadius: 10,
              backgroundColor: activa ? paleta.verdeWays : "transparent",
              textShadow: activa ? "none" : "0 3px 12px rgba(46, 46, 45, 0.6), 0 0 2px rgba(46, 46, 45, 0.8)",
            }}
          >
            {w.t}
          </span>
        );
      })}
    </div>
  );
};

export const ComposicionesShortSW: React.FC = () => (
  <>
    {SHORTS.map((d) => (
      <Composition key={d.id} id={`SW-${d.id}`} component={ShortSW} defaultProps={{ id: d.id }} durationInFrames={Math.round(d.duracion * fps)} fps={fps} width={format.reels.width} height={format.reels.height} />
    ))}
  </>
);
