import { Audio } from "@remotion/media";
import React from "react";
import { AbsoluteFill, Sequence, staticFile } from "remotion";
import voz from "../../public/enero/voz-en/01.json";
import { fuente, s2f } from "./marca";
import { Boton } from "./Boton";
import { Montaje, type Toma, Velo } from "./Montaje";
import { VozEnOff } from "./VozEnOff";
import { CartelaEntrada, SubtitulosKaraoke } from "../webinar/Estilo";
import type { Voz } from "./subtitulos";

/**
 * Vídeo 1 · La Puerta Santa ya está abierta.
 * Ritmo lento y fundidos largos. No hay planos de la Puerta Santa abierta:
 * se ve la fachada de la Quintana y la voz cuenta que ya está abierta.
 */
const V = voz as Voz;
export const DURACION_01_EN = s2f(V.duracion + 2.3);
const FIN = DURACION_01_EN / 30;
const S = V.segmentos.map((x) => x.ini);

const TOMAS_01: Toma[] = [
  // Gancho: la Puerta Santa en la Quintana.
  { src: "enero/clips/vertical-v24.mp4", ini: 0, fin: S[0] + 4.4, velocidad: 0.95, volumen: 0.18, zoom: [1.02, 1.1] },
  { src: "enero/fotos/pinaculos.jpg", ini: S[0] + 4.4, fin: S[0] + 6.6, encuadre: "40% 50%", zoom: [1.12, 1.02] },
  { src: "enero/clips/vertical-v20.mp4", ini: S[0] + 6.6, fin: S[1], velocidad: 0.9, volumen: 0.12 },
  // El 25 de julio, día del Apóstol.
  { src: "enero/clips/santiago-159.mp4", ini: S[1], fin: S[1] + 2.5, velocidad: 0.9, encuadre: "64% 50%", volumen: 0.12 },
  { src: "enero/clips/vertical-v190.mp4", ini: S[1] + 2.5, fin: S[1] + 6.4, volumen: 0.12 },
  { src: "enero/clips/vertical-v19.mp4", ini: S[1] + 6.4, fin: S[2], volumen: 0.12 },
  // 2027 y los peregrinos que llegarán a la plaza.
  { src: "enero/clips/vertical-v22.mp4", ini: S[2], fin: S[2] + 2.8, volumen: 0.15 },
  { src: "enero/clips/vertical-v23.mp4", ini: S[2] + 2.8, fin: S[2] + 5.6, volumen: 0.15 },
  { src: "enero/clips/santiago-153.mp4", ini: S[2] + 5.6, fin: S[3], encuadre: "46% 50%", volumen: 0.15 },
  // Cierre: un peregrino feliz y la Puerta Santa de nuevo, con aire para el texto.
  { src: "enero/clips/vertical-v59.mp4", ini: S[3], fin: S[3] + 2.4, volumen: 0 },
  { src: "enero/fotos/puerta-santa.jpg", ini: S[3] + 2.4, fin: FIN, encuadre: "50% 60%", zoom: [1.14, 1.0] },
];

export const Video01EN: React.FC = () => (
  <AbsoluteFill style={{ backgroundColor: "#2E2E2D", fontFamily: fuente }}>
    <VozEnOff id="01" carpeta="voz-en" />
    {/* Base chill propia, sin derechos (herramientas/scripts/musica_chill.py). */}
    <Audio src={staticFile("enero/audio/chill-01.wav")} volume={0.16} />
    <Montaje tomas={TOMAS_01} fundido={12} />
    <Velo />
    <Sequence durationInFrames={s2f(5.5)} name="Titular">
      <CartelaEntrada texto={"The [Holy Door]\nis open"} hasta={s2f(5.5)} tam={60} centrado arriba={260} />
    </Sequence>
    <Sequence from={s2f(V.segmentos[3].ini + 0.4)} name="CTA">
      <Boton texto="Tell us in the comments" arriba={980} tam={50} />
    </Sequence>
    {/* La llamada final no lleva subtítulo: ya la dice el botón. */}
    <SubtitulosKaraoke voz={{ ...V, segmentos: V.segmentos.slice(0, 4) }} arriba={1240} tam={54} />
  </AbsoluteFill>
);
