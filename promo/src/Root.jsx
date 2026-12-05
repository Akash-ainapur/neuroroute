import { Composition } from "remotion";
import { Promo, FPS, TOTAL } from "./Promo";
import { Explainer, EX_TOTAL } from "./Explainer";

export const Root = () => (
  <>
    <Composition id="Promo" component={Promo} durationInFrames={TOTAL} fps={FPS} width={1920} height={1080} />
    <Composition id="Explainer" component={Explainer} durationInFrames={EX_TOTAL} fps={FPS} width={1920} height={1080} />
  </>
);
