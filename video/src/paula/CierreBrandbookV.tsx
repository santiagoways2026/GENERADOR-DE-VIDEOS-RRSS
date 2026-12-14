import { AbsoluteFill, Audio, Composition, Easing, Img, interpolate, Sequence, staticFile, useCurrentFrame } from "remotion";
import "../fuentes";
import { fontFamily, format, fps, paleta, EFECTOS } from "../brand/theme";

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const curva = Easing.bezier(0.22, 0.61, 0.36, 1);

/**
 * Cierre del vídeo horizontal de YouTube (brandbook) llevado a vertical para
 * los shorts: fundido a blanco, logo verde, un único CTA "Follow us" (con ding) y la web.
 */
export const CierreBrandbookV: React.FC<{ dur: number; sonido?: boolean; texto?: string; youtube?: string }> = ({ dur, sonido = true, texto = "Follow us", youtube }) => {
  const f = useCurrentFrame();
  const n = Math.round(dur * fps);
  const fondo = interpolate(f, [0, 12], [0, 1], { ...clamp, easing: curva });
  const e1 = interpolate(f, [6, 26], [0, 1], { ...clamp, easing: curva });
  const e2 = interpolate(f, [20, 40], [0, 1], { ...clamp, easing: curva });
  const e3 = interpolate(f, [32, 52], [0, 1], { ...clamp, easing: curva });
  const s = interpolate(f, [n - 10, n], [1, 0], clamp);
  return (
    <AbsoluteFill style={{ backgroundColor: paleta.blanco, opacity: fondo, alignItems: "center", justifyContent: "center", fontFamily }}>
      <div style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 80, opacity: s, marginTop: -120 }}>
        <Img src={staticFile("logo/santiago-ways-verde.png")} style={{ width: 760, opacity: e1, transform: `translateY(${(1 - e1) * 30}px)` }} />
        <div style={{ opacity: e2, transform: `translateY(${(1 - e2) * 30}px)`, display: "flex", alignItems: "center", gap: 30, background: paleta.verdeWays, color: paleta.blanco, borderRadius: 999, padding: "26px 72px 26px 28px" }}>
          <div style={{ width: 104, height: 104, borderRadius: 999, background: paleta.blanco, display: "flex", alignItems: "center", justifyContent: "center" }}>
            <svg width="56" height="56" viewBox="0 0 24 24" fill="none" stroke="#7AA606" strokeWidth="2.4" strokeLinecap="round" strokeLinejoin="round">
              <path d="M6 8a6 6 0 0 1 12 0c0 7 3 9 3 9H3s3-2 3-9" />
              <path d="M10.3 21a1.94 1.94 0 0 0 3.4 0" />
            </svg>
          </div>
          <div style={{ fontSize: 64, fontWeight: 800, lineHeight: 1 }}>{texto}</div>
        </div>
        {youtube ? (
          // Vídeo completo en YouTube: texto de apoyo, no un segundo botón.
          <div style={{ opacity: e3, transform: `translateY(${(1 - e3) * 30}px)`, display: "flex", flexDirection: "column", alignItems: "center", gap: 14, marginTop: 110 }}>
            <div style={{ display: "flex", alignItems: "center", gap: 18, fontSize: 46, fontWeight: 600, color: paleta.grafito }}>
              <svg width="64" height="46" viewBox="0 0 64 46">
                <rect width="64" height="46" rx="13" fill={paleta.sendero} />
                <path d="M26 13 L44 23 L26 33 Z" fill={paleta.blanco} />
              </svg>
              Full video on YouTube
            </div>
            <div style={{ fontSize: 56, fontWeight: 800, color: paleta.sendero }}>{youtube}</div>
          </div>
        ) : null}
        {youtube ? null : <div style={{ fontSize: 42, fontWeight: 600, color: paleta.grafito, opacity: e2 }}>santiagoways.com</div>}
      </div>
      {/* ding cuando entra el botón */}
      {sonido ? <Sequence from={20}><Audio src={staticFile("sfx/ding.wav")} volume={EFECTOS * 0.6} /></Sequence> : null}
    </AbsoluteFill>
  );
};

/** Vista previa suelta: `npx remotion render CierreShortHilary salida.mp4`. */
export const ComposicionCierreV: React.FC = () => (
  <>
  <Composition
    id="CierreShortHilaryYT"
    component={CierreBrandbookV}
    defaultProps={{ dur: 4, youtube: "@santiagoways-EN" }}
    durationInFrames={Math.round(4 * fps)}
    fps={fps}
    width={format.reels.width}
    height={format.reels.height}
  />
  <Composition
    id="CierreShortHilary"
    component={CierreBrandbookV}
    defaultProps={{ dur: 3 }}
    durationInFrames={Math.round(3 * fps)}
    fps={fps}
    width={format.reels.width}
    height={format.reels.height}
  />
  </>
);
