import { Easing, Img, interpolate, staticFile, useCurrentFrame } from "remotion";
import { brand, easeOut, fps, logo, paleta } from "../brand/theme";

/**
 * Subtítulos palabra a palabra, al estilo de redes.
 *
 * Se agrupan en páginas cortas (hasta tres palabras) que cambian al ritmo de
 * la voz. La palabra que suena va en una placa lima con texto bosque, que es
 * la única combinación que la marca permite sobre lima; el resto, en blanco
 * con contorno bosque para leerse sobre cualquier plano.
 *
 * "Santiago Ways" nunca se escribe: cuando la voz lo dice, sale el logo.
 */

type Palabra = { t: string; en: number; fin: number };
type Token = { texto: string; en: number; fin: number; logo?: boolean };

const MAX_PALABRAS = 3;
const MAX_CARACTERES = 14;

// La coma o el punto entre cifras se quedan: "108,741".
const limpiar = (t: string) => t.replace(/(?<!\d)[.,]|[.,](?!\d)|[!?;:"“”]/g, "").trim();

function tokens(palabras: Palabra[]): Token[] {
  const out: Token[] = [];
  for (let i = 0; i < palabras.length; i++) {
    const w = palabras[i];
    const sig = palabras[i + 1];
    if (/^santiago$/i.test(limpiar(w.t)) && sig && /^ways/i.test(limpiar(sig.t))) {
      out.push({ texto: "", en: w.en, fin: sig.fin, logo: true });
      i++;
      continue;
    }
    // La web tampoco se escribe: "santiagoways.com" también es el logo.
    if (/^\.?com$/i.test(limpiar(w.t)) && out[out.length - 1]?.logo) continue;
    if (/^santiagoways/i.test(limpiar(w.t))) {
      out.push({ texto: "", en: w.en, fin: w.fin, logo: true });
      continue;
    }
    // Mayúscula al empezar cada frase, como en un texto bien escrito.
    const previa = palabras[i - 1];
    const inicio = !previa || /[.!?]["”]?$/.test(previa.t.trim());
    const texto = inicio ? w.t.charAt(0).toUpperCase() + w.t.slice(1) : w.t;
    out.push({ texto, en: w.en, fin: w.fin });
  }
  return out;
}

function paginar(ts: Token[], cortes: number[] = []): Token[][] {
  const paginas: Token[][] = [];
  let actual: Token[] = [];
  const cerrar = () => {
    if (actual.length) paginas.push(actual);
    actual = [];
  };
  ts.forEach((t, i) => {
    const previa = ts[i - 1];
    const largo = actual.reduce((n, x) => n + limpiar(x.texto).length + 1, 0);
    if (
      actual.length >= MAX_PALABRAS ||
      largo + limpiar(t.texto).length > MAX_CARACTERES ||
      (previa && t.en - previa.fin > 0.35) ||
      // Cambio de toma entre las dos palabras.
      (previa && cortes.some((c) => c > previa.en + 0.02 && c <= t.en + 0.02)) ||
      // Frase nueva (empieza en mayúscula tras una pausa): nunca en la página de la anterior.
      (previa && t.en - previa.fin > 0.12 && /^[¿¡]?[A-ZÁÉÍÓÚÑ]/.test(t.texto) && !/^\d/.test(t.texto)) ||
      t.logo ||
      actual.some((x) => x.logo)
    ) {
      cerrar();
    }
    actual.push(t);
    // La puntuación fuerte cierra la página.
    if (/[.?!,]$/.test(t.texto)) cerrar();
  });
  cerrar();
  return paginas;
}

export const Subtitulos: React.FC<{
  palabras: Palabra[];
  /** Paleta 2026: placa verde Ways en la palabra que suena, contorno grafito. */
  soloVerde?: boolean;
  /** Altura de la línea; por defecto, bajo el torso. */
  top?: number;
  /** Tramos [desde, hasta] en segundos en los que la línea sube a `alto`. */
  arriba?: [number, number][];
  alto?: number;
  /** Segundo en que se va el titular del principio: antes no hay subtítulos. */
  trasTitular?: number;
  /** Segundos en que cambia la toma: la línea de subtítulos empieza de nuevo. */
  cortes?: number[];
  /** Sin la placa con el logo cuando la voz dice "Santiago Ways": en vertical se lee como un rótulo diminuto. */
  sinLogo?: boolean;
  /** Estilo de diciembre de 2026 (short "Holy Door"): blanco sin contorno, solo una sombra suave, y algo más pequeño. */
  sinBorde?: boolean;
}> = ({ palabras, soloVerde = false, top = 1200, arriba, alto = 620, trasTitular = 0, cortes = [], sinLogo = false, sinBorde = false }) => {
  const frame = useCurrentFrame();
  const t = frame / fps;
  const paginas = paginar(tokens(palabras).filter((w) => !(sinLogo && w.logo)), cortes);

  const idx = paginas.findIndex((p, i) => {
    const sig = paginas[i + 1];
    const fin = sig ? Math.min(sig[0].en, p[p.length - 1].fin + 0.6) : p[p.length - 1].fin + 0.4;
    return t >= p[0].en - 0.05 && t < fin;
  });
  // Nunca a la vez que el titular del principio: se ve raro.
  if (idx < 0 || t < trasTitular) return null;
  const pagina = paginas[idx];
  const desde = (pagina[0].en - 0.05) * fps;
  const y = arriba?.some(([a, b]) => pagina[0].en >= a && pagina[0].en < b) ? alto : top;
  const entra = interpolate(frame, [desde, desde + 5], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.bezier(...easeOut),
  });

  // Tamaño que cabe en los 630 px de la línea: unos 0,62 em por carácter
  // de Montserrat 800, más el relleno de cada palabra y los huecos.
  const letras = pagina.reduce((n, w) => n + (w.logo ? 6 : limpiar(w.texto).length), 0);
  const tam = Math.min(sinBorde ? 58 : 72, Math.floor((630 - 28 * pagina.length - 14 * (pagina.length - 1)) / (letras * 0.62)));
  return (
    <div
      style={{
        position: "absolute",
        // Por debajo de y 958 la columna derecha es de los botones de la red.
        top: y,
        // Centrado en 540: el mismo margen a los dos lados que pide la
        // columna de botones (x 855, plantilla de zonas seguras), así nada cae debajo de ellos.
        left: 1080 - 855,
        right: 1080 - 855,
        display: "flex",
        // Siempre en una línea: si la página es larga, la letra baja.
        flexWrap: "nowrap",
        whiteSpace: "nowrap",
        justifyContent: "center",
        alignItems: "center",
        gap: "6px 14px",
        opacity: entra,
        translate: `0px ${(1 - entra) * 18}px`,
      }}
    >
      {pagina.map((w, i) => {
        const activa = t >= w.en - 0.03 && t < (pagina[i + 1]?.en ?? w.fin + 0.6);
        if (w.logo) {
          return (
            <div
              key={i}
              style={{
                backgroundColor: brand.green,
                borderRadius: 12,
                padding: "14px 26px",
              }}
            >
              <Img src={staticFile(logo.blanco)} style={{ height: 70, width: "auto", display: "block" }} />
            </div>
          );
        }
        return (
          <span
            key={i}
            style={{
              fontSize: tam,
              lineHeight: 1.08,
              fontWeight: 800,
              letterSpacing: "-0.01em",
              padding: sinBorde ? "2px 12px 6px" : "2px 14px 6px",
              borderRadius: sinBorde ? 10 : 12,
              color: activa && !soloVerde ? brand.forest : brand.white,
              backgroundColor: activa ? (soloVerde ? paleta.verdeWays : brand.lime) : "transparent",
              WebkitTextStroke: activa || sinBorde ? "0px" : `12px ${soloVerde ? paleta.grafito : brand.forest}`,
              paintOrder: "stroke fill",
              textShadow: activa ? "none" : sinBorde ? "0 2px 12px rgba(46, 46, 45, 0.6)" : soloVerde ? "0 6px 18px rgba(46, 46, 45, 0.45)" : "0 6px 18px rgba(14, 44, 31, 0.55)",
              scale: activa && !sinBorde ? 1.06 : 1,
            }}
          >
            {limpiar(w.texto)}
          </span>
        );
      })}
    </div>
  );
};
