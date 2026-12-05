import React from "react";
import { AbsoluteFill, Audio, Sequence, interpolate, staticFile, useCurrentFrame } from "remotion";
import { Words, Fade, Glow, Mono, io, SANS, INK, DIM, FAINT, PINK, RED, GREEN } from "./Promo";
import vo from "./vo2.json";

const BLUE = "#7FB8FF", GOLD = "#FFD27F";
export const EX_SCENES = [
  ["intro", 150], ["problem", 420], ["pipeline", 390], ["estimator", 600], ["graph", 480], ["executor", 210],
  ["confidence", 780], ["escalation", 390], ["documents", 360], ["results", 540], ["limits", 390], ["outro", 150],
].map(([id, len]) => ({ id, len: vo.segments?.[id]?.frames ?? len }));
export const EX_TOTAL = EX_SCENES.reduce((a, s) => a + s.len, 0);

// p = progress through the scene (0..1), so animations stay in step when scenes are retimed to the voice.
const useP = (len) => useCurrentFrame() / len;
const at = (p, a, b) => io(p * 1000, a * 1000, b * 1000);

const Title = ({ kicker, text, len }) => {
  const p = useP(len);
  return (
    <div style={{ position: "absolute", top: 80, left: 120, right: 120 }}>
      <Mono size={24} color={PINK} style={{ opacity: at(p, 0, 0.05) }}>{kicker}</Mono>
      <div style={{ fontFamily: SANS, fontSize: 64, fontWeight: 700, color: INK, letterSpacing: "-0.03em", marginTop: 10,
        opacity: at(p, 0.01, 0.07), filter: `blur(${(1 - at(p, 0.01, 0.07)) * 10}px)` }}>{text}</div>
    </div>
  );
};
const Box = ({ children, on = 1, color = INK, w = 220, h = 110, style }) => (
  <div style={{ width: w, height: h, borderRadius: 24, border: `2px solid ${on > 0.5 ? color : FAINT}`, display: "grid",
    placeItems: "center", textAlign: "center", background: on > 0.5 ? "rgba(255,255,255,0.04)" : "transparent",
    opacity: 0.35 + 0.65 * on, fontFamily: SANS, fontSize: 30, fontWeight: 600, color: INK, ...style }}>{children}</div>
);
const Row = ({ children, gap = 26, style }) => <div style={{ display: "flex", gap, alignItems: "center", ...style }}>{children}</div>;
const Arrow = ({ on = 1 }) => <div style={{ fontFamily: SANS, fontSize: 40, color: on > 0.5 ? DIM : FAINT }}>→</div>;
const Body = ({ children, top = 260 }) => (
  <div style={{ position: "absolute", top, left: 120, right: 120, bottom: 80, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center" }}>{children}</div>
);

const Intro = ({ len }) => {
  const p = useP(len);
  return (
    <Fade len={len}>
      <Glow o={0.18} />
      <div style={{ fontFamily: SANS, fontSize: 150, fontWeight: 800, letterSpacing: "-0.05em", color: INK, opacity: at(p, 0, 0.3) }}>
        Neuro<span style={{ color: PINK }}>Route</span></div>
      <Mono size={32} style={{ marginTop: 24, opacity: at(p, 0.3, 0.5) }}>how it works · and why it is built this way</Mono>
    </Fade>
  );
};

const Card = ({ t, title, acc, cost, color, note }) => (
  <div style={{ width: 640, padding: 50, borderRadius: 40, border: `1px solid ${FAINT}`, background: "#0E0E10", opacity: t,
    transform: `translateY(${(1 - t) * 40}px)` }}>
    <div style={{ fontFamily: SANS, fontSize: 44, fontWeight: 700, color: INK }}>{title}</div>
    <div style={{ display: "flex", gap: 60, marginTop: 30 }}>
      <div><Mono size={22}>accuracy</Mono><div style={{ fontFamily: SANS, fontSize: 80, fontWeight: 800, color }}>{acc}</div></div>
      <div><Mono size={22}>cost</Mono><div style={{ fontFamily: SANS, fontSize: 80, fontWeight: 800, color }}>{cost}</div></div>
    </div>
    <Mono size={22} style={{ marginTop: 20 }}>{note}</Mono>
  </div>
);
const Problem = ({ len }) => {
  const p = useP(len);
  return (
    <Fade len={len}>
      <Title kicker="01 · the problem" text="One model for every question is the wrong trade." len={len} />
      <Body>
        <Row gap={60}>
          <Card t={at(p, 0.08, 0.2)} title="Always the largest" acc="83.3%" cost="$0.091" color={INK} note="accurate, but pays top price for 2 + 2" />
          <Card t={at(p, 0.3, 0.42)} title="Always the smallest" acc="73.8%" cost="$0.002" color={RED} note="cheap, but wrong about 1 in 4" />
        </Row>
        <div style={{ marginTop: 70, fontFamily: SANS, fontSize: 46, fontWeight: 600, color: PINK, opacity: at(p, 0.62, 0.75) }}>
          Decide, per question, how much computation it deserves.</div>
        <Mono size={20} style={{ marginTop: 14, opacity: at(p, 0.62, 0.75) }}>held-out test split · 42 graded questions · Amazon Bedrock</Mono>
      </Body>
    </Fade>
  );
};

const STAGES = ["Estimate", "Build graph", "Execute", "Check confidence", "Stop"];
const Pipeline = ({ len }) => {
  const p = useP(len);
  const lit = (i) => at(p, 0.1 + i * 0.1, 0.16 + i * 0.1);
  const loop = at(p, 0.62, 0.72), trace = at(p, 0.78, 0.88);
  return (
    <Fade len={len}>
      <Title kicker="02 · the loop" text="Every question flows through the same loop." len={len} />
      <Body>
        <Row gap={18}>
          <Box w={180} on={at(p, 0.05, 0.1)} color={DIM}>Question</Box>
          {STAGES.map((s, i) => (
            <React.Fragment key={s}><Arrow on={lit(i)} /><Box w={i === 3 ? 250 : 210} on={lit(i)} color={i === 4 ? GREEN : PINK}>{s}</Box></React.Fragment>
          ))}
        </Row>
        <div style={{ position: "relative", width: 1400, height: 120, opacity: loop }}>
          <svg width="1400" height="120" style={{ position: "absolute", left: 0 }}>
            <path d="M1110 10 C1110 100, 520 100, 520 14" stroke={GOLD} strokeWidth="3" fill="none" pathLength={1}
              strokeDasharray={1} strokeDashoffset={1 - loop} />
            <polygon points="510,22 520,4 530,22" fill={GOLD} />
          </svg>
          <Mono size={24} color={GOLD} style={{ position: "absolute", top: 86, left: 0, right: 0, textAlign: "center" }}>
            not confident → escalate one tier, rebuild, run again (max 2)</Mono>
        </div>
        <div style={{ marginTop: 70, width: 1400, padding: "26px 40px", borderRadius: 24, border: `1px dashed ${DIM}`, opacity: trace,
          display: "flex", justifyContent: "space-between" }}>
          <Mono size={24} color={INK} style={{ whiteSpace: "nowrap", marginRight: 30 }}>trace store</Mono>
          <Mono size={20} style={{ whiteSpace: "nowrap" }}>route · graph · every step's model, tokens, cost, latency · checks · stop reason</Mono>
        </div>
      </Body>
    </Fade>
  );
};

const Estimator = ({ len }) => {
  const p = useP(len);
  const chips = ["arithmetic?", "multiple choice?", "risky topic?", "multi-step / hard?"];
  const docs = [0.587, 0.63, 0.64, 0.646, 0.664, 0.706, 0.724, 0.747, 0.765], other = [0.12, 0.128, 0.137, 0.148, 0.16, 0.17, 0.18, 0.19, 0.2, 0.21, 0.238, 0.253];
  const sim = at(p, 0.35, 0.5), thr = at(p, 0.62, 0.7), tiers = at(p, 0.82, 0.92);
  const X = (v) => 120 + v * 1400;
  return (
    <Fade len={len}>
      <Title kicker="03 · complexity estimator" text="Rules read the question. One signal is measured." len={len} />
      <Body top={240}>
        <Row gap={20}>{chips.map((c, i) => (
          <div key={c} style={{ padding: "16px 28px", borderRadius: 40, border: `1.5px solid ${PINK}`, fontFamily: SANS, fontSize: 30,
            color: INK, opacity: at(p, 0.06 + i * 0.04, 0.12 + i * 0.04) }}>{c}</div>))}</Row>
        <div style={{ position: "relative", width: 1640, height: 300, marginTop: 50, opacity: sim }}>
          <Mono size={22} style={{ position: "absolute", left: 120, top: -40 }}>question ↔ document index · cosine similarity (Titan embeddings)</Mono>
          <div style={{ position: "absolute", left: 120, top: 150, width: 1400, height: 2, background: FAINT }} />
          {[0, 0.25, 0.5, 0.75, 1].map((v) => <Mono key={v} size={20} style={{ position: "absolute", left: X(v) - 14, top: 170 }}>{v.toFixed(2)}</Mono>)}
          {other.map((v, i) => <div key={"o" + i} style={{ position: "absolute", left: X(v) - 9, top: 141 - (i % 3) * 26, width: 18, height: 18, borderRadius: 9, background: DIM, opacity: sim }} />)}
          {docs.map((v, i) => <div key={"d" + i} style={{ position: "absolute", left: X(v) - 9, top: 141 - (i % 3) * 26, width: 18, height: 18, borderRadius: 9, background: GREEN, opacity: sim }} />)}
          <Mono size={22} style={{ position: "absolute", left: X(0.12), top: 220 }}>general questions 0.12–0.25</Mono>
          <Mono size={22} color={GREEN} style={{ position: "absolute", left: X(0.56), top: 220 }}>questions about the filings 0.59–0.77</Mono>
          <div style={{ position: "absolute", left: X(0.4), top: 40, width: 3, height: 140, background: GOLD, opacity: thr }} />
          <Mono size={22} color={GOLD} style={{ position: "absolute", left: X(0.4) + 16, top: 40, opacity: thr }}>retrieve only above 0.40</Mono>
        </div>
        <Row gap={30} style={{ marginTop: 40, opacity: tiers }}>
          {[["A", "small model + self-check", GREEN], ["B1", "retrieve · Lite · verifier", GOLD], ["B2", "calculator", BLUE], ["C", "Sonnet / planner", PINK]].map(([t, d, c]) => (
            <div key={t} style={{ textAlign: "center", width: 380, whiteSpace: "nowrap" }}>
              <div style={{ fontFamily: SANS, fontSize: 56, fontWeight: 800, color: c }}>{t}</div><Mono size={22}>{d}</Mono></div>))}
        </Row>
      </Body>
    </Fade>
  );
};

const Graph = ({ len }) => {
  const p = useP(len);
  const json = at(p, 0.25, 0.35), checks = ["only allowed operations", "dependencies point backwards", "≤ 6 nodes · one large model", "fits the remaining budget"];
  const dag = at(p, 0.75, 0.85);
  return (
    <Fade len={len}>
      <Title kicker="04 · graph generation" text="Templates for simple tiers. A planner for hard ones." len={len} />
      <Body top={250}>
        <Row gap={70} style={{ alignItems: "flex-start" }}>
          <div style={{ width: 560, padding: 34, borderRadius: 28, background: "#0E0E10", border: `1px solid ${FAINT}`, opacity: json }}>
            <Mono size={20} color={PINK}>medium model proposes →</Mono>
            <pre style={{ fontFamily: "monospace", fontSize: 22, color: INK, margin: "16px 0 0", lineHeight: 1.45 }}>{`{"nodes":[
 {"id":"1","op":"retrieve","k":4},
 {"id":"2","op":"retrieve","k":4},
 {"id":"3","op":"llm","role":"large",
  "deps":["1","2"]},
 {"id":"4","op":"verify","role":"small",
  "deps":["1","2","3"]}],
 "answer":"3"}`}</pre>
          </div>
          <div style={{ width: 620 }}>
            <Mono size={22} style={{ opacity: at(p, 0.38, 0.44) }}>validator · before anything runs</Mono>
            {checks.map((c, i) => {
              const t = at(p, 0.42 + i * 0.06, 0.48 + i * 0.06);
              return <div key={c} style={{ fontFamily: SANS, fontSize: 34, color: INK, marginTop: 22, opacity: t }}><span style={{ color: GREEN }}>✓ </span>{c}</div>;
            })}
            <div style={{ fontFamily: SANS, fontSize: 28, color: GOLD, marginTop: 34, opacity: at(p, 0.68, 0.74) }}>
              invalid → one repair attempt → else fixed template</div>
          </div>
        </Row>
        <Row gap={30} style={{ marginTop: 50, opacity: dag }}>
          <Box w={180} h={90} color={GOLD}>retrieve</Box><Box w={180} h={90} color={GOLD}>retrieve</Box><Arrow />
          <Box w={200} h={90} color={PINK}>large</Box><Arrow /><Box w={180} h={90} color={GREEN}>verify</Box>
        </Row>
      </Body>
    </Fade>
  );
};

const Executor = ({ len }) => {
  const p = useP(len);
  const lanes = [["answer · Nova Micro", 0, 0.62, GREEN], ["sample 1 · Nova Micro", 0, 0.55, GREEN], ["sample 2 · Nova Micro", 0, 0.7, GREEN], ["sample 3 · Nova Micro", 0, 0.6, GREEN], ["escalation · Sonnet", 0.72, 0.98, PINK]];
  const grow = at(p, 0.1, 0.8);
  return (
    <Fade len={len}>
      <Title kicker="05 · executor" text="Independent steps run in parallel. Every call is metered." len={len} />
      <Body>
        {lanes.map(([l, a, b, c], i) => (
          <div key={l} style={{ display: "grid", gridTemplateColumns: "380px 1100px", alignItems: "center", marginTop: 18 }}>
            <Mono size={22} color={INK}>{l}</Mono>
            <div style={{ position: "relative", height: 40 }}>
              <div style={{ position: "absolute", left: `${a * 100}%`, width: `${Math.max(0, Math.min(b, grow) - a) * 100}%`, height: 40, borderRadius: 10, background: c, opacity: 0.85 }} />
            </div>
          </div>))}
        <Mono size={22} style={{ marginTop: 40, opacity: at(p, 0.6, 0.75) }}>per step: model · input/output tokens · cost (USD) · latency (ms) · cached?</Mono>
      </Body>
    </Fade>
  );
};

const STRATS = [["Rule checks (before)", 6, DIM], ["Nova Micro verifier", 3, DIM], ["Nova Lite verifier", 6, DIM], ["Self-consistency ≥2 of 3", 17, GREEN]];
const Confidence = ({ len }) => {
  const p = useP(len);
  const quote = at(p, 0.36, 0.44), win = at(p, 0.6, 0.7);
  return (
    <Fade len={len}>
      <Title kicker="06 · confidence · the hardest problem" text="We tested four ways to know when an answer is wrong." len={len} />
      <Body top={250}>
        <div style={{ fontFamily: SANS, fontSize: 36, color: RED, opacity: at(p, 0.04, 0.12) }}>first version: passed 10 of 15 wrong answers</div>
        <Mono size={22} style={{ marginTop: 34, opacity: at(p, 0.14, 0.2) }}>controlled experiment · development split · wrong answers caught (of 19)</Mono>
        {STRATS.map(([n, v, c], i) => {
          const t = at(p, 0.2 + i * 0.05, 0.3 + i * 0.05) * (i === 3 ? win : 1);
          return (
            <div key={n} style={{ display: "grid", gridTemplateColumns: "460px 900px 120px", gap: 30, alignItems: "center", marginTop: 22 }}>
              <div style={{ fontFamily: SANS, fontSize: 32, fontWeight: 600, color: i === 3 ? GREEN : INK, textAlign: "right" }}>{n}</div>
              <div style={{ height: 26, borderRadius: 13, background: FAINT }}><div style={{ width: `${(v / 19) * 100 * t}%`, height: 26, borderRadius: 13, background: c }} /></div>
              <div style={{ fontFamily: SANS, fontSize: 36, fontWeight: 700, color: c }}>{Math.round(v * t)}</div>
            </div>);
        })}
        <div style={{ marginTop: 44, padding: "22px 36px", borderRadius: 22, border: `1px solid ${FAINT}`, opacity: quote * (1 - at(p, 0.58, 0.62)) }}>
          <span style={{ fontFamily: SANS, fontSize: 30, color: INK }}>"…check the official report."</span>
          <Mono size={22} style={{ display: "inline", marginLeft: 26 }}>model verifiers: <span style={{ color: RED }}>PASS ✗</span></Mono>
        </div>
        <Mono size={24} color={GREEN} style={{ marginTop: -60, opacity: at(p, 0.78, 0.86) }}>confirmed once on the untouched test split · 8 of 11 caught</Mono>
      </Body>
    </Fade>
  );
};

const Escalation = ({ len }) => {
  const p = useP(len);
  const rungs = [["C", "Sonnet", "≈ $0.01", PINK], ["B1 / B2", "documents · calculator", "≈ $0.0002", GOLD], ["A", "Nova Micro + self-check", "≈ $0.00002", GREEN]];
  const reasons = ["confident", "top_tier", "budget", "max_escalations", "insufficient_evidence", "tool_error"];
  return (
    <Fade len={len}>
      <Title kicker="07 · escalation & stopping" text="Climb one tier only if the budget allows." len={len} />
      <Body>
        <Row gap={120} style={{ alignItems: "center" }}>
          <div>{rungs.map(([t, d, c, col], i) => (
            <div key={t} style={{ display: "grid", gridTemplateColumns: "300px 420px 180px", alignItems: "center", height: 110,
              borderTop: `1px solid ${FAINT}`, opacity: at(p, 0.05 + (2 - i) * 0.08, 0.12 + (2 - i) * 0.08) }}>
              <div style={{ fontFamily: SANS, fontSize: 54, fontWeight: 800, color: col }}>{t}</div>
              <div style={{ fontFamily: SANS, fontSize: 30, color: INK }}>{d}</div><Mono size={24}>{c}</Mono></div>))}</div>
          <div style={{ width: 520, opacity: at(p, 0.32, 0.4) }}>
            <Mono size={22}>before each climb</Mono>
            <div style={{ fontFamily: SANS, fontSize: 34, color: INK, marginTop: 14, lineHeight: 1.4 }}>spent + expected cost of next tier ≤ the question's budget</div>
            <Mono size={22} style={{ marginTop: 30 }}>at most 2 escalations</Mono>
          </div>
        </Row>
        <Row gap={16} style={{ marginTop: 60, flexWrap: "wrap", justifyContent: "center" }}>
          {reasons.map((r, i) => (
            <div key={r} style={{ padding: "12px 24px", borderRadius: 30, border: `1px solid ${DIM}`, fontFamily: "monospace", fontSize: 24, color: INK,
              opacity: at(p, 0.6 + i * 0.04, 0.66 + i * 0.04) }}>{r}</div>))}
        </Row>
      </Body>
    </Fade>
  );
};

const Documents = ({ len }) => {
  const p = useP(len);
  const steps = [["retrieve", GOLD], ["extract quoted figures", PINK], ["verify quote ∈ source", GREEN], ["code calculates", BLUE], ["cited answer", INK]];
  return (
    <Fade len={len}>
      <Title kicker="08 · document maths" text="Numbers are never trusted from a model." len={len} />
      <Body>
        <Row gap={14}>{steps.map(([s, c], i) => (
          <React.Fragment key={s}>{i > 0 && <Arrow on={at(p, 0.08 + i * 0.1, 0.12 + i * 0.1)} />}
            <Box w={250} h={100} color={c} on={at(p, 0.08 + i * 0.1, 0.14 + i * 0.1)} style={{ fontSize: 26 }}>{s}</Box></React.Fragment>))}</Row>
        <div style={{ marginTop: 60, width: 1300, padding: 34, borderRadius: 24, background: "#0E0E10", border: `1px solid ${FAINT}`, opacity: at(p, 0.55, 0.65) }}>
          <Mono size={22}>source passage</Mono>
          <div style={{ fontFamily: SANS, fontSize: 30, color: INK, marginTop: 10 }}>
            Google Cloud revenues <span style={{ background: "rgba(91,228,155,0.2)", color: GREEN }}>11,353 15,157</span> …</div>
          <Mono size={22} style={{ marginTop: 18 }}>quote found ✓ · number in quote ✓ · same unit ✓ → (15,157 − 11,353) / 11,353 = +33.5%</Mono>
        </div>
        <div style={{ fontFamily: SANS, fontSize: 40, fontWeight: 700, color: PINK, marginTop: 40, opacity: at(p, 0.8, 0.88) }}>No citation, no answer.</div>
      </Body>
    </Fade>
  );
};

const Bar = ({ label, v, max, color, t, text }) => (
  <div style={{ display: "grid", gridTemplateColumns: "360px 760px 320px", gap: 28, alignItems: "center", marginTop: 18 }}>
    <div style={{ fontFamily: SANS, fontSize: 30, fontWeight: 600, color: INK, textAlign: "right" }}>{label}</div>
    <div style={{ height: 24, borderRadius: 12, background: FAINT }}><div style={{ width: `${(v / max) * 100 * t}%`, height: 24, borderRadius: 12, background: color }} /></div>
    <div style={{ fontFamily: SANS, fontSize: 34, fontWeight: 700, color, whiteSpace: "nowrap" }}>{text}</div>
  </div>
);
const Results = ({ len }) => {
  const p = useP(len);
  const a = at(p, 0.15, 0.3), c = at(p, 0.4, 0.55), d = at(p, 0.68, 0.82);
  return (
    <Fade len={len}>
      <Title kicker="09 · measured results" text="Against fixed pipelines, on held-out questions." len={len} />
      <Body top={230}>
        <Mono size={22} style={{ opacity: a }}>accuracy · test split (42, never used for tuning)</Mono>
        <Bar label="Sonnet alone" v={83.3} max={100} color={DIM} t={a} text="83.3%" />
        <Bar label="NeuroRoute" v={83.3} max={100} color={GREEN} t={a} text="83.3–90.5%" />
        <Mono size={22} style={{ marginTop: 30, opacity: c }}>model cost · same questions</Mono>
        <Bar label="Sonnet alone" v={0.0912} max={0.0912} color={DIM} t={c} text="$0.091" />
        <Bar label="NeuroRoute" v={0.0757} max={0.0912} color={PINK} t={c} text="$0.067–0.076" />
        <Mono size={22} style={{ marginTop: 30, opacity: d }}>document questions · all 94</Mono>
        <Bar label="Sonnet alone" v={7} max={100} color={DIM} t={d} text="7%" />
        <Bar label="Retrieve → Sonnet" v={80} max={100} color={DIM} t={d} text="80%" />
        <Bar label="NeuroRoute" v={87} max={100} color={GOLD} t={d} text="87%" />
        <Mono size={20} style={{ marginTop: 26, opacity: d }}>ranges = two separate runs (cached and fully fresh) · 1 test question ≈ 2.4 points</Mono>
      </Body>
    </Fade>
  );
};

const Limits = ({ len }) => {
  const p = useP(len);
  const items = ["Image and audio paths: detected, not built", "Estimator is rules + one measured signal, not a learned model",
    "Feedback loop: plumbing done, no labelled data yet", "Simple questions slow down under account rate limits"];
  return (
    <Fade len={len}>
      <Title kicker="10 · honest limits" text="What is not finished." len={len} />
      <Body>
        {items.map((t, i) => (
          <div key={t} style={{ display: "flex", gap: 30, alignItems: "center", width: 1300, marginTop: 34, opacity: at(p, 0.08 + i * 0.15, 0.16 + i * 0.15) }}>
            <div style={{ width: 26, height: 26, borderRadius: 13, border: `2px solid ${GOLD}` }} />
            <div style={{ fontFamily: SANS, fontSize: 40, color: INK }}>{t}</div></div>))}
      </Body>
    </Fade>
  );
};

const Outro = ({ len }) => {
  const p = useP(len);
  return (
    <AbsoluteFill style={{ alignItems: "center", justifyContent: "center" }}>
      <Glow o={0.2} />
      <div style={{ fontFamily: SANS, fontSize: 150, fontWeight: 800, letterSpacing: "-0.05em", color: INK, opacity: at(p, 0, 0.25) }}>
        Neuro<span style={{ color: PINK }}>Route</span></div>
      <div style={{ fontFamily: SANS, fontSize: 44, color: DIM, marginTop: 10, opacity: at(p, 0.25, 0.45) }}>Spend computation only where it changes the answer.</div>
    </AbsoluteFill>
  );
};

const VIEWS = { intro: Intro, problem: Problem, pipeline: Pipeline, estimator: Estimator, graph: Graph, executor: Executor,
  confidence: Confidence, escalation: Escalation, documents: Documents, results: Results, limits: Limits, outro: Outro };

export const Explainer = () => {
  let from = 0;
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <Audio src={staticFile("music.wav")} loop volume={vo.segments ? 0.12 : 0.4} />
      {EX_SCENES.map((s) => {
        const View = VIEWS[s.id], start = from;
        from += s.len;
        const seg = vo.segments?.[s.id];
        return (
          <Sequence key={s.id} from={start} durationInFrames={s.len}>
            <View len={s.len} />
            {seg && <Sequence from={9}><Audio src={staticFile(seg.file)} /></Sequence>}
          </Sequence>
        );
      })}
    </AbsoluteFill>
  );
};
