import React from "react";
import { AbsoluteFill, Composition, Easing, interpolate, OffthreadVideo, Sequence, staticFile, useCurrentFrame } from "remotion";
import "../fuentes";
import { curva, FPS, fuente, s2f } from "../enero/marca";
import { Montaje, Velo } from "../enero/Montaje";
import { CierreMarca, DURACION_CIERRE } from "../enero/CierreMarca";
import { CartelaEntrada, SubtitulosKaraoke, TitularEditorial } from "../webinar/Estilo";
import type { Voz } from "../enero/subtitulos";
import { PeregrinoCirculo } from "./PeregrinoCirculo";
import { Capas, DiaRodeado, Llenado, Nieve, SolMeses, Tachado, TuMes } from "./Animaciones";

const ESCENAS: Record<string, React.FC<any>> = {
  "peregrino-circulo": PeregrinoCirculo,
  tachado: Tachado,
  nieve: Nieve,
  "sol-meses": SolMeses,
  llenado: Llenado,
  "dia-rodeado": DiaRodeado,
  "tu-mes": TuMes,
  capas: Capas,
};
import calendario from "../../public/habla/calendario-datos.json";
import leyendas from "../../public/habla/leyendas-datos.json";
import mejorEpoca from "../../public/habla/mejor-epoca-datos.json";
import mejorEpocaEn from "../../public/habla/mejor-epoca-en-datos.json";
import inviernoEn from "../../public/habla/invierno-en-datos.json";

/**
 * Piezas habladas a cámara: la toma ya cortada (cortar_toma.py), cartelas
 * blancas con la clave en verde, planos del banco encima en los tramos
 * indicados, subtítulos por palabra y cierre de marca.
 * El audio se mezcla después con ffmpeg: aquí el vídeo va mudo.
 */
export type DatosHabla = {
  id: string;
  voz: Voz;
  /** Cartelas: texto con [clave] y \n, inicio y fin en segundos. */
  cartelas: { texto: string; ini: number; fin: number }[];
  /** Planos encima de la toma: archivo en public, inicio y fin en segundos. */
  planos: { src: string; ini: number; fin: number; encuadre?: string; velocidad?: number }[];
  cierre?: string;
  /** Antetítulo del titular de apertura (la cartela que empieza en 0). */
  etiqueta?: string;
  /** Ilustraciones animadas a pantalla completa. */
  escenas?: { tipo: string; ini: number; fin: number; props?: Record<string, unknown> }[];
};

const Plano: React.FC<{ dura: number; src: string; encuadre?: string; velocidad?: number }> = ({ dura, src, encuadre, velocidad = 0.85 }) => {
  const f = useCurrentFrame();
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
      <Montaje tomas={[{ src, ini: 0, fin: dura / FPS, velocidad, encuadre, zoom: [1.08, 1.0] }]} />
    </AbsoluteFill>
  );
};

/** Mientras está el titular (o la escena de apertura) no hay subtítulos: empiezan cuando se va. */
const sinTitulo = (d: DatosHabla): Voz => {
  const titular = d.cartelas.find((c) => c.ini === 0)?.fin ?? (d.escenas ?? []).find((e) => e.ini === 0)?.fin ?? 0;
  return { ...d.voz, segmentos: d.voz.segmentos.filter((s) => s.ini >= titular - 0.1) };
};

export const Habla: React.FC<{ datos: DatosHabla }> = ({ datos }) => (
  <AbsoluteFill style={{ backgroundColor: "#2E2E2D", fontFamily: fuente }}>
    <OffthreadVideo
      src={staticFile(`habla/${datos.id}.mov`)}
      volume={0}
      style={{ width: "100%", height: "100%", objectFit: "cover" }}
    />
    {datos.planos.map((p, j) => (
      <Sequence key={j} from={s2f(p.ini)} durationInFrames={s2f(p.fin) - s2f(p.ini)} name={`Plano ${j + 1}`}>
        <Plano dura={s2f(p.fin) - s2f(p.ini)} src={p.src} encuadre={p.encuadre} velocidad={p.velocidad} />
      </Sequence>
    ))}
    <Velo fuerza={0.6} />
    {(datos.escenas ?? []).map((e, j) => {
      const Escena = ESCENAS[e.tipo];
      return (
        <Sequence key={`e${j}`} from={s2f(e.ini)} durationInFrames={s2f(e.fin) - s2f(e.ini)} name={`Escena ${e.tipo}`}>
          <Escena {...(e.props ?? {})} />
        </Sequence>
      );
    })}
    {datos.cartelas.map((c, j) => (
      <Sequence key={j} from={s2f(c.ini)} durationInFrames={s2f(c.fin) - s2f(c.ini)} name={`Cartela ${j + 1}`}>
        {c.ini === 0 ? (
          <TitularEditorial etiqueta={datos.etiqueta ?? "CAMINO DE SANTIAGO"} texto={c.texto} hasta={s2f(c.fin)} tam={72} />
        ) : (
          <CartelaEntrada texto={c.texto} hasta={s2f(c.fin) - s2f(c.ini)} tam={58} centrado arriba={250} />
        )}
      </Sequence>
    ))}
    <SubtitulosKaraoke voz={sinTitulo(datos)} arriba={1240} tam={54} />
    <Sequence from={s2f(datos.voz.duracion + 0.4)} name="Cierre de marca">
      <CierreMarca {...(datos.cierre ? { texto: datos.cierre } : {})} />
    </Sequence>
  </AbsoluteFill>
);

const PIEZAS = [{ ...calendario, id: "calendario" }, { ...leyendas, id: "leyendas" }, { ...mejorEpoca, id: "mejor-epoca" }, { ...mejorEpocaEn, id: "mejor-epoca-en" }, { ...inviernoEn, id: "invierno-en" }] as unknown as DatosHabla[];

export const ComposicionesHabla: React.FC = () => (
  <>
    {PIEZAS.map((d) => (
      <Composition
        key={d.id}
        id={`Habla-${d.id}`}
        component={Habla}
        defaultProps={{ datos: d }}
        durationInFrames={s2f(d.voz.duracion + 0.4) + DURACION_CIERRE}
        fps={FPS}
        width={1080}
        height={1920}
      />
    ))}
  </>
);
