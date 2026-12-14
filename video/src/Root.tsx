import "./index.css";
import { Composition } from "remotion";
import { format, fps } from "./brand/theme";
import { esquemaMontaje } from "./montaje/esquema";
import { metadatosMontaje, Montaje } from "./montaje/Montaje";
import { PruebaGrafico } from "./PruebaGrafico";

/**
 * Cada <Composition> es un vídeo registrado. Los reels usan `Montaje`:
 * la pieza entera está en `defaultProps`, que es lo que edita el panel de
 * Props de Studio (Cmd/Ctrl+J) y lo que su botón de guardar reescribe aquí.
 *
 * Studio solo sabe guardar en este archivo, así que los reels se registran
 * aquí y con los `defaultProps` escritos en línea, sin sacarlos a una
 * constante. Para un reel nuevo: duplicar el bloque, cambiar `id` y datos.
 */
export const RemotionRoot: React.FC = () => {
  return (
    <>
      {/* Reel del Xacobeo 2027. Los inicios de bloque caen en los arranques
          de frase de la locución, medidos sobre sus silencios. */}
      <Composition
        id="ReelXacobeo"
        component={Montaje}
        schema={esquemaMontaje}
        calculateMetadata={metadatosMontaje}
        durationInFrames={1252}
        fps={fps}
        width={format.reels.width}
        height={format.reels.height}
        defaultProps={{
          locucion: "locucion.mp3",
          volumenLocucion: 1,
          musica: "",
          volumenMusica: 0.25,
          fin: 41.74,
          avisos: true,
          bloques: [{
            nombre: "Apertura",
            inicio: 0,
            oscurecido: 0.34,
            tomas: [{
              toma: "plaza",
              dura: 1.05,
              encuadre: 50,
            }, {
              toma: "catedral-a",
              dura: 1.7,
              encuadre: 50,
            }, {
              toma: "catedral-b",
              dura: 1.7,
              encuadre: 50,
            }],
            cartela: {
              dato: "Xacobeo 2027",
              complemento: "Es Año Santo",
              entra: 0.27,
            },
            grafico: {
              tipo: "ninguno",
            },
          }, {
            nombre: "Calendario",
            inicio: 3.89,
            oscurecido: 0.42,
            tomas: [{
              toma: "catedral-torres",
              dura: 1.7,
              encuadre: 50,
            }, {
              toma: "iglesia-exterior",
              dura: 1.35,
              encuadre: 56,
            }, {
              toma: "interior-velas",
              dura: 2.1,
              encuadre: 50,
            }, {
              toma: "manos-sellando",
              dura: 1.6,
              encuadre: 28,
            }, {
              toma: "portico-sellado",
              dura: 2,
              encuadre: 30,
            }],
            cartela: null,
            grafico: {
              tipo: "calendario",
              entra: 0.8,
              seRetiraAntes: 1.93,
            },
          }, {
            nombre: "Línea de tiempo",
            inicio: 11.57,
            oscurecido: 0.42,
            tomas: [{
              toma: "campo-flores",
              dura: 1.7,
              encuadre: 50,
            }, {
              toma: "contraluz",
              dura: 1.45,
              encuadre: 50,
            }, {
              toma: "camino-abierto",
              dura: 1.2,
              encuadre: 50,
            }, {
              toma: "tunel-vegetacion",
              dura: 0.85,
              encuadre: 50,
            }, {
              toma: "grupo-mimosas",
              dura: 1.2,
              encuadre: 50,
            }],
            cartela: null,
            grafico: {
              tipo: "linea-tiempo",
              entra: 0.4,
            },
          }, {
            nombre: "Ambiente",
            inicio: 16.79,
            oscurecido: 0.3,
            tomas: [{
              toma: "brazos-alto",
              dura: 1,
              encuadre: 34,
            }, {
              toma: "brindis",
              dura: 2,
              encuadre: 42,
            }, {
              toma: "compostela",
              dura: 1.7,
              encuadre: 38,
            }, {
              toma: "credencial",
              dura: 1.05,
              encuadre: 50,
            }, {
              toma: "pareja-muros",
              dura: 1.55,
              encuadre: 40,
            }],
            cartela: {
              dato: "Así se vive",
              complemento: "un Año Santo",
              entra: 0.2,
            },
            grafico: {
              tipo: "ninguno",
            },
          }, {
            nombre: "Reservar",
            inicio: 23.86,
            oscurecido: 0.4,
            tomas: [{
              toma: "casa-rural",
              dura: 1.2,
              encuadre: 38,
            }, {
              toma: "fachada-moderna",
              dura: 1.2,
              encuadre: 40,
            }, {
              toma: "habitacion",
              dura: 2.15,
              encuadre: 62,
            }, {
              toma: "terraza",
              dura: 2.2,
              encuadre: 30,
            }, {
              toma: "mesa-exterior",
              dura: 1.45,
              encuadre: 40,
            }],
            cartela: null,
            grafico: {
              tipo: "candado",
              entra: 0.67,
              texto: "Precio bloqueado hoy",
            },
          }, {
            nombre: "Servicios",
            inicio: 31.72,
            oscurecido: 0.46,
            tomas: [{
              toma: "piernas",
              dura: 2.25,
              encuadre: 50,
            }, {
              toma: "escaleras",
              dura: 1.2,
              encuadre: 50,
            }, {
              toma: "flecha",
              dura: 1.2,
              encuadre: 58,
            }, {
              toma: "grupo-peregrinos",
              dura: 0.75,
              encuadre: 50,
            }, {
              toma: "rio-piedras",
              dura: 1,
              encuadre: 50,
            }],
            cartela: null,
            grafico: {
              tipo: "bullets",
              entra: 0.07,
              relevo: 0.57,
              items: [
                "Teléfono de asistencia 24 h",
                "Habitación y baño privados",
                "Transporte de equipajes",
                "Vehículo de asistencia",
                "App de navegación",
              ],
            },
          }, {
            nombre: "Cierre",
            inicio: 38.03,
            oscurecido: 0,
            tomas: [],
            cartela: null,
            grafico: {
              tipo: "cierre",
            },
          }],
        }}
      />
      <PruebaGrafico />
    </>
  );
};
