import { AbsoluteFill, Audio, Composition, Easing, Img, interpolate, OffthreadVideo, Sequence, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import "../fuentes";
import { easeOut, fontFamily, paleta } from "../brand/theme";
import v1 from "./v1-edicion.json";
import v1r from "./v1-recursos.json";
import v1rb from "./v1-recursos-brandbook.json";
import v1p from "./v1-parches.json";
import v1m from "./v1-marco.json";
import v2t from "./v2-tui.json";
import v4g from "./v4-guia.json";
import v3i from "./v3-ingles.json";

/**
 * Vídeos horizontales de YouTube de Hilary (1920x1080).
 *
 * Esta composición pinta solo las capas que van encima del plano de Hilary:
 * portada, rótulo, recursos a pantalla completa, mapas, fotos flotantes y las
 * cartelas del kit de motion graphics de Santiago Ways, pasadas al Brandbook
 * 2027 (verde Ways en lugar de lima, verde sendero en lugar de bosque,
 * Montserrat, minúscula de frase salvo antetítulos y etiquetas). El fondo es
 * transparente; el plano de Hilary y su audio se montan debajo con ffmpeg
 * (herramientas/scripts/montar_hilary_yt.sh), así el render es ligero.
 *
 * Los tiempos de cada pieza (`en`) son segundos del vídeo limpio de Hilary;
 * la portada va antes y desplaza todo `INTRO` segundos.
 */

const FPS = 30;
const curva = Easing.bezier(...easeOut);
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const SOMBRA = "0 8px 32px rgba(46, 46, 45, 0.12)";
const M = 72; // margen

type Pieza = { tipo: string; en: number; dur: number; [k: string]: unknown };
type Edicion = {
  id: string;
  intro: number;
  total: number;
  titulo: [string, string];
  piezas: Pieza[];
  /** Vídeo de la persona debajo de todo (si no, la composición sale transparente). */
  base?: string;
  /** Uniones entre tomas (s): en cada una el encuadre alterna abierto / cerrado. */
  cortes?: number[];
  /** Frases clave (s): acercamiento suave, entra en 1,2 s y sale en 0,8 s. */
  zooms?: [number, number][];
  /** Punto de la cara, para centrar los acercamientos. */
  cara?: string;
  /** Segundos de pantalla de cierre del brandbook tras la última palabra. */
  cola?: number;
};

/**
 * Plano de la persona con ritmo: en cada unión entre tomas el encuadre salta
 * entre abierto y algo más cerrado (disimula el corte y da dinamismo), y en
 * las frases clave hay un acercamiento suave (escala 1,08).
 */
const Base: React.FC<{ e: Edicion }> = ({ e }) => {
  const f = useCurrentFrame();
  const t = f / FPS;
  const cortes = e.cortes ?? [];
  const tramo = cortes.filter((c) => c <= t).length;
  const salto = tramo % 2 === 1 ? 1.1 : 1;
  let zoom = 1;
  for (const [a, b] of e.zooms ?? []) {
    if (t >= a - 0.1 && t <= b + 0.9) {
      const entra = interpolate(t, [a, a + 1.2], [1, 1.08], { ...clamp, easing: curva });
      const sale = interpolate(t, [b, b + 0.8], [1, 1 / 1.08], { ...clamp, easing: curva });
      zoom = entra * sale;
    }
  }
  return (
    <AbsoluteFill style={{ overflow: "hidden" }}>
      <OffthreadVideo src={staticFile(e.base as string)} style={{ width: "100%", height: "100%", transform: `scale(${salto * zoom})`, transformOrigin: e.cara ?? "55% 32%" }} />
    </AbsoluteFill>
  );
};

/** Entrada y salida: barrido lateral corto con fundido, curva de la marca. */
const useAnim = (dur: number, desde: "izq" | "der" | "abajo" = "izq") => {
  const f = useCurrentFrame();
  const n = Math.round(dur * FPS);
  const ent = interpolate(f, [0, 16], [0, 1], { ...clamp, easing: curva });
  const sal = interpolate(f, [n - 12, n], [1, 0], { ...clamp, easing: curva });
  const v = Math.min(ent, sal);
  const d = (1 - v) * 60;
  const transform = desde === "abajo" ? `translateY(${d}px)` : `translateX(${desde === "izq" ? -d : d}px)`;
  return { opacity: v, transform, clip: interpolate(f, [0, 18], [100, 0], { ...clamp, easing: curva }) };
};


/**
 * Titular que entra palabra a palabra con desenfoque y subida corta (de los
 * presets "desenfoque ascendente" del pack de CapCut, sin rebote).
 */
const Palabras: React.FC<{ t: string; desde?: number }> = ({ t, desde = 6 }) => {
  const f = useCurrentFrame();
  return (
    <>
      {String(t ?? "").split(" ").map((w, k) => {
        const e = interpolate(f, [desde + k * 3, desde + k * 3 + 14], [0, 1], { ...clamp, easing: curva });
        return (
          <span key={k} style={{ display: "inline-block", whiteSpace: "pre", opacity: e, filter: `blur(${(1 - e) * 10}px)`, transform: `translateY(${(1 - e) * 18}px)` }}>
            {w}
            {" "}
          </span>
        );
      })}
    </>
  );
};

/** Destello de luz que cruza la cartela una vez al entrar (preset "metal rise"), muy sutil. */
const Destello: React.FC<{ desde?: number }> = ({ desde = 18 }) => {
  const f = useCurrentFrame();
  const x = interpolate(f, [desde, desde + 26], [-60, 160], { ...clamp, easing: curva });
  if (f < desde || f > desde + 26) return null;
  return (
    <div style={{ position: "absolute", inset: 0, overflow: "hidden", borderRadius: "inherit", pointerEvents: "none" }}>
      <div style={{ position: "absolute", top: "-20%", bottom: "-20%", left: `${x}%`, width: "28%", transform: "skewX(-20deg)", background: "linear-gradient(90deg, rgba(255,255,255,0), rgba(255,255,255,0.32), rgba(255,255,255,0))" }} />
    </div>
  );
};

/* ----------------------------- cartelas ----------------------------- */

const Antetitulo: React.FC<{ children: React.ReactNode; color?: string }> = ({ children, color = paleta.sendero }) => (
  <div style={{ fontSize: 20, fontWeight: 700, letterSpacing: 3, color, textTransform: "uppercase" }}>{children}</div>
);

/** Rótulo de presentación (kit: nombre en placa blanca y cargo en banda verde). */
const Rotulo: React.FC<{ p: Pieza }> = ({ p }) => {
  const a = useAnim(p.dur);
  return (
    <div style={{ position: "absolute", left: M, bottom: 110, fontFamily, opacity: a.opacity, transform: a.transform, clipPath: `inset(0 ${a.clip}% 0 0)` }}>
      <div style={{ background: paleta.blanco, color: paleta.sendero, fontWeight: 800, fontSize: 54, padding: "10px 28px", display: "inline-block" }}><Palabras t={p.nombre as string} /></div>
      <div style={{ background: paleta.verdeWays, color: paleta.blanco, fontWeight: 700, fontSize: 28, padding: "10px 28px" }}>{p.cargo as string}</div>
      <Destello />
    </div>
  );
};

/** Chip de etapa (kit: número en verde y tramo en blanco). */
const Chip: React.FC<{ p: Pieza }> = ({ p }) => {
  const a = useAnim(p.dur);
  return (
    <div style={{ position: "absolute", left: M, top: 64, display: "flex", fontFamily, fontSize: 34, borderRadius: 999, overflow: "hidden", boxShadow: SOMBRA, opacity: a.opacity, transform: a.transform }}>
      <div style={{ background: paleta.verdeWays, color: paleta.blanco, fontWeight: 800, padding: "14px 28px" }}>{p.num as string}</div>
      <div style={{ background: paleta.blanco, color: paleta.grafito, fontWeight: 700, padding: "14px 34px" }}>{p.tramo as string}</div>
    </div>
  );
};

/** Ficha de etapa (kit: cabecera verde, etapa, tramo y datos). */
const Etapa: React.FC<{ p: Pieza }> = ({ p }) => {
  const a = useAnim(p.dur, "izq");
  const datos = (p.datos as [string, string][]) ?? [];
  return (
    <div style={{ position: "absolute", left: M, top: 64, width: 640, fontFamily, borderRadius: 14, overflow: "hidden", boxShadow: SOMBRA, opacity: a.opacity, transform: a.transform }}>
      <div style={{ background: "linear-gradient(135deg, #7AA606, #628A04)", color: paleta.blanco, display: "flex", justifyContent: "space-between", padding: "20px 32px", fontWeight: 700, fontSize: 28 }}>
        <span>{(p.ruta as string) ?? "Coastal Way"}</span>
        <span>{p.num as string}</span>
      </div>
      <div style={{ background: paleta.blanco, padding: "26px 32px 30px" }}>
        <Antetitulo>{p.antetitulo as string}</Antetitulo>
        <div style={{ fontSize: 44, fontWeight: 800, color: paleta.grafito, marginTop: 6, lineHeight: 1.1 }}><Palabras t={p.tramo as string} /></div>
        <div style={{ height: 2, background: paleta.niebla, margin: "20px 0 16px" }} />
        <div style={{ display: "flex", gap: 44 }}>
          {datos.map(([k, v]) => (
            <div key={k}>
              <Antetitulo color={paleta.gris}>{k}</Antetitulo>
              <div style={{ fontSize: 32, fontWeight: 800, color: paleta.sendero, marginTop: 4 }}>{v}</div>
            </div>
          ))}
        </div>
      </div>
      <Destello />
    </div>
  );
};

/** Caja de dato (kit: verde con cifra grande). */
const Dato: React.FC<{ p: Pieza }> = ({ p }) => {
  // Todas las cartelas a la izquierda: la derecha es para ella.
  const a = useAnim(p.dur, "izq");
  const lado = { left: M };
  return (
    <div style={{ position: "absolute", ...lado, top: 64, width: 560, fontFamily, background: "linear-gradient(135deg, #7AA606, #628A04)", color: paleta.blanco, padding: "34px 40px 40px", borderRadius: 14, boxShadow: SOMBRA, opacity: a.opacity, transform: a.transform }}>
      <Antetitulo color={paleta.blanco}>{p.antetitulo as string}</Antetitulo>
      <div style={{ fontSize: 110, fontWeight: 800, lineHeight: 1, marginTop: 14 }}>{p.cifra as string}</div>
      <div style={{ fontSize: 32, lineHeight: 1.35, marginTop: 14 }}>{p.texto as string}</div>
      <Destello />
    </div>
  );
};

/** Dos opciones enfrentadas (Porto o Baiona). */
const DosOpciones: React.FC<{ p: Pieza }> = ({ p }) => {
  const f = useCurrentFrame();
  const n = Math.round(p.dur * FPS);
  const ops = p.opciones as { titulo: string; lineas: string[] }[];
  const sal = interpolate(f, [n - 12, n], [1, 0], clamp);
  return (
    // Una opción a cada lado, con la persona en medio.
    <AbsoluteFill style={{ fontFamily, justifyContent: "space-between", alignItems: "flex-start", flexDirection: "row", padding: `64px ${M}px`, opacity: sal }}>
      {ops.map((o, k) => {
        const e = interpolate(f, [k * 14, k * 14 + 18], [0, 1], { ...clamp, easing: curva });
        return (
          <div key={k} style={{ width: 470, background: paleta.blanco, borderRadius: 14, overflow: "hidden", boxShadow: SOMBRA, opacity: e, transform: `translateY(${(1 - e) * 40}px)` }}>
            <div style={{ background: "linear-gradient(135deg, #7AA606, #628A04)", color: paleta.blanco, padding: "20px 30px", fontSize: 40, fontWeight: 800 }}><Palabras t={o.titulo} desde={k * 14 + 4} /></div>
            <div style={{ padding: "22px 30px 28px" }}>
              {o.lineas.map((l) => (
                <div key={l} style={{ fontSize: 30, fontWeight: 700, color: paleta.grafito, lineHeight: 1.6 }}>{l}</div>
              ))}
            </div>
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

/** Aviso (kit: banda verde oscura con icono). */
const Aviso: React.FC<{ p: Pieza }> = ({ p }) => {
  const a = useAnim(p.dur);
  return (
    <div style={{ position: "absolute", left: M, top: 64, width: 620, fontFamily, background: paleta.sendero, color: paleta.blanco, padding: "26px 34px 30px", borderRadius: 14, boxShadow: SOMBRA, opacity: a.opacity, transform: a.transform }}>
      <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
        <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#7AA606" strokeWidth="2.6" strokeLinecap="round" strokeLinejoin="round">
          <path d="M10.3 3.9 1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z" />
          <path d="M12 9v4" />
          <path d="M12 17h.01" />
        </svg>
        <Antetitulo color={paleta.verdeWays}>{(p.antetitulo as string) ?? "Notice"}</Antetitulo>
      </div>
      <div style={{ fontSize: 38, fontWeight: 800, marginTop: 10, lineHeight: 1.15 }}><Palabras t={p.titulo as string} /></div>
      {p.texto ? <div style={{ fontSize: 28, marginTop: 10, lineHeight: 1.4, opacity: 0.9 }}>{p.texto as string}</div> : null}
      <Destello />
    </div>
  );
};

/** Consejo (kit: tarjeta blanca con columna verde de icono). */
const Consejo: React.FC<{ p: Pieza }> = ({ p }) => {
  const a = useAnim(p.dur);
  return (
    <div style={{ position: "absolute", left: M, top: 64, width: 640, display: "flex", fontFamily, background: paleta.blanco, borderRadius: 14, overflow: "hidden", boxShadow: SOMBRA, opacity: a.opacity, transform: a.transform }}>
      <div style={{ width: 110, background: "linear-gradient(135deg, #7AA606, #628A04)", display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", gap: 6, color: paleta.blanco }}>
        <svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round">
          <path d="M9 18h6" />
          <path d="M10 22h4" />
          <path d="M12 2a7 7 0 0 0-4 12.7c.6.5 1 1.3 1 2.3h6c0-1 .4-1.8 1-2.3A7 7 0 0 0 12 2z" />
        </svg>
        <div style={{ fontSize: 18, fontWeight: 800, letterSpacing: 2 }}>TIP</div>
      </div>
      <div style={{ padding: "26px 32px 28px" }}>
        {p.antetitulo ? <Antetitulo>{p.antetitulo as string}</Antetitulo> : null}
        <div style={{ fontSize: 38, fontWeight: 800, color: paleta.grafito, lineHeight: 1.15, marginTop: 6 }}><Palabras t={p.titulo as string} /></div>
        {p.texto ? <div style={{ fontSize: 28, color: paleta.gris, marginTop: 10, lineHeight: 1.4 }}>{p.texto as string}</div> : null}
      </div>
      <Destello />
    </div>
  );
};

/** Lista que entra escalonada (kit: imprescindibles), con check al decirse. */
const Lista: React.FC<{ p: Pieza }> = ({ p }) => {
  const a = useAnim(p.dur);
  const f = useCurrentFrame();
  const items = p.items as [string, number][]; // texto y segundo (relativo) en que se dice
  return (
    <div style={{ position: "absolute", left: M, top: 64, width: 700, fontFamily, background: paleta.blanco, borderRadius: 14, overflow: "hidden", boxShadow: SOMBRA, opacity: a.opacity, transform: a.transform }}>
      <div style={{ background: "linear-gradient(135deg, #7AA606, #628A04)", color: paleta.blanco, padding: "18px 30px", fontSize: 34, fontWeight: 800 }}><Palabras t={p.titulo as string} /></div>
      <div style={{ padding: "20px 30px 26px" }}>
        {items.map(([t, s], k) => {
          const e = interpolate(f, [s * FPS - 6, s * FPS + 8], [0, 1], { ...clamp, easing: curva });
          return (
            <div key={k} style={{ display: "flex", alignItems: "center", gap: 16, fontSize: 32, fontWeight: 700, color: paleta.grafito, lineHeight: 1.7, whiteSpace: "nowrap", opacity: 0.25 + 0.75 * e }}>
              <div style={{ width: 34, height: 34, borderRadius: 999, background: e > 0.5 ? paleta.verdeWays : paleta.niebla, display: "flex", alignItems: "center", justifyContent: "center" }}>
                <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" strokeWidth="3.4" strokeLinecap="round" strokeLinejoin="round" style={{ opacity: e }}>
                  <path d="M20 6 9 17l-5-5" />
                </svg>
              </div>
              {t}
            </div>
          );
        })}
      </div>
      <Destello />
    </div>
  );
};

/** Cartela de estación o titular corto (kit: antetítulo, palabra grande y banda). */
const Banda: React.FC<{ p: Pieza }> = ({ p }) => {
  const a = useAnim(p.dur);
  return (
    <div style={{ position: "absolute", left: M, bottom: 120, fontFamily, opacity: a.opacity, transform: a.transform, clipPath: `inset(0 ${a.clip}% 0 0)` }}>
      <div style={{ background: "linear-gradient(135deg, #7AA606, #628A04)", color: paleta.blanco, padding: "18px 34px 14px", display: "inline-block" }}>
        <Antetitulo color={paleta.blanco}>{p.antetitulo as string}</Antetitulo>
        <div style={{ fontSize: 64, fontWeight: 800, lineHeight: 1.05 }}><Palabras t={p.titulo as string} /></div>
      </div>
      {p.texto ? <div style={{ background: paleta.blanco, color: paleta.grafito, fontSize: 30, fontWeight: 600, padding: "12px 34px" }}>{p.texto as string}</div> : null}
      <Destello />
    </div>
  );
};

/** Pregunta (kit: "antes de reservar" con la pregunta en verde y respuesta corta). */
const Pregunta: React.FC<{ p: Pieza }> = ({ p }) => {
  const a = useAnim(p.dur);
  return (
    <div style={{ position: "absolute", left: M, top: 64, fontFamily, opacity: a.opacity, transform: a.transform, clipPath: `inset(0 ${a.clip}% 0 0)` }}>
      <div style={{ background: "linear-gradient(135deg, #7AA606, #628A04)", color: paleta.blanco, padding: "14px 32px 16px", display: "inline-block" }}>
        <Antetitulo color={paleta.blanco}>{(p.antetitulo as string) ?? "Your questions"}</Antetitulo>
        <div style={{ fontSize: 52, fontWeight: 800, lineHeight: 1.1, marginTop: 4 }}><Palabras t={p.titulo as string} /></div>
      </div>
      {p.texto ? <div style={{ background: paleta.blanco, color: paleta.grafito, fontSize: 28, fontWeight: 600, padding: "10px 32px" }}>{p.texto as string}</div> : null}
      <Destello />
    </div>
  );
};

/** Cita (kit: banda con frase entre comillas y firma en verde). */
const Cita: React.FC<{ p: Pieza }> = ({ p }) => {
  const a = useAnim(p.dur);
  return (
    <div style={{ position: "absolute", left: M, bottom: 120, maxWidth: 1100, fontFamily, background: paleta.sendero, color: paleta.blanco, padding: "22px 34px", borderLeft: `10px solid ${paleta.verdeWays}`, opacity: a.opacity, transform: a.transform }}>
      <div style={{ fontSize: 42, fontWeight: 800, lineHeight: 1.2 }}>“{p.texto as string}”</div>
      {p.firma ? <div style={{ marginTop: 10 }}><Antetitulo color={paleta.verdeWays}>{p.firma as string}</Antetitulo></div> : null}
    </div>
  );
};

/** Opción de servicio (kit: icono, antetítulo y servicio en mayúscula de etiqueta). */
const Servicio: React.FC<{ p: Pieza }> = ({ p }) => {
  const a = useAnim(p.dur);
  return (
    <div style={{ position: "absolute", left: M, top: 64, fontFamily, opacity: a.opacity, transform: a.transform, clipPath: `inset(0 ${a.clip}% 0 0)` }}>
      <div style={{ background: "linear-gradient(135deg, #7AA606, #628A04)", color: paleta.blanco, padding: "16px 32px", display: "flex", alignItems: "center", gap: 20 }}>
        <div style={{ width: 64, height: 64, borderRadius: 999, background: paleta.blanco, display: "flex", alignItems: "center", justifyContent: "center" }}>
          <svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke={paleta.verdeWays} strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round">
            {p.icono === "maleta" ? (
              <>
                <rect x="4" y="7" width="16" height="13" rx="2" />
                <path d="M9 7V4h6v3" />
                <path d="M9 20v1M15 20v1" />
              </>
            ) : (
              <>
                <path d="M3 21V8l9-5 9 5v13" />
                <path d="M9 21v-6h6v6" />
              </>
            )}
          </svg>
        </div>
        <div>
          <Antetitulo color={paleta.blanco}>{p.antetitulo as string}</Antetitulo>
          <div style={{ fontSize: 46, fontWeight: 800, lineHeight: 1.1 }}><Palabras t={p.titulo as string} /></div>
        </div>
      </div>
      {p.texto ? <div style={{ background: paleta.blanco, color: paleta.grafito, fontSize: 28, fontWeight: 600, padding: "10px 32px" }}>{p.texto as string}</div> : null}
      <Destello />
    </div>
  );
};

/** Fotos flotantes a los lados de Hilary, como en el primer vídeo. */
const Fotos: React.FC<{ p: Pieza }> = ({ p }) => {
  const f = useCurrentFrame();
  const n = Math.round(p.dur * FPS);
  const fotos = p.fotos as string[];
  const pos = [
    { left: 60, top: 60, rot: -2 },
    { right: 60, top: 80, rot: 2 },
    { left: 90, top: 470, rot: 1.5 },
  ];
  return (
    <AbsoluteFill>
      {fotos.map((src, k) => {
        const e = interpolate(f, [k * 10, k * 10 + 16], [0, 1], { ...clamp, easing: curva });
        const s = interpolate(f, [n - 12, n], [1, 0], clamp);
        const { rot, ...xy } = pos[k % pos.length];
        return (
          <div key={k} style={{ position: "absolute", ...xy, width: 460, height: 300, borderRadius: 14, overflow: "hidden", border: "8px solid #FFFFFF", boxShadow: "0 8px 32px rgba(46,46,45,0.25)", opacity: Math.min(e, s), transform: `translateY(${(1 - e) * 40}px) rotate(${rot}deg)` }}>
            <Img src={staticFile(src)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

/** Recurso o mapa a pantalla completa, con fundido corto y acercamiento lento. */
const Recurso: React.FC<{ p: Pieza }> = ({ p }) => {
  const f = useCurrentFrame();
  const n = Math.round(p.dur * FPS);
  // Entre dos recursos pegados el corte es seco: sin fundido, para que no
  // asome la persona medio segundo entre uno y otro.
  // Fundidos de 0,4 s. Entre dos recursos seguidos, el siguiente entra
  // fundiéndose encima del anterior, que no se funde (sinSalida): encadenado
  // suave sin que asome la persona entre uno y otro.
  const o = Math.min(p.sinEntrada ? 1 : interpolate(f, [0, 12], [0, 1], { ...clamp, easing: curva }), p.sinSalida ? 1 : interpolate(f, [n - 12, n], [1, 0], { ...clamp, easing: curva }));
  const zoom = p.mapa ? 1 : interpolate(f, [0, n], [1, 1.06]);
  const esFoto = /\.(jpe?g|png)$/i.test(p.src as string);
  // Sin marco blanco: la ventana se funde con el plano con un borde difuminado.
  const BORDE_DIFUMINADO: React.CSSProperties = {
    WebkitMaskImage: "linear-gradient(to right, transparent, #000 48px, #000 calc(100% - 48px), transparent), linear-gradient(to bottom, transparent, #000 48px, #000 calc(100% - 48px), transparent)",
    WebkitMaskComposite: "source-in",
    maskImage: "linear-gradient(to right, transparent, #000 48px, #000 calc(100% - 48px), transparent), linear-gradient(to bottom, transparent, #000 48px, #000 calc(100% - 48px), transparent)",
    maskComposite: "intersect",
  };
  if (p.ventana) {
    // Ventana vertical a la izquierda, en el hueco libre junto a la persona:
    // tarjeta de esquinas 22 px con la sombra de la marca, entra con fundido y
    // un desplazamiento corto.
    // "h": ventana horizontal 16:9, también a la izquierda y sin llegar a la cara.
    const h = p.ventana === "h";
    // `tamano` encoge la ventana (p. ej. 0,6) cuando no conviene que se lea lo que sale.
    const k = (p.tamano as number) ?? 1;
    // Alta, para no comerse el hombro: las pequeñas se pegan arriba.
    const base = h ? { left: 60, top: 110, width: 780, height: 439 } : { left: 72, top: 120, width: 470, height: 836 };
    // `lado: "der"`: la misma ventana en la esquina derecha, cuando a la izquierda hay una cartela.
    const der = p.lado === "der";
    const caja = { left: der ? 1920 - base.left - base.width * k : base.left, top: base.top, width: base.width * k, height: base.height * k };
    const e = p.sinEntrada ? 1 : interpolate(f, [0, 12], [0, 1], { ...clamp, easing: curva });
    const s = p.sinSalida ? 1 : interpolate(f, [n - 12, n], [1, 0], { ...clamp, easing: curva });
    return (
      <AbsoluteFill>
        <div style={{ position: "absolute", ...caja, overflow: "hidden", ...BORDE_DIFUMINADO, opacity: Math.min(e, s), transform: `translateX(${p.sinEntrada ? 0 : (1 - e) * (der ? 30 : -30)}px)` }}>
          {esFoto ? (
            <Img src={staticFile(p.src as string)} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: (p.encuadre as string) ?? "50% 50%", transform: `scale(${interpolate(f, [0, n], [1, 1.06])})` }} />
          ) : (
          <OffthreadVideo
            src={staticFile(p.src as string)}
            startFrom={Math.round(((p.desde as number) ?? 0) * FPS)}
            muted
            playbackRate={(p.velocidad as number) ?? 1}
            style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: (p.encuadre as string) ?? "50% 50%", transform: `scale(${zoom})` }}
          />
          )}
        </div>
      </AbsoluteFill>
    );
  }
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: paleta.grafito }}>
      {esFoto ? (
        <Img src={staticFile(p.src as string)} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: (p.encuadre as string) ?? "50% 50%", transform: `scale(${zoom})` }} />
      ) : (
        <OffthreadVideo
          src={staticFile(p.src as string)}
          startFrom={Math.round(((p.desde as number) ?? 0) * FPS)}
          muted
          playbackRate={(p.velocidad as number) ?? 1}
          style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: (p.encuadre as string) ?? "50% 50%", transform: `scale(${zoom})` }}
        />
      )}
    </AbsoluteFill>
  );
};

/** Portada del principio: logo y título, como en el primer vídeo. */
const Portada: React.FC<{ titulo: [string, string]; dur: number }> = ({ titulo, dur }) => {
  const f = useCurrentFrame();
  const n = Math.round(dur * FPS);
  const e = interpolate(f, [4, 22], [0, 1], { ...clamp, easing: curva });
  const s = interpolate(f, [n - 10, n], [1, 0], clamp);
  return (
    <AbsoluteFill style={{ backgroundColor: paleta.blanco, opacity: s, alignItems: "center", justifyContent: "center", fontFamily }}>
      <div style={{ display: "flex", alignItems: "center", gap: 56 }}>
        <Img src={staticFile("logo/santiago-ways-verde.png")} style={{ height: 150, opacity: e }} />
        {/* la barra crece con scaleY dentro de una caja de alto fijo: si crece su alto, el bloque se recentra cada fotograma y el logo tiembla */}
        <div style={{ width: 5, height: 300, background: paleta.verdeWays, borderRadius: 4, transform: `scaleY(${e})` }} />
        <div style={{ fontSize: 76, fontWeight: 800, color: paleta.sendero, lineHeight: 1.1, whiteSpace: "nowrap", opacity: e, transform: `translateX(${(1 - e) * -30}px)` }}>
          {titulo[0]}
          <br />
          {titulo[1]}
        </div>
      </div>
    </AbsoluteFill>
  );
};

/** Cierre: logo y web arriba, botón de suscripción abajo (kit). */
const Cierre: React.FC<{ p: Pieza }> = ({ p }) => {
  const f = useCurrentFrame();
  const n = Math.round(p.dur * FPS);
  const s = interpolate(f, [n - 12, n], [1, 0], clamp);
  const e1 = interpolate(f, [0, 18], [0, 1], { ...clamp, easing: curva });
  const e2 = interpolate(f, [24, 42], [0, 1], { ...clamp, easing: curva });
  return (
    <AbsoluteFill style={{ fontFamily, opacity: s }}>
      <div style={{ position: "absolute", top: 60, left: "50%", transform: `translate(-50%, ${(1 - e1) * -40}px)`, opacity: e1, background: paleta.blanco, borderRadius: 999, padding: "18px 44px", display: "flex", alignItems: "center", gap: 36, boxShadow: SOMBRA }}>
        <Img src={staticFile("logo/santiago-ways-verde.png")} style={{ height: 64 }} />
        <div style={{ fontSize: 30, fontWeight: 700, color: paleta.grafito }}>santiagoways.com</div>
      </div>
      <div style={{ position: "absolute", bottom: 70, left: "50%", transform: `translate(-50%, ${(1 - e2) * 40}px)`, opacity: e2, background: paleta.verdeWays, borderRadius: 999, padding: "16px 48px 16px 18px", display: "flex", alignItems: "center", gap: 24, color: paleta.blanco }}>
        <div style={{ width: 76, height: 76, borderRadius: 999, background: paleta.blanco, display: "flex", alignItems: "center", justifyContent: "center" }}>
          <svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="#7AA606" strokeWidth="2.4" strokeLinecap="round" strokeLinejoin="round">
            <path d="M6 8a6 6 0 0 1 12 0c0 7 3 9 3 9H3s3-2 3-9" />
            <path d="M10.3 21a1.94 1.94 0 0 0 3.4 0" />
          </svg>
        </div>
        <div>
          <div style={{ fontSize: 46, fontWeight: 800, letterSpacing: 2, lineHeight: 1 }}>SUBSCRIBE</div>
          <div style={{ fontSize: 26, fontWeight: 600, marginTop: 4 }}>{(p.texto as string) ?? "and don't miss a single stage"}</div>
        </div>
      </div>
    </AbsoluteFill>
  );
};

/**
 * Cierre del brandbook (p. 31-32): pantalla blanca con el logo en verde Ways
 * y un único CTA, después de la última palabra.
 */
const CierreBrandbook: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  const n = Math.round(dur * FPS);
  const fondo = interpolate(f, [0, 14], [0, 1], { ...clamp, easing: curva });
  const e1 = interpolate(f, [8, 30], [0, 1], { ...clamp, easing: curva });
  const e2 = interpolate(f, [26, 48], [0, 1], { ...clamp, easing: curva });
  const s = interpolate(f, [n - 15, n], [1, 0], clamp);
  return (
    <AbsoluteFill style={{ backgroundColor: paleta.blanco, opacity: fondo, alignItems: "center", justifyContent: "center", fontFamily }}>
      <div style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 64, opacity: s }}>
        <Img src={staticFile("logo/santiago-ways-verde.png")} style={{ height: 168, opacity: e1, transform: `translateY(${(1 - e1) * 30}px)` }} />
        <div style={{ opacity: e2, transform: `translateY(${(1 - e2) * 30}px)`, display: "flex", alignItems: "center", gap: 24, background: paleta.verdeWays, color: paleta.blanco, borderRadius: 999, padding: "20px 56px 20px 22px" }}>
          <div style={{ width: 80, height: 80, borderRadius: 999, background: paleta.blanco, display: "flex", alignItems: "center", justifyContent: "center" }}>
            <svg width="42" height="42" viewBox="0 0 24 24" fill="none" stroke="#7AA606" strokeWidth="2.4" strokeLinecap="round" strokeLinejoin="round">
              <path d="M6 8a6 6 0 0 1 12 0c0 7 3 9 3 9H3s3-2 3-9" />
              <path d="M10.3 21a1.94 1.94 0 0 0 3.4 0" />
            </svg>
          </div>
          <div style={{ fontSize: 48, fontWeight: 800, lineHeight: 1 }}>Subscribe</div>
        </div>
        <div style={{ fontSize: 30, fontWeight: 600, color: paleta.grafito, opacity: e2 }}>santiagoways.com</div>
      </div>
    </AbsoluteFill>
  );
};

/** Efecto de sonido (whoosh, pop...). Volumen de la marca: EFECTOS (0,65) por el factor de la pieza. */
const Sonido: React.FC<{ p: Pieza }> = ({ p }) => <Audio src={staticFile(p.src as string)} volume={0.65 * ((p.vol as number) ?? 1)} />;

/** Aviso de enlace bajo una cartela ("Link in the description"): etiqueta plana, sin sombra. */
const Enlace: React.FC<{ p: Pieza }> = ({ p }) => {
  const a = useAnim(p.dur);
  return (
    <div style={{ position: "absolute", left: M, top: (p.top as number) ?? 306, fontFamily, display: "flex", alignItems: "center", gap: 16, background: paleta.blanco, color: paleta.grafito, borderRadius: 999, padding: "12px 30px 12px 12px", fontSize: 28, fontWeight: 700, opacity: a.opacity, transform: a.transform }}>
      <div style={{ width: 46, height: 46, borderRadius: 999, background: "linear-gradient(135deg, #7AA606, #628A04)", display: "flex", alignItems: "center", justifyContent: "center" }}>
        <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" strokeWidth="2.6" strokeLinecap="round" strokeLinejoin="round">
          <path d="M10 13a5 5 0 0 0 7.5.5l3-3a5 5 0 0 0-7-7l-1.7 1.7" />
          <path d="M14 11a5 5 0 0 0-7.5-.5l-3 3a5 5 0 0 0 7 7l1.7-1.7" />
        </svg>
      </div>
      <span><Palabras t={(p.texto as string) ?? "Link in the description"} desde={4} /></span>
    </div>
  );
};

/** CTA de la web sobre vídeo (brandbook: sobre foto, blanco con letra verde): entra, se escribe letra a letra y cruza un brillo. */
const Web: React.FC<{ p: Pieza }> = ({ p }) => {
  const a = useAnim(p.dur);
  const f = useCurrentFrame();
  const url = (p.texto as string) ?? "santiagoways.com";
  const letras = Math.round(interpolate(f, [10, 10 + url.length * 1.6], [0, url.length], clamp));
  const ancho = interpolate(f, [0, 14], [0, 1], { ...clamp, easing: curva });
  const icono = interpolate(f, [4, 18], [0.4, 1], { ...clamp, easing: curva });
  return (
    <div style={{ position: "absolute", left: M, top: 64, fontFamily, opacity: a.opacity, transform: a.transform }}>
      {p.antetitulo ? <div style={{ marginBottom: 12, marginLeft: 8, textShadow: "0 2px 10px rgba(46,46,45,0.45)" }}><Antetitulo color={paleta.blanco}>{p.antetitulo as string}</Antetitulo></div> : null}
      <div style={{ position: "relative", display: "flex", alignItems: "center", gap: 20, background: paleta.blanco, borderRadius: 999, padding: "14px 40px 14px 14px", boxShadow: SOMBRA, clipPath: `inset(0 ${(1 - ancho) * 100}% 0 0 round 999px)` }}>
        <div style={{ width: 66, height: 66, borderRadius: 999, background: "linear-gradient(135deg, #7AA606, #628A04)", display: "flex", alignItems: "center", justifyContent: "center", transform: `scale(${icono})` }}>
          <svg width="36" height="36" viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round">
            <circle cx="12" cy="12" r="9.5" />
            <path d="M2.5 12h19" />
            <path d="M12 2.5a14.5 14.5 0 0 1 0 19a14.5 14.5 0 0 1 0-19z" />
          </svg>
        </div>
        <div style={{ fontSize: 46, fontWeight: 800, color: paleta.sendero, letterSpacing: 0.5, whiteSpace: "pre" }}>
          {url.slice(0, letras)}
          <span style={{ opacity: 0 }}>{url.slice(letras)}</span>
        </div>
        <Destello desde={10 + Math.round(url.length * 1.6)} />
      </div>
    </div>
  );
};

/**
 * Frase clave sobre el vídeo (brandbook, "texto sobre vídeo"): a la derecha,
 * blanca con contorno grafito, palabra a palabra con desenfoque, y la parte
 * entre corchetes en placa verde Ways que se despliega de izquierda a derecha.
 */
const FraseClave: React.FC<{ p: Pieza }> = ({ p }) => {
  const f = useCurrentFrame();
  const a = useAnim(p.dur, "der");
  const partes = String(p.texto ?? "").split(/(\[[^\]]+\])/).filter(Boolean);
  let k = 0;
  return (
    <div style={{ position: "absolute", right: M, top: (p.arriba as number) ?? 120, maxWidth: 820, textAlign: "right", fontFamily, fontSize: (p.tam as number) ?? 66, fontWeight: 800, lineHeight: 1.2, color: paleta.blanco, opacity: a.opacity, transform: a.transform }}>
      {partes.map((t, n) => {
        if (t.startsWith("[")) {
          const d = 6 + k * 3;
          k += 1;
          const placa = interpolate(f, [d, d + 12], [0, 1], { ...clamp, easing: curva });
          const letra = interpolate(f, [d + 5, d + 14], [0, 1], { ...clamp, easing: curva });
          return (
            <span key={n} style={{ display: "inline-block", position: "relative", padding: "2px 20px 8px", margin: "4px 0 0 0" }}>
              <span style={{ position: "absolute", inset: 0, background: paleta.verdeWays, borderRadius: 12, transform: `scaleX(${placa})`, transformOrigin: "left center" }} />
              <span style={{ position: "relative", opacity: letra }}>{t.slice(1, -1)}</span>
            </span>
          );
        }
        return t.split(" ").filter(Boolean).map((w, j) => {
          const d = 6 + k * 3;
          k += 1;
          const e = interpolate(f, [d, d + 14], [0, 1], { ...clamp, easing: curva });
          return (
            <span key={`${n}-${j}`} style={{ display: "inline-block", whiteSpace: "pre", opacity: e, filter: `blur(${(1 - e) * 10}px)`, transform: `translateY(${(1 - e) * 18}px)`, WebkitTextStroke: `3px ${paleta.grafito}`, paintOrder: "stroke fill", textShadow: "0 4px 18px rgba(46,46,45,0.35)" }}>
              {w}{" "}
            </span>
          );
        });
      })}
    </div>
  );
};

const PIEZAS: Record<string, React.FC<{ p: Pieza }>> = {
  frase: FraseClave,
  rotulo: Rotulo,
  chip: Chip,
  etapa: Etapa,
  dato: Dato,
  dos: DosOpciones,
  aviso: Aviso,
  consejo: Consejo,
  lista: Lista,
  enlace: Enlace,
  web: Web,
  banda: Banda,
  pregunta: Pregunta,
  cita: Cita,
  servicio: Servicio,
  fotos: Fotos,
  recurso: Recurso,
  sonido: Sonido,
  cierre: Cierre,
};

/** Orden de capas: recursos y mapas debajo, cartelas encima. */
const capa = (t: string) => (t === "recurso" ? 0 : t === "fotos" ? 1 : 2);

export const CapasHilary: React.FC<{ e: Edicion }> = ({ e }) => {
  const { fps } = useVideoConfig();
  const piezas = [...e.piezas].sort((a, b) => capa(a.tipo) - capa(b.tipo));
  return (
    <AbsoluteFill>
      {e.base ? (
        <Sequence from={Math.round(e.intro * fps)}>
          <Base e={e} />
        </Sequence>
      ) : null}
      {e.intro > 0 ? (
        <Sequence durationInFrames={Math.round(e.intro * fps)}>
          <Portada titulo={e.titulo} dur={e.intro} />
        </Sequence>
      ) : null}
      {e.cola ? (
        // empieza a fundir a blanco 0,4 s antes del final, sobre el último plano
        <Sequence from={Math.round((e.intro + e.total - 0.4) * fps)} durationInFrames={Math.round((e.cola + 0.4) * fps)}>
          <CierreBrandbook dur={e.cola + 0.4} />
          <Audio src={staticFile("sfx/rise.wav")} volume={0.65 * 0.5} />
        </Sequence>
      ) : null}
      {piezas.map((p, k) => {
        const C = PIEZAS[p.tipo];
        if (!C) return null;
        return (
          <Sequence key={k} from={Math.round((e.intro + p.en) * fps)} durationInFrames={Math.round(p.dur * fps)}>
            <C p={p} />
          </Sequence>
        );
      })}
    </AbsoluteFill>
  );
};

const EDICIONES = [v1 as unknown as Edicion, v1r as unknown as Edicion, v1rb as unknown as Edicion, v1p as unknown as Edicion, v1m as unknown as Edicion, v2t as unknown as Edicion, v3i as unknown as Edicion, v4g as unknown as Edicion];

export const ComposicionesHilaryYT: React.FC = () => (
  <>
    {EDICIONES.map((e) => (
      <Composition
        key={e.id}
        id={`HilaryYT-${e.id}`}
        component={CapasHilary}
        defaultProps={{ e }}
        durationInFrames={Math.round((e.intro + e.total + (e.cola ?? 0)) * FPS)}
        fps={FPS}
        width={1920}
        height={1080}
      />
    ))}
  </>
);
