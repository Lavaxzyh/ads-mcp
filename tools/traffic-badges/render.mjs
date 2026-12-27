import fs from "node:fs";
import path from "node:path";
import { Resvg } from "@resvg/resvg-js";
import { makeBadge } from "badge-maker";
import { siPython } from "simple-icons";

const [snapshot, outputDir] = process.argv.slice(2);
if (!snapshot || !outputDir) {
  throw new Error("Usage: node render.mjs <badge-snapshot.json> <output-directory>");
}

const badges = JSON.parse(fs.readFileSync(snapshot, "utf8"));
const pythonLogo = siPython.svg.replace("<path ", '<path fill="white" ');
badges.python = {
  label: "Python",
  message: "3.14 (ADS bundled)",
  color: "#3776AB",
  logoBase64: `data:image/svg+xml;base64,${Buffer.from(pythonLogo).toString("base64")}`,
};

fs.mkdirSync(outputDir, { recursive: true });
for (const name of ["clones", "views", "installs", "python"]) {
  const { label, message, color, logoBase64 } = badges[name];
  const format = { label, message, color, style: "flat" };
  if (logoBase64) format.logoBase64 = logoBase64;
  const svg = makeBadge(format);
  const image = new Resvg(svg, { fitTo: { mode: "zoom", value: 2 } });
  fs.writeFileSync(path.join(outputDir, `${name}.png`), image.render().asPng());
  console.log(`${name}.png — ${label}: ${message}`);
}
