import "./index.css";
import { MyComposition } from "./Composition";
import { PruebaGrafico } from "./PruebaGrafico";
import { ComposicionesEnero } from "./enero/Composiciones";
import { ComposicionesWebinar } from "./webinar/Composiciones";
import { ComposicionesHabla } from "./habla/Habla";
import { ComposicionesPropuestas } from "./habla/Propuestas";
import { ComposicionesFebrero } from "./febrero/Feb01";

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <MyComposition />
      <PruebaGrafico />
      <ComposicionesEnero />
      <ComposicionesWebinar />
      <ComposicionesHabla />
      <ComposicionesPropuestas />
      <ComposicionesFebrero />
    </>
  );
};
