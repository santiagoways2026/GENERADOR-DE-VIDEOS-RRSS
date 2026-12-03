import React from "react";
import { Composition } from "remotion";
import { FPS } from "../enero/marca";
import d01 from "../../public/webinar/01.json";
import { type DatosWebinar, Webinar } from "./Webinar";

const SHORTS = [{ ...d01, id: "01" }] as unknown as DatosWebinar[];

export const ComposicionesWebinar: React.FC = () => (
  <>
    {SHORTS.map((d) => (
      <Composition
        key={d.id}
        id={`Webinar${d.id}`}
        component={Webinar}
        defaultProps={{ datos: d }}
        durationInFrames={Math.round(d.duracion * FPS)}
        fps={FPS}
        width={1080}
        height={1920}
      />
    ))}
  </>
);
