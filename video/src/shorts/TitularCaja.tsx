import { Easing, Interactive, interpolate, useCurrentFrame } from "remotion";
import { brand, easeOut, paleta } from "../brand/theme";

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const salida = Easing.bezier(...easeOut);

/**
 * Titular del gancho en tarjeta blanca, igual que la portada: grafito, y la
 * parte entre corchetes en placa verde Ways girada -1,5°. Antetítulo opcional
 * en verde sendero.
 */
export const TitularCaja: React.FC<{ lineas: string[]; ante?: string; dur: number; top?: number; maxTam?: number; centrado?: boolean }> = ({ lineas, ante, dur, top = 260, maxTam = 84, centrado = false }) => {
  const frame = useCurrentFrame();
  const e = interpolate(frame, [0, 12], [0, 1], { ...clamp, easing: salida });
  const s = interpolate(frame, [dur - 9, dur], [1, 0], { ...clamp, easing: Easing.in(Easing.cubic) });
  const limpio = (l: string) => l.replace(/[[\]]/g, "");
  const tam = Math.min(maxTam, ...lineas.map((l) => Math.floor(700 / (limpio(l).length * 0.6))));
  return (
    <Interactive.Div name="Titular" style={{ position: "absolute", top, left: 96, right: 96, display: "flex", justifyContent: "center", opacity: Math.min(e, s), translate: `0px ${(1 - e) * 24}px` }}>
      <div style={{ backgroundColor: brand.white, borderRadius: 32, boxShadow: "0 8px 32px rgba(46, 46, 45, 0.12)", padding: "26px 40px 32px", display: "flex", flexDirection: "column", alignItems: centrado ? "center" : "flex-start", textAlign: centrado ? "center" : "left", gap: 6 }}>
        {ante ? <div style={{ fontSize: 32, fontWeight: 700, color: paleta.sendero, marginBottom: 6 }}>{ante}</div> : null}
        {lineas.map((l, k) => (
          <div key={k} style={{ fontSize: tam, lineHeight: 1.1, fontWeight: 800, letterSpacing: "-0.02em", whiteSpace: "nowrap", color: paleta.grafito }}>
            {l.split(/(\[[^\]]+\])/).filter(Boolean).map((t, n) =>
              t.startsWith("[") ? (
                <span key={n} style={{ display: "inline-block", color: brand.white, backgroundColor: paleta.verdeWays, borderRadius: 12, padding: "0px 16px 6px", margin: "0 2px", rotate: "-1.5deg" }}>{t.slice(1, -1)}</span>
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
