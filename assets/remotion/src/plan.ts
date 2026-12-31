// Coordinates belong to the final 1920 × 1080 frame. Only the photo moves.
type Plate = {file?: string; matrix?: number[][]};
type Shot = Plate & {from: number; lines: number[][][]};
type Letter = {
  text: string; start: number;
  // x, y, font size, clockwise angle in radians
  source: number[]; target: number[];
  // Optional SVG glyph in a 1000-unit em box centered on (0,0).
  outline?: string;
};
export const shots: Shot[] = [
  {from: 0, lines: [[[735,600],[960,438],[1185,600]]]},
  {from: 58, lines: [
    [[735,642],[820,600,885,636,960,700],[1035,636,1100,600,1185,642]],
    [[735,700],[820,658,885,694,960,758],[1035,694,1100,658,1185,700]]
  ]},
  {from: 130, lines: [[[620,540],[620,352.223,772.223,200,960,200],
    [1147.777,200,1300,352.223,1300,540],[1300,727.777,1147.777,880,960,880],
    [772.223,880,620,727.777,620,540]]]}
];
export const gate: Plate & {clean?: string} = {};
export const gateFrame = 233;
export const letters: Letter[] = [...'云汀学堂'].map((text,i)=>({
  text, start: gateFrame+12+15*i,
  source: [960+(i-1.5)*195,106,88,0],
  target: [960+(i-1.5)*92,[378,324,324,378][i],79,(i-1.5)*0.36]
}));
export const fall = 25;
export const finish = Math.max(...letters.map(l=>l.start+fall),gateFrame)+8;
export const frames = finish+112;
export const motto = '观澜知远　循理求真';
export const music: string = ''; // Optional file under public/
