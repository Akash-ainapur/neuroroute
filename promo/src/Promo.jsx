import React from "react";
import {
  AbsoluteFill, Audio, Sequence, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig, Easing,
} from "remotion";
import { loadFont } from "@remotion/google-fonts/Inter";
import { loadFont as loadMono } from "@remotion/google-fonts/JetBrainsMono";
import vo from "./vo.json";

const { fontFamily: SANS } = loadFont("normal", { weights: ["400", "500", "600", "700", "800"] });
const { fontFamily: MONO } = loadMono("normal", { weights: ["400", "500"] });

export const FPS = 30;
const INK = "#F5F5F7", DIM = "#86868B", FAINT = "#2C2C2E", PINK = "#FF9FC8", RED = "#FF5A36", GREEN = "#5BE49B";

// Scene timings (frames). Retimed to the voiceover by scripts when vo.json lists segments.
export const SCENES = [
  { id: "price", len: 96 },
  { id: "same", len: 120 },
  { id: "route", len: 156 },
  { id: "check", len: 156 },
  { id: "result", len: 198 },
  { id: "speed", len: 108 },
  { id: "end", len: 96 },
].map((s) => ({ ...s, len: vo.segments?.[s.id]?.frames ?? s.len }));
export const TOTAL = SCENES.reduce((a, s) => a + s.len, 0);

const ease = Easing.bezier(0.16, 1, 0.3, 1);
const io = (f, a, b, from = 0, to = 1) =>
  interpolate(f, [a, b], [from, to], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: ease });

// Blur-up word reveal, Apple keynote style.
const Words = ({ text, start = 0, gap = 5, size = 120, weight = 700, color = INK, italic = [] }) => {
  const f = useCurrentFrame();
  return (
    <div style={{ display: "flex", flexWrap: "wrap", justifyContent: "center", gap: `0 ${size * 0.26}px`,
      fontSize: size, fontWeight: weight, letterSpacing: "-0.035em", lineHeight: 1.05, fontFamily: SANS }}>
      {text.split(" ").map((w, i) => {
        const t = io(f, start + i * gap, start + i * gap + 22);
        return (
          <span key={i} style={{ opacity: t, filter: `blur(${(1 - t) * 14}px)`, transform: `translateY(${(1 - t) * 26}px)`,
            color: italic.includes(i) ? PINK : color, display: "inline-block" }}>{w}</span>
        );
      })}
    </div>
  );
};

const Fade = ({ len, children }) => {
  const f = useCurrentFrame();
  const o = Math.min(io(f, 0, 10), io(f, len - 12, len, 1, 0));
  const z = interpolate(f, [0, len], [1, 1.04]);           // slow camera push
  return <AbsoluteFill style={{ opacity: o, transform: `scale(${z})`, alignItems: "center", justifyContent: "center" }}>{children}</AbsoluteFill>;
};

const Glow = ({ color = PINK, x = 50, y = 45, size = 900, o = 0.18 }) => (
  <div style={{ position: "absolute", left: `${x}%`, top: `${y}%`, width: size, height: size, borderRadius: "50%",
    transform: "translate(-50%,-50%)", background: `radial-gradient(circle, ${color} 0%, transparent 62%)`, opacity: o, filter: "blur(40px)" }} />
);

const Mono = ({ children, size = 26, color = DIM, style }) => (
  <div style={{ fontFamily: MONO, fontSize: size, color, letterSpacing: "0.04em", ...style }}>{children}</div>
);

// 1 — "Every question has a price."
const Price = ({ len }) => (
  <Fade len={len}>
    <Glow o={0.1} />
    <Words text="Every question has a price." size={128} gap={6} italic={[4]} />
  </Fade>
);

// 2 — every query sent to the big model, cost climbs
const Same = ({ len }) => {
  const f = useCurrentFrame();
  const n = 24, shown = Math.floor(io(f, 8, 80) * n);
  const cost = io(f, 8, 95) * 0.0912;
  return (
    <Fade len={len}>
      <div style={{ position: "absolute", top: 150, width: "100%", textAlign: "center" }}>
        <Words text="Most AI pays the same price… for all of them." size={64} weight={600} gap={4} />
      </div>
      <div style={{ display: "grid", gridTemplateColumns: "repeat(8, 120px)", gap: 22, marginTop: 120 }}>
        {Array.from({ length: n }).map((_, i) => {
          const t = i < shown ? 1 : 0;
          return (
            <div key={i} style={{ height: 76, borderRadius: 18, border: `1.5px solid ${t ? "#48484A" : FAINT}`,
              background: t ? "linear-gradient(180deg,#2C2C2E,#1C1C1E)" : "transparent", display: "grid", placeItems: "center",
              opacity: 0.25 + 0.75 * t, transform: `scale(${0.9 + 0.1 * t})` }}>
              <Mono size={17} color={t ? INK : FAINT}>LARGE</Mono>
            </div>
          );
        })}
      </div>
      <div style={{ position: "absolute", bottom: 150, display: "flex", gap: 18, alignItems: "baseline" }}>
        <Mono size={28}>spend</Mono>
        <div style={{ fontFamily: SANS, fontWeight: 700, fontSize: 84, color: RED, letterSpacing: "-0.03em",
          fontVariantNumeric: "tabular-nums" }}>${cost.toFixed(4)}</div>
      </div>
    </Fade>
  );
};

// 3 — logo, then one question splits into four paths
const PATHS = [
  { label: "small model", sub: "simple questions", cost: "$0.00002", c: GREEN },
  { label: "calculator", sub: "arithmetic", cost: "$0", c: "#7FB8FF" },
  { label: "documents", sub: "retrieve · verify", cost: "$0.0002", c: "#FFD27F" },
  { label: "large model", sub: "hard reasoning", cost: "$0.01", c: PINK },
];
const Route = ({ len }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const logo = spring({ frame: f, fps, config: { damping: 200 } });
  const toTop = io(f, 40, 70);
  return (
    <Fade len={len}>
      <Glow o={0.16} y={40} />
      <div style={{ position: "absolute", top: interpolate(toTop, [0, 1], [470, 120]), width: "100%", textAlign: "center",
        transform: `scale(${interpolate(toTop, [0, 1], [1, 0.55])})`, opacity: logo }}>
        <div style={{ fontFamily: SANS, fontSize: 150, fontWeight: 800, letterSpacing: "-0.05em", color: INK,
          filter: `blur(${(1 - logo) * 18}px)` }}>Neuro<span style={{ color: PINK }}>Route</span></div>
      </div>
      <div style={{ position: "absolute", top: 330, width: "100%", textAlign: "center", opacity: io(f, 60, 80) }}>
        <Mono size={30} color={INK}>reads each question → picks the cheapest path that can answer it</Mono>
      </div>
      <svg width="1920" height="1080" style={{ position: "absolute", inset: 0 }}>
        {PATHS.map((p, i) => {
          const x = 330 + i * 420, t = io(f, 78 + i * 7, 108 + i * 7);
          return (
            <path key={i} d={`M960 440 C960 560, ${x} 540, ${x} 660`} fill="none" stroke={p.c} strokeWidth={3}
              pathLength={1} strokeDasharray={1} strokeDashoffset={1 - t} opacity={0.9} />
          );
        })}
        <circle cx="960" cy="440" r={14 * io(f, 70, 82)} fill={INK} />
      </svg>
      {PATHS.map((p, i) => {
        const t = io(f, 96 + i * 7, 122 + i * 7);
        return (
          <div key={i} style={{ position: "absolute", left: 330 + i * 420 - 170, top: 680, width: 340, textAlign: "center",
            opacity: t, transform: `translateY(${(1 - t) * 20}px)` }}>
            <div style={{ fontFamily: SANS, fontSize: 40, fontWeight: 700, color: INK, letterSpacing: "-0.02em" }}>{p.label}</div>
            <Mono size={22} style={{ marginTop: 8 }}>{p.sub}</Mono>
            <div style={{ fontFamily: SANS, fontSize: 34, fontWeight: 600, color: p.c, marginTop: 14 }}>{p.cost}</div>
          </div>
        );
      })}
    </Fade>
  );
};

// 4 — self-check: three samples disagree → escalate
const Check = ({ len }) => {
  const f = useCurrentFrame();
  const dots = [{ t: "Mikado", ok: false }, { t: "Pirates", ok: true }, { t: "Pinafore", ok: false }];
  const verdict = io(f, 64, 78), hide = io(f, 96, 104), climb = io(f, 102, 128), done = io(f, 126, 140);
  return (
    <Fade len={len}>
      <div style={{ position: "absolute", top: 120, width: "100%", textAlign: "center" }}>
        <Words text="Then it checks itself." size={96} gap={5} />
      </div>
      <div style={{ position: "absolute", top: 300, width: "100%", textAlign: "center", opacity: io(f, 18, 34) }}>
        <Mono size={26}>small model answers · asks itself 3 more times · do they agree?</Mono>
      </div>
      <div style={{ display: "flex", gap: 70, alignItems: "center", marginTop: 120, opacity: 1 - climb * 0.65 }}>
        {[{ t: "Mikado", ok: false, main: true }, ...dots].map((d, i) => {
          const t = io(f, 26 + i * 9, 46 + i * 9);
          const col = verdict > 0.5 && !d.main ? (d.t === "Mikado" ? GREEN : RED) : "#48484A";
          return (
            <div key={i} style={{ textAlign: "center", opacity: t, transform: `scale(${0.8 + 0.2 * t})` }}>
              <div style={{ width: 150, height: 150, borderRadius: "50%", border: `3px solid ${d.main ? INK : col}`,
                display: "grid", placeItems: "center", fontFamily: SANS, fontSize: 30, fontWeight: 600, color: INK }}>{d.t}</div>
              <Mono size={20} style={{ marginTop: 16 }}>{d.main ? "answer" : `sample ${i}`}</Mono>
            </div>
          );
        })}
      </div>
      <div style={{ position: "absolute", top: 760, width: "100%", textAlign: "center", opacity: verdict * (1 - hide) }}>
        <div style={{ fontFamily: SANS, fontSize: 46, fontWeight: 700, color: RED }}>1 of 3 agree — not confident</div>
      </div>
      <div style={{ position: "absolute", top: interpolate(climb, [0, 1], [900, 740]), width: "100%", textAlign: "center",
        opacity: climb }}>
        <Mono size={24} color={PINK}>escalate ↑ large model</Mono>
        <div style={{ fontFamily: SANS, fontSize: 64, fontWeight: 700, color: INK, marginTop: 14, opacity: done }}>
          The Pirates of Penzance <span style={{ color: GREEN }}>✓</span></div>
      </div>
    </Fade>
  );
};

// 5 — result: same accuracy, lower cost
const Bar = ({ label, value, max, color, t, text }) => (
  <div style={{ display: "grid", gridTemplateColumns: "300px 900px 220px", alignItems: "center", gap: 30, marginTop: 30 }}>
    <div style={{ fontFamily: SANS, fontSize: 36, fontWeight: 600, color: INK, textAlign: "right" }}>{label}</div>
    <div style={{ height: 26, borderRadius: 13, background: FAINT, overflow: "hidden" }}>
      <div style={{ width: `${(value / max) * 100 * t}%`, height: "100%", borderRadius: 13, background: color }} />
    </div>
    <div style={{ fontFamily: SANS, fontSize: 40, fontWeight: 700, color, fontVariantNumeric: "tabular-nums" }}>{text}</div>
  </div>
);
const Result = ({ len }) => {
  const f = useCurrentFrame();
  const a = io(f, 30, 70), c = io(f, 100, 140), save = io(f, 140, 170);
  return (
    <Fade len={len}>
      <Glow o={0.12} y={55} color={GREEN} size={1100} />
      <div style={{ position: "absolute", top: 110, width: "100%", textAlign: "center" }}>
        <Words text="The accuracy of the largest model." size={84} gap={4} />
        <div style={{ height: 10 }} />
        <Words text="Without its price." size={84} gap={4} start={84} color={PINK} />
      </div>
      <div style={{ position: "absolute", top: 450, left: 0, right: 0, display: "flex", flexDirection: "column", alignItems: "center" }}>
        <Mono size={24} style={{ opacity: a }}>accuracy · unseen test questions</Mono>
        <div style={{ opacity: a }}>
          <Bar label="Large model" value={83.3} max={100} color={DIM} t={a} text={`${(83.3 * a).toFixed(1)}%`} />
          <Bar label="NeuroRoute" value={83.3} max={100} color={GREEN} t={a} text={`≥ ${(83.3 * a).toFixed(1)}%`} />
        </div>
        <Mono size={24} style={{ opacity: c, marginTop: 56 }}>cost · same questions</Mono>
        <div style={{ opacity: c }}>
          <Bar label="Large model" value={0.0912} max={0.0912} color={DIM} t={c} text={`$${(0.0912 * c).toFixed(3)}`} />
          <Bar label="NeuroRoute" value={0.0757} max={0.0912} color={PINK} t={c} text={`$${(0.0757 * c).toFixed(3)}`} />
        </div>
      </div>
      <div style={{ position: "absolute", bottom: 70, width: "100%", textAlign: "center", opacity: save }}>
        <Mono size={22}>Amazon Bedrock · Nova Micro · Nova Lite · Claude Sonnet 4.6 · ~17–20% lower cost across runs</Mono>
      </div>
    </Fade>
  );
};

// 6 — quick cuts
const Speed = ({ len }) => {
  const f = useCurrentFrame();
  const cards = [
    { big: "1 ms", small: "17 × 23 + 4 = 395", c: "#7FB8FF" },
    { big: "Cited.", small: "Google Cloud +34% [Q3 8-K]", c: "#FFD27F" },
    { big: "Checked.", small: "every answer, every time", c: GREEN },
  ];
  return (
    <Fade len={len}>
      <div style={{ display: "flex", gap: 60 }}>
        {cards.map((k, i) => {
          const t = io(f, 6 + i * 22, 30 + i * 22);
          return (
            <div key={i} style={{ width: 480, height: 420, borderRadius: 44, background: "linear-gradient(180deg,#1C1C1E,#111)",
              border: `1px solid ${FAINT}`, display: "flex", flexDirection: "column", justifyContent: "center", alignItems: "center",
              opacity: t, transform: `translateY(${(1 - t) * 60}px) scale(${0.94 + 0.06 * t})`, filter: `blur(${(1 - t) * 10}px)` }}>
              <div style={{ fontFamily: SANS, fontSize: 92, fontWeight: 800, color: k.c, letterSpacing: "-0.04em" }}>{k.big}</div>
              <Mono size={24} style={{ marginTop: 18 }}>{k.small}</Mono>
            </div>
          );
        })}
      </div>
    </Fade>
  );
};

// 7 — end card
const End = ({ len }) => {
  const f = useCurrentFrame();
  const t = io(f, 0, 30), tag = io(f, 26, 50);
  return (
    <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", opacity: io(f, len - 10, len, 1, 0.999) }}>
      <Glow o={0.2 * t} />
      <div style={{ fontFamily: SANS, fontSize: 170, fontWeight: 800, letterSpacing: "-0.05em", color: INK, opacity: t,
        filter: `blur(${(1 - t) * 16}px)` }}>Neuro<span style={{ color: PINK }}>Route</span></div>
      <div style={{ fontFamily: SANS, fontSize: 48, fontWeight: 500, color: DIM, marginTop: 10, opacity: tag, letterSpacing: "-0.01em" }}>
        Think only when it matters.</div>
    </AbsoluteFill>
  );
};

const VIEWS = { price: Price, same: Same, route: Route, check: Check, result: Result, speed: Speed, end: End };

export const Promo = () => {
  let at = 0;
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <Audio src={staticFile("music.wav")} volume={(f) => (vo.segments ? 0.35 : 0.7)} />
      {SCENES.map((s) => {
        const View = VIEWS[s.id], from = at;
        at += s.len;
        const seg = vo.segments?.[s.id];
        return (
          <Sequence key={s.id} from={from} durationInFrames={s.len}>
            <View len={s.len} />
            {seg && <Sequence from={8}><Audio src={staticFile(seg.file)} /></Sequence>}
          </Sequence>
        );
      })}
    </AbsoluteFill>
  );
};

export { Words, Fade, Glow, Mono, io, SANS, MONO, INK, DIM, FAINT, PINK, RED, GREEN };
