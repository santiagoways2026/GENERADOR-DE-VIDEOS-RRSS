# Santiago Ways · Vídeo

Producción de vídeo de marca escrita como código, con Remotion. Sustituye al
montaje manual en Canva para las piezas que se repiten: reels, cartelas,
mapas de ruta y gráficos de dato.

## Estructura

| Carpeta | Qué hay |
| --- | --- |
| `video/` | El proyecto Remotion. Aquí se monta y se exporta |
| `docs/` | La guía de marca oficial, edición 2026 |
| `herramientas/mapas-vfx/` | Los dos configuradores de mapas animados |
| `herramientas/motion-kit/` | El kit de cartelas y overlays |
| `herramientas/scripts/` | Utilidades para preparar metraje |

## La marca, en lo que afecta al vídeo

Los tokens están en `video/src/brand/theme.ts`. Ese archivo es la traducción
de la guía; si la guía cambia, se cambia ahí y nada más.

Reglas que condicionan cada pieza:

- Paleta y ratio de la guía 2026 (`paleta` en `theme.ts`): blanco `#FFFFFF`
  50 %, verde Ways `#7AA606` 30 %, verde sendero `#506718` 10 % para cajas y
  palabras clave, grafito `#2E2E2D` 7 % para el texto, apoyo 3 %. En piezas
  nuevas, nada de lima ni bosque.
- Nada de negro puro: la tinta es el grafito `#2E2E2D`.
- Texto blanco sobre olivo. Texto bosque sobre lima. Siempre.
- La marca nunca se escribe como texto. Se usa el archivo de logo.
- Un solo CTA por pieza.
- Movimiento: fade más desplazamiento corto con `cubic-bezier(0.22,0.61,0.36,1)`.
  Nunca rebote.
- Tipografía: Montserrat, Manrope, Poppins. Empaquetada con el proyecto.
- Formatos: 1080x1920 reels, 1080x1080 feed, 1280x720 YouTube. Márgenes 56 px
  como mínimo.

## Brandbook 2027 (vigente, manda sobre todo lo anterior)

El PDF oficial está en `docs/Santiago_Ways_Brandbook_2027.pdf`. Si algo de
este archivo o de `theme.ts` lo contradice, gana el PDF. Lo que afecta al vídeo:

- **Una sola familia: Montserrat.** Pesos de 400 a 800. Titular 72 ExtraBold,
  sección 44 Bold, lectura 32 Regular, etiqueta 24 Bold. Interlineado 1,1 en
  titulares y 1,5 en texto. Nada de Manrope ni Poppins.
- **Titulares en minúscula de frase** ("Tu Camino empieza aquí"), nunca todo en
  mayúsculas. Mayúsculas solo en antetítulos y etiquetas pequeñas
  ("CAMINO FRANCÉS").
- **El subrayado SW:** una sola parte del titular va en placa verde Ways
  `#7AA606` con letra blanca. Es la marca del sistema.
- **Paleta y ratio:** blanco `#FFFFFF` 50 %, verde Ways `#7AA606` 30 %, verde
  sendero `#506718` 10 % (cajas oscuras y palabras clave), grafito `#2E2E2D`
  7 % (texto), apoyo 3 % (`#6F6F6E`, `#E8E8E6`, `#FAFFEE`).
- **Qué letra sobre qué fondo:** grafito sobre blanco; sendero sobre blanco
  para titulares y palabras en verde; blanco sobre sendero; blanco sobre verde
  Ways solo en negrita; verde Ways sobre blanco nunca como texto. Nunca verde
  sobre verde.
- **Degradado** solo en cajas de fondo verde Ways: 135°, de `#7AA606` a
  `#628A04`, muy sutil. CTA, etiquetas, subrayados, líneas y textos, planos.
  Las cajas llevan sombra `0 8px 32px` grafito al 12 %; botones, etiquetas y
  subrayados, sin sombra.
- **CTA:** verde con letra blanca sobre blanco; sobre foto, blanco con letra
  verde. Uno por pieza.
- **Logo sobre foto, siempre en blanco.** Horizontal arriba a la izquierda,
  sobre cielo o zona lisa, un cuarto del ancho; o isotipo pequeño arriba a la
  derecha, nunca sobre caras. Sobre fondo blanco, en verde Ways. El logo no
  cambia y no se escribe como texto.
- **Shorts y reels (p. 34):** subtítulos con la palabra remarcada siempre en
  fondo verde Ways y letra blanca. Miniatura siempre en YouTube Shorts y,
  cuando se pueda, en Instagram y TikTok. La cartela de cierre es opcional:
  contenido orgánico, no hace falta cerrar con logo.
- **YouTube (p. 31-32):** cinco piezas animadas: cabecera (logo y web sobre
  verde con la concha de marca de agua), capítulo (antetítulo + titular con
  subrayado SW), etapa (tramo y km), texto sobre vídeo (frase clave con
  subrayado SW) y mapa. Cierre: pantalla blanca con logo y un único CTA
  (suscribirse o reservar). Miniaturas sobrias: titular grande con una sola
  parte subrayada en verde.

Al adaptar piezas antiguas al brandbook: cambiar lo mínimo. Mismo montaje,
cortes, planos y textos; solo tipografía, color, mayúsculas, subrayado SW,
logo y cierre.

## Shorts: plantilla obligatoria (diciembre de 2026, manda sobre el estilo de noviembre)

Todo short que se pida sale **siempre igual** que la referencia "Un pueblo
trasladado piedra a piedra" (Portomarín), siguiendo el brandbook. Hoja de
fotogramas y detalle en `docs/referencias/short-portomarin-*.jpg`. Lo que no
salga aquí se rige por el brandbook y por el estilo de noviembre de abajo.

- **Formato:** 1080x1920, 30 fps, 20-30 s. La persona a cámara en plano real,
  con un sitio reconocible detrás. Voz del propio plano.
- **Titular de apertura (0-3 s):** tarjeta blanca redondeada arriba a la
  izquierda, sobre la persona hablando. Tres líneas en Montserrat ExtraBold,
  minúscula de frase, grafito; la palabra clave en placa verde Ways con letra
  blanca ("Un pueblo / trasladado / piedra a piedra"). Sin subtítulos mientras
  está.
- **Recurso en grande:** en cuanto la voz cuenta algo que se puede ver
  (embalse, puente, piedras, habitación), plano a pantalla completa de eso
  mismo, cortes secos, una toma por idea, ninguna repetida. Se vuelve a la
  persona para la frase de cierre y el CTA.
- **Cartela de lugar:** barra verde sendero `#506718` arriba, a lo ancho
  dentro de la zona segura, con antetítulo pequeño en blanco ("Trasladado
  piedra a piedra") y el nombre en blanco ExtraBold ("Portomarín"). Sale al
  nombrar el sitio, sobre recurso, y dura unos segundos.
- **Subtítulos:** palabra a palabra (una a tres palabras en pantalla), a media
  altura del encuadre (y ≈ 600-700), Montserrat ExtraBold blanco con sombra
  suave; la palabra que suena en placa verde Ways con letra blanca. Nunca
  sobre una cara: si la persona está en plano, van por encima de su cabeza.
- **CTA:** uno solo, el que dice en voz ("¡Síguenos ...!"), sobre la persona.
- **Final:** sin cartela ni logo; acaba 0,25 s después de la última palabra.
- **Antes de entregar:** hoja de fotogramas cada segundo y comparar con la de
  referencia lado a lado.

## Estilo de los shorts (aprobado en noviembre de 2026, se aplica siempre)

La referencia es el short "How do you actually get the Compostela?"
(`03-como-conseguir-compostela`). Cada short nuevo o rehecho sale así:

- **Principio:** plano real con el titular encima (blanco con contorno
  grafito y la parte clave en placa verde Ways). Sin fondo blanco y sin
  subtítulos mientras está el titular.
- **Gráficos limpios** (`video/src/shorts/Graficos.tsx`): tarjetas blancas de
  esquinas 22 px con la sombra de la marca, o en verde sendero para el dato
  clave; iconos sobre verde Ways con el degradado de 135°; listas que entran
  escalonadas y pasos que se marcan con un check cuando se dicen. Arriba, en
  la zona segura, y sin tapar caras. Textos grandes: nada por debajo de 28 px.
- **Ritmo:** recursos del Camino cubriendo las frases que se pueden ilustrar,
  cortinilla verde en algún cambio de bloque y acercamientos suaves (entran en
  1,2 s y salen en 0,8 s, escala 1,08) en las frases clave.
- **Un solo CTA:** el que la persona dice en voz (p. ej. "Ask us below").
- **Subtítulos:** una línea, mayúsculas y minúsculas con mayúscula al empezar
  frase, palabra activa en placa verde Ways, nunca encima de una cara.
- **Sonido:** voz del propio plano y efectos al 65 % (`EFECTOS` en `theme.ts`).
- **Portada:** siempre, con la tarjeta blanca de `PortadaShort.tsx` sobre una
  foto propia que no se repita con otras portadas.
- Antes de entregar: revisar el vídeo entero en hoja de fotogramas y ser
  crítico (legibilidad en móvil, caras, un CTA, brandbook).

## Vídeos largos de YouTube (aprobado en diciembre de 2026 con Hilary 1, se aplica siempre)

La referencia es "Portuguese Coastal Camino" (Hilary 1): composición
`HilaryYT` en `video/src/hilary/HilaryYT.tsx` y el plan que genera sus
piezas, `herramientas/scripts/hilary/plan_v1_recursos.py`. Un vídeo largo
nuevo se monta copiando ese esquema: base limpia de la persona hablando y,
encima, piezas colocadas por palabras de la transcripción.

- **Apertura:** 3 s de portada blanca con el logo y el titular. En el gancho,
  si nombra varias cosas seguidas ("ocean, wooden boardwalks, fishing
  villages"), clips pequeños a la izquierda con borde difuminado (nunca marco
  blanco), arriba, sin comerse el hombro ni la cara.
- **Cierre:** el del brandbook (`cola: 5`): tras la última frase, fundido a
  blanco con el logo verde, un único CTA "Subscribe" y la web. Es el que
  gusta; no se hacen dos versiones salvo que se pida.
- **Cartelas:** todas a la izquierda, con la persona en el centro. Si hay dos
  opciones (Porto/Baiona), una a cada lado y **del mismo verde**. Texto en una
  sola línea: si no cabe, la tarjeta se ensancha. Entrada palabra a palabra
  con desenfoque y un brillo suave que cruza la tarjeta.
- **Nunca una cartela encima de un mapa.** El plan ya lo impide: la cartela
  espera a que acabe el mapa, y si le quedaría un fogonazo, se quita.
- **Recurso siempre en grande** (voz en off), a pantalla completa. Solo los
  clips verticales van en ventana a la izquierda, y solo si no chocan con
  una cartela.
- **Cada recurso ilustra lo que se dice en ese momento, y solo eso:** comida
  solo cuando habla de comida (y entonces toda la que haya, plato a plato,
  con cortes secos); albergue = literas, no habitación de hotel; "small day
  pack" = mochila pequeña de verdad; si nombra un sitio (Cíes, Oia), sale ese
  sitio.
- **Ningún clip repetido en todo el vídeo**, ni la misma toma de un montaje
  de recursos (`PLANOS-RECURSO.mp4` tiene tomas de 1,25 a 3 s: mirar
  `planos.txt` y no partir una toma por la mitad).
- **Peregrinos caminando** en cualquier tramo de más de 15 s en el que solo
  salga la persona hablando.
- **Efectos de sonido discretos:** whoosh solo al entrar un mapa; nada de
  whoosh encima de la voz; pops al 30 %.
- **Revisión antes de entregar:** hoja de fotogramas cada 1-1,5 s de todo el
  vídeo y fotogramas sueltos (`npx remotion still`) de cada cambio. Las
  notas de la persona llegan con el minuto del vídeo entregado: restar los
  3 s de portada para ir al tiempo de la base.

### Sincronía de labios (error que ya pasó y no puede repetirse)

`limpiar_bruto.py` y `recortar_silencios.py` cortan en muchos trozos y los
juntan con el concat de ffmpeg. En Hilary 1 la voz se fue adelantando unos
3 ms por corte, hasta 0,4 s al final: a mitad de vídeo la boca ya no casaba.
Después de hacer un limpio, **comprobar la sincronía** en varios puntos
(principio, mitad, final) comparando con el bruto. Si se ha ido, no se toca la
voz (los tiempos de todo dependen de ella): se rehace la imagen con
`herramientas/scripts/hilary/resincronizar_base.py`, que corta cada trozo del
bruto donde está de verdad su voz.

## Zonas seguras de reels y shorts (1080x1920), plantilla TikTok/Instagram

A rajatabla, ningún texto ni gráfico fuera de la zona blanca:

- Arriba: y 219 como mínimo. Lados: x 85 a 1018.
- Desde y 1088 hacia abajo, nada pasa de x 885 (botones de la red).
- Abajo: el texto no baja de y 1365 (entre x 498 y 885 se puede llegar a 1475).
- Subtítulos: de x 225 a 855, con la línea en y 1200 (o arriba, en 620, si
  tapan una cara). Gráficos: margen lateral 96 y arriba 230.
- Sin pausa al final: el short acaba 0,25 s después de la última palabra
  (medida en el audio, no con Whisper), sin cartela verde. Así no se va la
  gente y el bucle sigue.

## Cómo se ven los textos

Las cartelas replican las del kit de motion graphics, no se inventan:

- Placa blanca arriba con el dato en bosque, peso 800, esquinas `6px 6px 0 0`.
- Placa olivo debajo con el complemento en blanco, esquinas `0 6px 6px 6px`.
  **En mayúsculas y peso negro**, nunca en minúsculas.
- Entran con barrido lateral (`clip-path`), 27 fotogramas, con 14 de relevo
  entre placas. No con un fundido.
- Pocas por pieza. Si el bloque lleva un gráfico, el gráfico ya trae su
  titular y la cartela sobra.

El texto vive en la mitad superior. Los gráficos, en la inferior.

Los subtítulos no salen mientras está el titular del principio: empiezan
cuando el titular se va (prop `trasTitular` de `Subtitulos`). Van en
mayúsculas y minúsculas, tal como se habla; nunca todo en mayúsculas.
Siempre en una sola línea: si no cabe, la letra se reduce.

## Reglas de montaje aprendidas

Estas salieron de revisar piezas reales y ahorran repetir errores:

1. **Comprobar los planos antes de cortar.** Los brutos son compilaciones y
   ninguna toma pasa de 2,75 segundos. Un corte de cuatro segundos se come el
   plano siguiente y aparece un salto a mitad de escena.
   `python3 herramientas/scripts/planos.py bruto.mp4` da los límites exactos.
2. **Repartir la duración, no fijarla.** El componente `Planos` reparte el
   bloque en proporción a lo que dura de verdad cada toma, así ninguna se
   estira más allá de su final.
3. **Encuadrar cada plano.** Un bruto horizontal recortado a vertical pierde
   los laterales, y ahí es donde suele estar la gente. Revisar plano a plano y
   poner `encuadre` donde haga falta.
4. **Ninguna toma repetida entre bloques contiguos.** Al volver parece un
   error de montaje.
5. **Los cortes se apoyan en la locución.** Se miden los silencios del audio y
   cada bloque arranca cuando empieza la frase que ilustra.
6. **Cortar la voz en un silencio real, nunca por los tiempos de Whisper.**
   Whisper da finales de palabra demasiado pronto ("Camino" acababa 0,5 s
   después de lo que decía). Medir la energía del audio y cortar donde baja
   de verdad, con unas décimas de margen. Si no hay pausa, elegir otra frase.
7. **Un gráfico no puede tapar una cara.** Si el plano tiene gente en el
   centro, va donde el gráfico ya se ha retirado.

## Reglas técnicas de Remotion

- **Usar `OffthreadVideo`, no el `Video` de `@remotion/media`**: este último
  ignora `objectFit` y el clip sale en banda en lugar de recortado.
- **La voz de un plano sale del propio plano.** Se corta cada tramo con
  imagen y audio juntos (`herramientas/scripts/cortar_tramos.py`) y se pega
  tal cual. El `Audio` de `@remotion/media` ignora `trimBefore` al renderizar:
  con él la voz sonaba desde el segundo 0 y no casaba con la imagen.
- `package.json` declara `sideEffects`: cualquier módulo que solo se importe
  por su efecto (como `fuentes.ts`) tiene que estar en esa lista o el
  empaquetador lo descarta y el render sale con la fuente de sistema.
- Las animaciones CSS no se renderizan. Todo el movimiento sale de
  `interpolate()` sobre `useCurrentFrame()`.
- `interpolate` va dentro del `style`, para que se pueda editar desde Studio.
- Las escenas usan `Interactive.Div` para que los textos se puedan cambiar en
  Studio y se escriban solos en el código.
- Las fuentes se empaquetan con `@fontsource`, no se descargan de Google: así
  el render sale igual en cualquier máquina y funciona sin conexión.

## Comandos

```bash
cd video
npm install
npm run dev                                   # Studio, preview editable
npx remotion render ReelXacobeo salida.mp4    # Exportar
```

No hace falta pasar ninguna opción de navegador: `remotion.config.ts` detecta
un Chromium ya instalado si lo hay, que es lo que permite renderizar en las
sesiones de Claude Code en la web, donde la descarga del Chrome de Remotion
está bloqueada.

## Preparar metraje

```bash
python3 herramientas/scripts/planos.py bruto.mp4      # dónde empieza cada toma
python3 herramientas/scripts/catalogar.py bruto.mp4 hoja.jpg   # verlo de un vistazo
```

Los planos recortados viven en `video/public/brutos/`. Los brutos completos no
entran en el repositorio: pesan y se sustituyen a menudo.

## Fotos y metraje propio

Fotos para portadas y piezas, por orden de preferencia (carpetas de Drive
públicas, se bajan con `gdown`):

1. Fotos propias: `14Zt6wd_1ctJq2x__1bvvPulmDBHdmd3U`. Primera opción.
2. Fotos de clientes: `1FuBc-gAoj-eQj_Dk6-wC1UTtS1yLDHnM`.
3. Stock: `1aSS8NGQ7F8pD_RK4zs72qzClRqlvGqap`. Solo si hace falta y tiene sentido.

Metraje propio del Camino en vertical (DJI e iPhone):
`1uqIc7g442woz-sHalNrjBYkZPsUge8nk` (brutos sueltos). En la carpeta
`1f-jQx7NilhcomXzZgqJwDvVbGjz-Bcvs` las subcarpetas "Short N" y "Video
youtube cliente" son Paula hablando a cámara: no son recurso de stock.

Portadas de shorts (`video/src/shorts/PortadaShort.tsx`): foto a sangre y
una tarjeta blanca redondeada, algo girada, con el titular en tres líneas:
grafito, la línea clave en placa verde Ways con letra blanca y tres trazos
verdes de énfasis, y grafito. Nada de estilo pegatina ni vieira.

## Lo que no se hace

- Escribir a mano un rótulo o cartela que antes era una imagen del kit (por
  ejemplo "Camino Expert"). Si no está el archivo del kit, no se pone.
- El gancho sobre fondo blanco con la persona recortada (la "cartela blanca
  del principio"). Se empieza con el plano real y el titular encima.
- La placa blanca en las cartelas. Se mantiene la cartela, pero al estilo
  del brandbook (texto sobre vídeo): el dato en blanco con contorno grafito y
  el complemento en placa verde Ways con letra blanca, en minúscula de frase.

- Contadores de cuenta atrás ni "últimas plazas".
- Cifras sin fuente en pantalla, sobre todo en piezas ancladas mucho tiempo.
- Promesas de precio que no se puedan sostener.
- Gradientes ajenos a la marca, glassmorphism, texturas digitales abstractas.
- Fotografía en blanco y negro, sobresaturada, con grano o de stock genérico.
