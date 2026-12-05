// Measure public/vo/<scene>.mp3 and write src/vo.json so each scene lasts as long as its line (+ breathing room).
import { execFileSync } from "node:child_process";
import { existsSync, writeFileSync } from "node:fs";

const DIR = process.argv[2] || "vo", OUT = process.argv[3] || "src/vo.json";
const FPS = 30, PAD = { price: 0.6, same: 0.8, route: 0.9, check: 0.9, result: 1.6, speed: 0.7, end: 1.4 };
const MIN = { price: 72, same: 96, route: 140, check: 150, result: 180, speed: 96, end: 84 };
const segments = {};
for (const id of Object.keys(PAD)) {
  const file = `${DIR}/${id}.mp3`;
  if (!existsSync(`public/${file}`)) continue;
  const sec = parseFloat(execFileSync("ffprobe", ["-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", `public/${file}`]).toString());
  segments[id] = { file, seconds: sec, frames: Math.max(MIN[id], Math.round((sec + PAD[id]) * FPS)) };
}
writeFileSync(OUT, JSON.stringify(Object.keys(segments).length ? { segments } : {}, null, 2));
const total = Object.values(segments).reduce((a, s) => a + s.frames, 0);
console.log(segments, `total ${(total / FPS).toFixed(1)} s (scenes without a line keep their default length)`);
