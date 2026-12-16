import "./index.css";
import { MyComposition } from "./Composition";
import { PruebaGrafico } from "./PruebaGrafico";
import { ComposicionesEnero } from "./enero/Composiciones";
import { ComposicionesWebinar } from "./webinar/Composiciones";
import { ComposicionesHabla } from "./habla/Habla";
import { ComposicionesPropuestas } from "./habla/Propuestas";

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <MyComposition />
      <PruebaGrafico />
      <ComposicionesEnero />
      <ComposicionesWebinar />
      <ComposicionesHabla />
      <ComposicionesPropuestas />
    </>
  );
};
