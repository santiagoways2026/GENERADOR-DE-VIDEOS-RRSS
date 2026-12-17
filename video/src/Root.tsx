import "./index.css";
import { MyComposition } from "./Composition";
import { PruebaGrafico } from "./PruebaGrafico";
import { ComposicionesEnero } from "./enero/Composiciones";
import { ComposicionesWebinar } from "./webinar/Composiciones";
import { ComposicionesHabla } from "./habla/Habla";
import { ComposicionesPropuestas } from "./habla/Propuestas";
import { ComposicionesFebrero } from "./febrero/Feb01";
import { ComposicionFeb02 } from "./febrero/Feb02";
import { ComposicionesSerie } from "./febrero/FebSerie";
import { ComposicionFeb01EN } from "./febrero/Feb01EN";
import { ComposicionFeb02EN } from "./febrero/Feb02EN";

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
      <ComposicionFeb02 />
      <ComposicionesSerie />
      <ComposicionFeb01EN />
      <ComposicionFeb02EN />
    </>
  );
};
