import React from "react";
import {
  AbsoluteFill,
  Easing,
  interpolate,
  OffthreadVideo,
  Sequence,
  staticFile,
  useCurrentFrame,
} from "remotion";
import "../fuentes";
import { curva, fuente, s2f } from "../enero/marca";
import { Montaje, Velo } from "../enero/Montaje";
import { Audio } from "@remotion/media";
import { Cierre } from "./Cierre";
import { CartelaEntrada, Etiqueta, SubtitulosKaraoke } from "./Estilo";
import type { Voz } from "../enero/subtitulos";

/**
 * Shorts del webinar: el vídeo original con su audio, subtítulos por palabra,
 * cartela principal centrada arriba (dentro de las líneas de seguridad) y
 * planos del banco que tapan los tramos en que sale la presentación.
 */
export type DatosWebinar = {
  id: string;
  titulo: string;
  duracion: number;
  /** Tramos [inicio, fin] en segundos en que sale la diapositiva. */
  tapas: [number, number][];
  /** Planos del banco (en public/enero/clips, sin extensión) para taparlos. */
  planos: string[];
  voz: Voz;
  /** Antetítulo y nombre de la etiqueta fija. */
  etiqueta: [string, string];
};

const Tapa: React.FC<{ dura: number; planos: string[] }> = ({
  dura,
  planos,
}) => {
  const f = useCurrentFrame();
  const n = planos.length;
  const tramo = dura / 30 / n;
  return (
    <AbsoluteFill
      style={{
        opacity: interpolate(f, [0, 6, dura - 6, dura], [0, 1, 1, 0], {
          extrapolateLeft: "clamp",
          extrapolateRight: "clamp",
          easing: Easing.bezier(...curva),
        }),
      }}
    >
      <Montaje
        tomas={planos.map((p, i) => ({
          src: p.includes(".")
            ? p
            : p.includes("/")
              ? `${p}.mp4`
              : `enero/clips/${p}.mp4`,
          ini: i * tramo,
          fin: (i + 1) * tramo,
          velocidad: 0.85,
        }))}
      />
    </AbsoluteFill>
  );
};

/** La cartela blanca ocupa los primeros 3,5 s; luego queda la etiqueta. */
const ENTRADA = 105;

export const Webinar: React.FC<{ datos: DatosWebinar }> = ({ datos }) => {
  // Reparte los planos entre los tramos tapados, en proporción a su duración.
  const total = datos.tapas.reduce((a, [i, f]) => a + f - i, 0);
  let k = 0;
  return (
    <AbsoluteFill style={{ backgroundColor: "#2E2E2D", fontFamily: fuente }}>
      <OffthreadVideo
        src={staticFile(`webinar/${datos.id}.mp4`)}
        style={{ width: "100%", height: "100%", objectFit: "cover" }}
      />
      {datos.tapas.map(([i, f], j) => {
        const cuantos = Math.max(
          1,
          Math.round((datos.planos.length * (f - i)) / total),
        );
        const planos = datos.planos.slice(k, k + cuantos);
        k += cuantos;
        return (
          <Sequence
            key={j}
            from={s2f(i)}
            durationInFrames={s2f(f) - s2f(i)}
            name={`Tapa ${j + 1}`}
          >
            <Tapa dura={s2f(f) - s2f(i)} planos={planos} />
          </Sequence>
        );
      })}
      <Velo fuerza={0.8} />
      <Sequence durationInFrames={ENTRADA} name="Cartela">
        <CartelaEntrada texto={datos.titulo} hasta={ENTRADA} />
        <Audio src={staticFile("webinar/sfx/pop.wav")} volume={0.35} />
      </Sequence>
      <Sequence from={ENTRADA} name="Etiqueta">
        <Etiqueta antetitulo={datos.etiqueta[0]} titulo={datos.etiqueta[1]} />
      </Sequence>
      {/* Whoosh en cada entrada y salida de la tapa. */}
      {datos.tapas
        .flatMap(([i, f]) => [i, f])
        .filter((t) => t > 0.3 && t < datos.duracion - 0.3)
        .map((t, j) => (
          <Sequence
            key={`w${j}`}
            from={Math.max(0, s2f(t) - 8)}
            durationInFrames={20}
            name="Whoosh"
          >
            <Audio src={staticFile("webinar/sfx/whoosh.wav")} volume={0.28} />
          </Sequence>
        ))}
      <SubtitulosKaraoke voz={datos.voz} arriba={1180} />
      <Sequence from={s2f(datos.duracion)} name="Cierre YouTube">
        <Cierre
          fondo={`webinar/fin-${datos.id}.jpg`}
          miniatura="webinar/miniatura-youtube.png"
        />
      </Sequence>
    </AbsoluteFill>
  );
};
