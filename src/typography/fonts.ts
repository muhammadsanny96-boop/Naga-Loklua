// Offline Font Loader — loads downloaded Playfair Display & Plus Jakarta Sans from public/fonts/
import { staticFile } from "remotion";

export const DISPLAY_FONT = "'PlayfairDisplayDoc', Georgia, serif";
export const BODY_FONT = "'PlusJakartaDoc', system-ui, -apple-system, sans-serif";

export const FONT_FACE_CSS = `
@font-face {
  font-family: 'PlayfairDisplayDoc';
  src: url('${staticFile("fonts/PlayfairDisplay-Bold.ttf")}') format('truetype');
  font-weight: 400 900;
  font-style: normal;
  font-display: block;
}
@font-face {
  font-family: 'PlusJakartaDoc';
  src: url('${staticFile("fonts/PlusJakartaSans-Variable.ttf")}') format('truetype');
  font-weight: 300 800;
  font-style: normal;
  font-display: block;
}
`;
