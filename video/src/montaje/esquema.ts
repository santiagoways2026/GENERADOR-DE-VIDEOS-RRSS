import { z } from "zod";
import { TOMAS } from "./tomas";

/**
 * El formato de un reel como datos.
 *
 * Todo lo que aparece en el panel de Props de Studio sale de aquí: cada
 * campo es un control (desplegable, deslizador, texto). Lo que se cambia
 * allí se ve al momento en la vista previa y, con el botón de guardar, se
 * escribe de vuelta en Composition.tsx.
 *
 * Los tiempos van en segundos, que es como se leen en la locución.
 */

const toma = z.object({
  /** Plano de public/brutos. La lista se regenera con `npm run tomas`. */
  toma: z.enum(TOMAS),
  /** Lo que dura de verdad el plano en el bruto, en segundos. */
  dura: z.number().min(0.2).max(10),
  /** Encuadre horizontal del recorte vertical: 0 izquierda, 50 centro, 100 derecha. */
  encuadre: z.number().min(0).max(100).step(1),
});

const cartela = z.object({
  /** Placa blanca: el dato. */
  dato: z.string(),
  /** Placa olivo: el complemento. Sale en mayúsculas. */
  complemento: z.string(),
  /** Segundos desde que empieza el bloque. */
  entra: z.number().min(0),
});

const grafico = z.discriminatedUnion("tipo", [
  z.object({ tipo: z.literal("ninguno") }),
  z.object({
    tipo: z.literal("calendario"),
    entra: z.number().min(0),
    /** Segundos antes del final del bloque en que se retira. */
    seRetiraAntes: z.number().min(0),
  }),
  z.object({
    tipo: z.literal("linea-tiempo"),
    entra: z.number().min(0),
  }),
  z.object({
    tipo: z.literal("candado"),
    entra: z.number().min(0),
    texto: z.string(),
  }),
  z.object({
    tipo: z.literal("bullets"),
    entra: z.number().min(0),
    /** Segundos entre un punto y el siguiente. */
    relevo: z.number().min(0.1),
    items: z.array(z.string()),
  }),
  z.object({
    /** Cierre de marca a pantalla completa. Ignora las tomas. */
    tipo: z.literal("cierre"),
  }),
]);

const bloque = z.object({
  nombre: z.string(),
  /** Arranque del bloque, en segundos. Debe caer en un inicio de frase. */
  inicio: z.number().min(0),
  /** Oscurecido sobre el metraje para que el texto se lea. 0 a 0,5. */
  oscurecido: z.number().min(0).max(0.5),
  tomas: z.array(toma),
  /** Cartela superior. null si el bloque no la lleva. */
  cartela: cartela.nullable(),
  grafico,
});

export const esquemaMontaje = z.object({
  /** Archivo de public/. Vacío si la pieza no lleva voz. */
  locucion: z.string(),
  volumenLocucion: z.number().min(0).max(1),
  /** Archivo de public/. Vacío si no lleva música. */
  musica: z.string(),
  volumenMusica: z.number().min(0).max(1),
  /** Final del reel, en segundos. */
  fin: z.number().min(1),
  /** Avisos de montaje sobre la vista previa. Nunca salen en el render. */
  avisos: z.boolean(),
  bloques: z.array(bloque),
});

export type Montaje = z.infer<typeof esquemaMontaje>;
export type Bloque = z.infer<typeof bloque>;
