/**
 * Regenera src/montaje/tomas.ts con los planos que hay en public/brutos.
 *
 * Es la lista que aparece en el desplegable "toma" del editor de Studio.
 * Ejecutar despues de anadir o quitar planos:  npm run tomas
 */
import { readdirSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const raiz = join(dirname(fileURLToPath(import.meta.url)), "..");
const tomas = readdirSync(join(raiz, "public", "brutos"))
  .filter((f) => f.endsWith(".mp4"))
  .map((f) => f.replace(/\.mp4$/, ""))
  .sort();

const salida = `// Generado por scripts/tomas.mjs. No editar a mano: npm run tomas
export const TOMAS = [
${tomas.map((t) => `  "${t}",`).join("\n")}
] as const;
`;
writeFileSync(join(raiz, "src", "montaje", "tomas.ts"), salida);
console.log(`${tomas.length} tomas en src/montaje/tomas.ts`);
