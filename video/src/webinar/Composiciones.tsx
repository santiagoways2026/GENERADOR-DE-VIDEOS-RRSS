import React from "react";
import { Composition } from "remotion";
import { FPS } from "../enero/marca";
import d01 from "../../public/webinar/01.json";
import d03 from "../../public/webinar/03.json";
import d06 from "../../public/webinar/06.json";
import d07 from "../../public/webinar/07.json";
import d08 from "../../public/webinar/08.json";
import d10 from "../../public/webinar/10.json";
import d15 from "../../public/webinar/15.json";
import { type DatosWebinar, Webinar } from "./Webinar";
import { DURACION_CIERRE } from "./Cierre";

const SHORTS = [
  { ...d01, id: "01" },
  { ...d03, id: "03" },
  { ...d06, id: "06" },
  { ...d07, id: "07" },
  { ...d08, id: "08" },
  { ...d10, id: "10" },
  { ...d15, id: "15" },
] as unknown as DatosWebinar[];

export const ComposicionesWebinar: React.FC = () => (
  <>
    {SHORTS.map((d) => (
      <Composition
        key={d.id}
        id={`Webinar${d.id}`}
        component={Webinar}
        defaultProps={{ datos: d }}
        durationInFrames={Math.round(d.duracion * FPS) + DURACION_CIERRE}
        fps={FPS}
        width={1080}
        height={1920}
      />
    ))}
  </>
);
