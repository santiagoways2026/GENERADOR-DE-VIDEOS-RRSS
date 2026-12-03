import "./index.css";
import { MyComposition } from "./Composition";
import { PruebaGrafico } from "./PruebaGrafico";
import { ComposicionesEnero } from "./enero/Composiciones";
import { ComposicionesWebinar } from "./webinar/Composiciones";

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <MyComposition />
      <PruebaGrafico />
      <ComposicionesEnero />
      <ComposicionesWebinar />
    </>
  );
};
