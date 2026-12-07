export const TOOLS = [
  ["Argo CD", "#EF7B4D"],
  ["React Native", "#61DAFB"],
  ["ClickHouse", "#F5C400"],
  ["DuckDB", "#E8D500"],
  ["Claude Code", "#D97757"],
  ["Codex", "#7C4DFF"],
  ["DeepSeek Harness", "#4D6BFE"],
  ["Grok Build", "#8A8F98"],
];
const I = "inter-latin-wght-normal", N = "newsreader-latin-wght-normal", H = "gochi-hand-400";
export const TEXTS = [
  { id: "tag", font: I, wght: 600, size: 15, text: "draven.garden" },
  { id: "title", font: N, wght: 500, size: 74, text: "Draven Garden", tracking: -0.02 },
  { id: "lede1", font: N, wght: 400, size: 24, text: "Books, writing, daily tech notes and software," },
  { id: "lede2", font: N, wght: 400, size: 24, text: "grown slowly, out in the open." },
  { id: "hand", font: H, size: 25, text: "welcome in ~ mind the robots" },
  ...TOOLS.map(([t]) => ({ id: `chip:${t}`, font: I, wght: 500, size: 15, text: t })),
];
