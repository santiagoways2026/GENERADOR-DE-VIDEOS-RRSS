import {
  AbsoluteFill,
  CalculateMetadataFunction,
  getRemotionEnvironment,
  Sequence,
  staticFile,
} from "remotion";
import { Audio } from "@remotion/media";
import "../fuentes";
import { brand, fontFamily, fps, margin } from "../brand/theme";
import { Bullets } from "../componentes/Bullets";
import { Cartela } from "../componentes/Cartela";
import { Logo } from "../componentes/Logo";
import { Planos } from "../componentes/Planos";
import { Cierre } from "../escenas/Cierre";
import { Calendario } from "../graficos/Calendario";
import { Candado } from "../graficos/Candado";
import { LineaTiempo } from "../graficos/LineaTiempo";
import { revisarMontaje } from "./avisos";
import type { Bloque, Montaje as MontajeProps } from "./esquema";

/**
 * Pinta cualquier reel descrito con el esquema de `esquema.ts`.
 *
 * Es el "CapCut" del proyecto: la pieza entera son datos, así que desde
 * el panel de Props de Studio se cambian tomas, cortes, textos, gráficos
 * y audio, y la vista previa responde al momento.
 */

const f = (s: number) => Math.round(s * fps);

/** Zona inferior de los gráficos, despejada de cartelas. */
const Inferior: React.FC<{ children: React.ReactNode }> = ({ children }) => (
  <AbsoluteFill
    style={{
      justifyContent: "flex-end",
      alignItems: "center",
      padding: margin,
      paddingBottom: 300,
    }}
  >
    {children}
  </AbsoluteFill>
);

const Grafico: React.FC<{ bloque: Bloque; duracion: number }> = ({ bloque, duracion }) => {
  const g = bloque.grafico;
  switch (g.tipo) {
    case "calendario":
      return (
        <Inferior>
          <Calendario desde={f(g.entra)} hasta={duracion - f(g.seRetiraAntes)} />
        </Inferior>
      );
    case "linea-tiempo":
      return (
        <Inferior>
          <LineaTiempo desde={f(g.entra)} />
        </Inferior>
      );
    case "candado":
      return (
        <Inferior>
          <Candado desde={f(g.entra)} texto={g.texto} />
        </Inferior>
      );
    case "bullets":
      return (
        <AbsoluteFill style={{ justifyContent: "center", padding: margin, paddingBottom: 200 }}>
          <Bullets desde={f(g.entra)} relevo={f(g.relevo)} items={g.items} />
        </AbsoluteFill>
      );
    default:
      return null;
  }
};

/** Panel de avisos: solo en la vista previa de Studio, nunca en el render. */
const Avisos: React.FC<{ lista: string[] }> = ({ lista }) => {
  if (lista.length === 0) return null;
  return (
    <div
      style={{
        position: "absolute",
        top: 24,
        left: 24,
        right: 24,
        padding: "20px 24px",
        borderRadius: 12,
        backgroundColor: "rgba(14, 44, 31, 0.88)",
        border: `3px solid ${brand.lime}`,
        color: brand.white,
        fontFamily,
        fontSize: 26,
        lineHeight: 1.35,
      }}
    >
      <div style={{ color: brand.lime, fontWeight: 800, marginBottom: 8 }}>
        Avisos de montaje ({lista.length}) · no salen en el render
      </div>
      {lista.map((a, i) => (
        <div key={i}>· {a}</div>
      ))}
    </div>
  );
};

export const Montaje: React.FC<MontajeProps> = (m) => {
  const env = getRemotionEnvironment();
  const verAvisos = m.avisos && env.isStudio && !env.isRendering;
  const finDe = (i: number) =>
    i + 1 < m.bloques.length ? m.bloques[i + 1].inicio : m.fin;
  const inicioCierre = m.bloques.find((b) => b.grafico.tipo === "cierre")?.inicio ?? m.fin;

  return (
    <AbsoluteFill style={{ backgroundColor: brand.forest, fontFamily }}>
      {m.locucion ? (
        <Audio src={staticFile(m.locucion)} volume={() => m.volumenLocucion} name="Locución" />
      ) : null}
      {m.musica ? (
        <Audio src={staticFile(m.musica)} volume={() => m.volumenMusica} name="Música" />
      ) : null}

      {/* La marca acompaña la pieza hasta el cierre, que ya es todo marca. */}
      <Sequence durationInFrames={Math.max(1, f(inicioCierre))} name="Marca">
        <Logo
          variante="blanco"
          ancho={240}
          style={{ position: "absolute", left: margin, bottom: margin, opacity: 0.92 }}
        />
      </Sequence>

      {m.bloques.map((b, i) => {
        const desde = f(b.inicio);
        const duracion = f(finDe(i)) - desde;
        if (duracion <= 0) return null;
        return (
          <Sequence
            key={i}
            from={desde}
            durationInFrames={duracion}
            name={`${i + 1} · ${b.nombre}`}
          >
            {b.grafico.tipo === "cierre" ? (
              <Cierre duracion={duracion} />
            ) : (
              <>
                <Planos
                  total={duracion}
                  overlay={b.oscurecido}
                  lista={b.tomas.map((t) => ({
                    src: t.toma,
                    dura: t.dura,
                    encuadre: t.encuadre === 50 ? undefined : `${t.encuadre}% 50%`,
                  }))}
                />
                {b.cartela && b.cartela.dato ? (
                  <Cartela
                    principal={b.cartela.dato}
                    secundaria={b.cartela.complemento || undefined}
                    desde={f(b.cartela.entra)}
                  />
                ) : null}
                <Grafico bloque={b} duracion={duracion} />
              </>
            )}
          </Sequence>
        );
      })}

      {verAvisos ? <Avisos lista={revisarMontaje(m)} /> : null}
    </AbsoluteFill>
  );
};

/** La duración del vídeo sale del campo `fin`, así se cambia desde Props. */
export const metadatosMontaje: CalculateMetadataFunction<MontajeProps> = ({ props }) => ({
  durationInFrames: Math.max(1, f(props.fin)),
});
