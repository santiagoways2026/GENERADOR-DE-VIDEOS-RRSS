import type { Montaje } from "./esquema";

/**
 * Revisa el montaje contra las reglas aprendidas de CLAUDE.md y devuelve
 * los avisos en texto. Es lo que pinta el panel de avisos en Studio.
 */
export const revisarMontaje = (m: Montaje): string[] => {
  const avisos: string[] = [];
  const s = (n: number) => n.toFixed(2).replace(".", ",");

  m.bloques.forEach((b, i) => {
    const siguiente = i + 1 < m.bloques.length ? m.bloques[i + 1].inicio : m.fin;
    const duracion = siguiente - b.inicio;
    const nombre = `«${b.nombre}»`;

    if (duracion <= 0) {
      avisos.push(`${nombre} empieza después del siguiente bloque o del final.`);
      return;
    }

    if (b.grafico.tipo !== "cierre") {
      const suma = b.tomas.reduce((a, t) => a + t.dura, 0);
      if (b.tomas.length === 0) {
        avisos.push(`${nombre} no tiene tomas.`);
      } else if (suma + 0.01 < duracion) {
        avisos.push(
          `${nombre} dura ${s(duracion)} s y sus tomas suman ${s(suma)} s: alguna se estira más allá de su final.`,
        );
      }

      const vistas = new Set<string>();
      for (const t of b.tomas) {
        if (vistas.has(t.toma)) avisos.push(`${nombre} repite «${t.toma}».`);
        vistas.add(t.toma);
      }

      if (i > 0) {
        const previas = new Set(m.bloques[i - 1].tomas.map((t) => t.toma));
        for (const t of b.tomas) {
          if (previas.has(t.toma)) {
            avisos.push(`«${t.toma}» se repite en ${nombre} y en el bloque anterior.`);
          }
        }
      }
    }

    if (b.cartela && b.grafico.tipo !== "ninguno") {
      avisos.push(`${nombre} lleva cartela y gráfico: el gráfico ya trae su titular.`);
    }
    if (b.oscurecido > 0.4) {
      avisos.push(`${nombre} oscurece más del 40 % que permite la guía.`);
    }
  });

  const cierres = m.bloques.filter((b) => b.grafico.tipo === "cierre").length;
  if (cierres === 0) avisos.push("El reel no tiene cierre de marca.");
  if (cierres > 1) avisos.push("Hay más de un cierre: un solo CTA por pieza.");

  return avisos;
};
