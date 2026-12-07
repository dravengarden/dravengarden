// Generates the GitHub profile art from the Garden robot renderers.
// usage: python3 textpath.py <garden>/public/fonts < specs.json > text.json
//        node gen.mjs <garden>/src/design/robots.ts text.json <outDir>
// Robots and fonts come from the Garden repo (dravengarden/garden).
import { readFileSync, writeFileSync, mkdirSync } from "node:fs";
import { TOOLS } from "./texts.mjs";

const [robotsPath, textPath, out] = process.argv.slice(2);
const R = await import(robotsPath);
const T = JSON.parse(readFileSync(textPath, "utf8"));
mkdirSync(`${out}/robots`, { recursive: true });

const PURPLE = { light: "#7C4DFF", dark: "#A77BFF" };
const THEME = {
  light: { card: "#FFF9EC", surface: "#FFFFFF", line: "#EADFCB", sunk: "#F3E9D4", ink: "#2A1D0E", muted: "#7D6E5C", panel: "#ECE6F7" },
  dark: { card: "#1B1E1C", surface: "#1E211F", line: "#323632", sunk: "#272A28", ink: "#EEEADF", muted: "#A7AAA1", panel: "#DCD4EC" },
};

const STYLE = `<style>.p-eyes2,.p-notes,.p-scribble,.p-spark,.p-puff{display:none}.lg-eye{transform-box:fill-box;transform-origin:center;animation:blink 5.5s infinite}@keyframes blink{0%,92%,100%{transform:scaleY(1)}95%{transform:scaleY(.12)}}</style>`;
const place = (svg, x, y) => svg.replace("<svg ", `<svg x="${x}" y="${y}" overflow="visible" `);
const text = (id, x, y, fill) => `<path transform="translate(${x} ${y})" d="${T[id].d}" fill="${fill}"/>`;
// Crisp Bip (same drawing as the avatars): robot coordinates, centre ~(480,131).
const BIP_DEFS = `<radialGradient id="bip-bulb" cx=".38" cy=".32" r=".8"><stop offset="0" stop-color="#B08CFF"/><stop offset=".55" stop-color="#7C4DFF"/><stop offset="1" stop-color="#5B2FC9"/></radialGradient>`;
const BIP = `<g transform="rotate(-7 480 138)"><g stroke="#5A4A3E" stroke-width="1.5" stroke-linejoin="round" stroke-linecap="round"><path d="M480 121.2c-.3-2.9.1-5.6.2-8.4" fill="none"/><path d="M467 121.4C476 120.6 488.6 121.4 493 121.1 497.6 120.9 500.9 124.2 501.1 128.7 501.5 136 501.4 142.6 501 148 500.7 152.6 497.6 155.7 493 155.8 483.4 156.4 474 156.2 467 155.9 462.4 155.7 459.3 152.6 459.1 148 458.7 141 458.8 134.2 459 129 459.2 124.5 462.4 121.6 467 121.4Z" fill="#FFFDF6"/><circle class="lg-eye" cx="472" cy="137.6" r="4.8" fill="#2A1D14" stroke="none"/><circle class="lg-eye" cx="488" cy="137.6" r="4.8" fill="#2A1D14" stroke="none"/></g><path d="M471.6 104.8a9 9 0 0 0 0 9.6M488.6 104.8a9 9 0 0 1 0 9.6" fill="none" stroke="#8E5BD8" stroke-width="1.5" stroke-linecap="round" opacity=".85"/><path d="M480.2 105.1c2.6 0 4.4 2 4.3 4.5-.1 2.5-2 4.3-4.5 4.3s-4.4-1.9-4.3-4.5c.1-2.4 2-4.3 4.5-4.3Z" fill="url(#bip-bulb)"/></g>`;
const defs = R.SKETCH_DEFS.match(/<defs>[\s\S]*<\/defs>/)[0].replace("</defs>", `${BIP_DEFS}</defs>`);
const bipAt = (cx, cy, scale) => `<g transform="translate(${cx} ${cy}) scale(${scale}) translate(-480 -131)">${BIP}</g>`;

function banner(mode) {
  const c = THEME[mode];
  const tagW = T.tag.w + 46;
  const art = [
    place(R.doodleSvg("pot", 64), 690, 52),
    place(R.doodleSvg("plane", 58), 1168, 54),
    place(R.castSvg("lumen", 140), 706, 172),
    bipAt(954, 156, 3.1),
    place(R.castSvg("ticker", 140), 1072, 164),
  ].join("");
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 360" role="img" aria-label="Draven Garden — books, writing, daily tech notes and software">
<title>Draven Garden</title>${defs}${STYLE}
<rect x="12" y="12" width="1256" height="336" rx="24" fill="${c.card}" stroke="${c.line}" stroke-width="2"/>
<rect x="60" y="52" width="${tagW}" height="32" rx="16" fill="${c.sunk}"/>
<circle cx="80" cy="68" r="5" fill="${PURPLE[mode]}"/>
${text("tag", 94, 73.5, c.ink)}
${text("title", 58, 176, c.ink)}
${text("lede1", 60, 226, c.muted)}
${text("lede2", 60, 258, c.muted)}
${text("hand", 60, 312, PURPLE[mode])}
<rect x="656" y="28" width="596" height="304" rx="18" fill="${c.panel}"/>
${art}
</svg>
`;
}

function stack(mode) {
  const c = THEME[mode];
  const W = 640, H = 34, gap = 10;
  let x = 0, y = 0;
  const chips = TOOLS.map(([name, dot]) => {
    const w = T[`chip:${name}`].w + 46;
    if (x + w > W) { x = 0; y += H + gap; }
    const g = `<g transform="translate(${x} ${y})"><rect x="1" y="1" width="${w - 2}" height="${H - 2}" rx="${(H - 2) / 2}" fill="${c.surface}" stroke="${c.line}" stroke-width="1.5"/><circle cx="19" cy="${H / 2}" r="5" fill="${dot}"/>${text(`chip:${name}`, 32, 22.4, c.ink)}</g>`;
    x += w + gap;
    return g;
  });
  return `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${y + H}" viewBox="0 0 ${W} ${y + H}" role="img" aria-label="${TOOLS.map(([n]) => n).join(", ")}">${chips.join("")}</svg>\n`;
}

const icon = (inner) =>
  inner
    .replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ')
    .replace('viewBox="0 0 64 64"', 'viewBox="-4 -4 74 72"')
    .replace("</svg>", `${defs}${STYLE}</svg>`) + "\n";
const ICONS = {
  bip: `<svg width="64" height="64" viewBox="0 0 64 64">${bipAt(32, 33, 1.12)}</svg>`,
  patch: R.castSvg("patch", 64),
  lumen: R.castSvg("lumen", 64),
  scout: R.castSvg("scout", 64),
  bud: R.castSvg("bud", 64),
};
for (const mode of ["light", "dark"]) {
  writeFileSync(`${out}/stack-${mode}.svg`, stack(mode));
}
for (const [k, v] of Object.entries(ICONS)) writeFileSync(`${out}/robots/${k}.svg`, icon(v));
