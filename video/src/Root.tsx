import "./index.css";
import { MyComposition } from "./Composition";
import { PruebaGrafico } from "./PruebaGrafico";
import { ComposicionesShorts } from "./shorts/Composiciones";
import { ComposicionPaula } from "./paula/ShortPaula";
import { ComposicionCierreV } from "./paula/CierreBrandbookV";
import { ComposicionesXacobeo } from "./xacobeo/Composiciones";
import { ComposicionesWebinar } from "./webinar/Webinar";
import { ComposicionesYtWebinar } from "./ytweb/Ventanas";
import { ComposicionesHilaryYT } from "./hilary/HilaryYT";
import { ComposicionesPortadaYT, ComposicionPortadaCanal, ComposicionPortadaPaula, ComposicionesPortadaPeregrina } from "./ytweb/PortadaYT";
import { ComposicionGraciasEquipo } from "./navidad/GraciasEquipo";

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <MyComposition />
      <PruebaGrafico />
      <ComposicionesShorts />
      <ComposicionPaula />
      <ComposicionCierreV />
      <ComposicionesXacobeo />
      <ComposicionesWebinar />
      <ComposicionesYtWebinar />
      <ComposicionesHilaryYT />
      <ComposicionesPortadaYT />
      <ComposicionPortadaCanal />
      <ComposicionPortadaPaula />
      <ComposicionesPortadaPeregrina />
      <ComposicionGraciasEquipo />
    </>
  );
};
