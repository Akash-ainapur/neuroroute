// Explainer: each scene = 0.3 s lead-in + its line + 1.2 s pause (outro holds 2.5 s).
import { execFileSync } from "node:child_process";
import { readdirSync, writeFileSync } from "node:fs";
const FPS = 30, segments = {};
for (const f of readdirSync("public/vo2").filter((f) => f.endsWith(".mp3"))) {
  const id = f.replace(".mp3", "");
  const sec = parseFloat(execFileSync("ffprobe", ["-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", `public/vo2/${f}`]).toString());
  segments[id] = { file: `vo2/${f}`, seconds: sec, frames: Math.round((0.3 + sec + (id === "outro" ? 2.5 : 1.2)) * FPS) };
}
writeFileSync("src/vo2.json", JSON.stringify({ segments }, null, 2));
const total = Object.values(segments).reduce((a, s) => a + s.frames, 0);
console.log(Object.fromEntries(Object.entries(segments).map(([k, v]) => [k, v.seconds.toFixed(1)])), `total ${(total / FPS).toFixed(1)} s`);
