import { CartelaEntrada, SubtitulosKaraoke } from "../webinar/Estilo";
import { CierreMarca, DURACION_CIERRE } from "./CierreMarca";
import { Audio } from "@remotion/media";
import React from "react";
import { AbsoluteFill, Sequence, staticFile } from "remotion";
import voz from "../../public/enero/voz-propia/01.json";
import { fuente, s2f } from "./marca";
import { Montaje, type Toma, Velo } from "./Montaje";
import { VozEnOff } from "./VozEnOff";
import type { Voz } from "./subtitulos";

/** Sin subtítulos mientras está el titular. */
const sinTitular = (v: Voz, t: number): Voz => ({ ...v, segmentos: v.segmentos.map((x) => ({ ...x, palabras: x.palabras.filter((p) => p.ini >= t) })).filter((x) => x.palabras.length > 0).map((x) => ({ ...x, ini: x.palabras[0].ini })) });

/**
 * Vídeo 1 · La Puerta Santa ya está abierta.
 * Ritmo lento y fundidos largos. No hay planos de la Puerta Santa abierta:
 * se ve la fachada de la Quintana y la voz cuenta que ya está abierta.
 */
const V = voz as Voz;
export const DURACION_01_VP = s2f(V.duracion + 0.8) + DURACION_CIERRE;
const FIN = DURACION_01_VP / 30;
const S = V.segmentos.map((x) => x.ini);

const TOMAS_01: Toma[] = [
  // Gancho: la Puerta Santa en la Quintana.
  { src: "enero/clips/vertical-v24.mp4", ini: 0, fin: S[0] + 2.6, velocidad: 0.95, volumen: 0.18, zoom: [1.02, 1.1] },
  { src: "enero/fotos/pinaculos.jpg", ini: S[0] + 2.6, fin: S[1], encuadre: "40% 50%", zoom: [1.12, 1.02] },
  // El 25 de julio cae en domingo.
  { src: "enero/clips/santiago-159.mp4", ini: S[1], fin: S[1] + 2.2, velocidad: 0.9, encuadre: "64% 50%", volumen: 0.12 },
  { src: "enero/clips/vertical-v190.mp4", ini: S[1] + 2.2, fin: S[1] + 4.2, volumen: 0.12 },
  { src: "enero/clips/vertical-v19.mp4", ini: S[1] + 4.2, fin: S[2], volumen: 0.12 },
  // 2027 y los peregrinos que llegarán a la plaza.
  { src: "enero/clips/vertical-v22.mp4", ini: S[2], fin: S[2] + 2.8, volumen: 0.15 },
  { src: "enero/clips/vertical-v23.mp4", ini: S[2] + 2.8, fin: S[2] + 5.6, volumen: 0.15 },
  { src: "enero/clips/santiago-153.mp4", ini: S[2] + 5.6, fin: S[3], encuadre: "46% 50%", volumen: 0.15 },
  // Cierre: la Puerta Santa de nuevo, con aire para el texto.
  { src: "enero/clips/vertical-v59.mp4", ini: S[3], fin: S[3] + 1.4, volumen: 0 },
  { src: "enero/fotos/puerta-santa.jpg", ini: S[3] + 1.4, fin: FIN, encuadre: "50% 60%", zoom: [1.14, 1.0] },
];

export const Video01VP: React.FC = () => (
  <AbsoluteFill style={{ backgroundColor: "#2E2E2D", fontFamily: fuente }}>
    <VozEnOff id="01" carpeta="voz-propia" />
    {/* Base chill propia, sin derechos (herramientas/scripts/musica_chill.py). */}
    <Audio src={staticFile("enero/audio/chill-01.wav")} volume={0.16} />
    <Montaje tomas={TOMAS_01} fundido={12} />
    <Velo />
    <Sequence durationInFrames={s2f(4.2)} name="Titular">
      <CartelaEntrada texto={"La [Puerta Santa]\nya está abierta"} hasta={s2f(4.2)} tam={60} centrado arriba={260} />
    </Sequence>
    <SubtitulosKaraoke voz={sinTitular(V, 4.2)} arriba={1240} tam={54} />
    <Sequence from={DURACION_01_VP - DURACION_CIERRE} name="Cierre de marca">
      <CierreMarca />
    </Sequence>
  </AbsoluteFill>
);
