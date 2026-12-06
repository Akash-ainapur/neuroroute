// NeuroRoute — SNH'26 submission deck (format: snh.hiringspectov.com/submission/format)
// Concept: "Every question has a price." Motif: price tags and receipts. Semantic colour only.
//   node build_deck.js   (NODE_PATH=./node_modules, PPTX_SKILL=<pptx skill dir>)
const pptxgen = require("pptxgenjs");
const { applyTheme } = require(process.env.PPTX_SKILL + "/scripts/apply_theme.js");

// ---- design tokens -----------------------------------------------------------------------------------------
const BG = "0B0B0C", SURF = "141416", HAIR = "2A2A2E", INK = "F2EFEA", MUTED = "8E8E93", FAINT = "4A4A4F";
const PINK = "FF9FC8", GREEN = "5BE49B", GOLD = "FFD27F", PAPER = "F2EFEA", PAPER_INK = "141414";
const DISP = "Segoe UI Semibold", LIGHT = "Segoe UI Light", BODY = "Segoe UI", MONO = "Cascadia Mono";
const L = 0.75, R = 12.58, W = R - L;                          // 0.75" margins on a 13.33 x 7.5 canvas
const REPO = "github.com/Akash-ainapur/neuroroute";
const THEME = { name: "NeuroRoute", headFontFace: DISP, bodyFontFace: BODY,
  colors: { dk1: BG, lt1: "FFFFFF", dk2: SURF, lt2: INK, accent1: PINK, accent2: GREEN, accent3: GOLD,
    accent4: "7FB8FF", accent5: "FF6A4D", accent6: MUTED, hlink: PINK, folHlink: GOLD } };

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE";
pres.theme = { headFontFace: DISP, bodyFontFace: BODY };
pres.title = "NeuroRoute — SNH'26 submission";
pres.author = "NeuroRoute";

pres.defineSlideMaster({ title: "NR_BLANK", background: { color: BG }, objects: [] });
pres.defineSlideMaster({
  title: "NR_CONTENT", background: { color: BG },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: L, y: 0.98, w: W, h: 1.2, fontFace: DISP, fontSize: 36,
      color: INK, valign: "top", align: "left", margin: 0, lineSpacingMultiple: 0.95 }, text: "" } },
    { text: { text: "NEUROROUTE  ·  SNH'26", options: { x: L, y: 6.95, w: 5, h: 0.25, fontFace: MONO, fontSize: 9, color: FAINT, charSpacing: 2, margin: 0 } } },
  ],
  slideNumber: { x: R - 0.6, y: 6.95, w: 0.6, h: 0.25, fontFace: MONO, fontSize: 9, color: FAINT, align: "right" },
});

// ---- helpers -------------------------------------------------------------------------------------------------
const T = (s, text, o) => s.addText(text, { isTextBox: true, margin: 0, fontFace: BODY, fontSize: 16, color: INK, valign: "top", ...o });
const kicker = (s, t, y = 0.6) => T(s, t, { x: L, y, w: W, h: 0.25, fontFace: MONO, fontSize: 11, color: PINK, charSpacing: 2, objectName: "kicker" });
const label = (s, t, o) => T(s, t, { fontFace: MONO, fontSize: 10.5, color: MUTED, charSpacing: 1.5, h: 0.25, ...o });
const content = (sec, k, title, notes) => {
  const s = pres.addSlide({ masterName: "NR_CONTENT", sectionTitle: sec });
  kicker(s, k);
  s.addText(title, { placeholder: "title" });
  if (notes) s.addNotes(notes);
  return s;
};
const blank = (sec, notes) => { const s = pres.addSlide({ masterName: "NR_BLANK", sectionTitle: sec }); if (notes) s.addNotes(notes); return s; };
// the motif: a price tag pill
const tag = (s, x, y, text, color = PINK, w) => {
  const tw = w || 0.16 + text.length * 0.098;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w: tw, h: 0.34, rectRadius: 0.17, fill: { color: BG }, line: { color, width: 1 }, objectName: "tag " + text });
  T(s, text, { x, y, w: tw, h: 0.34, fontFace: MONO, fontSize: 11, color, align: "center", valign: "middle" });
  return tw;
};
const hline = (s, x, y, w, color = HAIR) => s.addShape(pres.shapes.LINE, { x, y, w, h: 0, line: { color, width: 0.75 }, objectName: "rule" });
const vline = (s, x, y, h, color = HAIR) => s.addShape(pres.shapes.LINE, { x, y, w: 0, h, line: { color, width: 0.75 }, objectName: "rule" });
const circle = (s, x, y, d, color, fill) => s.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color: fill || BG }, line: { color, width: 1.25 }, objectName: "circle" });

// =================================================================================================================
// 01 BASIC INFORMATION — cover. The hook is the first thing a judge reads.
pres.addSection({ title: "01 Basic information" });
{
  const s = blank("01 Basic information", "Open with the provocation. Let it sit for a second before speaking.");
  kicker(s, "SNH'26  ·  AI TRACK  ·  PROJECT SUBMISSION");
  T(s, [
    { text: "Not every question", options: { breakLine: true } },
    { text: "deserves your", options: { breakLine: true } },
    { text: "best model.", options: { color: PINK } },
  ], { x: L, y: 1.45, w: 10.5, h: 3.3, fontFace: DISP, fontSize: 68, lineSpacingMultiple: 0.9 });
  T(s, [{ text: "Neuro", options: { color: INK } }, { text: "Route", options: { color: PINK } }],
    { x: L, y: 5.25, w: 5, h: 0.5, fontFace: DISP, fontSize: 24 });
  T(s, "Self-Optimizing AI Inference Architecture", { x: L, y: 5.75, w: 6, h: 0.35, fontSize: 15, color: MUTED });
  const info = [["NAME", "[Your full name]"], ["PROJECT ID", "[Project ID]"], ["TRACK", "AI"]];
  info.forEach(([k, v], i) => {
    const x = 7.55 + i * 1.75;
    label(s, k, { x, y: 5.3, w: 1.7 });
    T(s, v, { x, y: 5.6, w: 1.7, h: 0.5, fontSize: 13, color: v.startsWith("[") ? GOLD : INK });
  });
  label(s, REPO, { x: L, y: 6.85, w: 6, color: FAINT });
}

// =================================================================================================================
// 02 PROBLEM & CONTEXT
pres.addSection({ title: "02 Problem & context" });
{
  const s = content("02 Problem & context", "02 — THE PROBLEM", "2 + 2 is billed like a PhD question",
    "Both numbers are on the same 42 held-out questions. The choice today is: overpay on everything, or quietly ship wrong answers.");
  const col = (x, head, acc, cost, tone) => {
    label(s, head, { x, y: 2.55, w: 5 });
    T(s, acc, { x, y: 2.85, w: 5, h: 1.3, fontFace: LIGHT, fontSize: 88, color: tone });
    label(s, "ACCURACY", { x, y: 4.3, w: 3 });
    T(s, cost, { x, y: 4.62, w: 5, h: 0.75, fontFace: LIGHT, fontSize: 40, color: tone });
    label(s, "MODEL COST · 42 QUESTIONS", { x, y: 5.35, w: 4 });
  };
  col(L, "ALWAYS THE LARGEST MODEL", "83.3%", "$0.091", INK);
  vline(s, 6.15, 2.6, 2.95);
  col(6.6, "ALWAYS THE SMALLEST MODEL", "73.8%", "$0.0015", MUTED);
  T(s, [{ text: "Pay 60× more, ", options: { color: INK } }, { text: "or be wrong 1 time in 4.", options: { color: PINK } }],
    { x: L, y: 5.95, w: W, h: 0.55, fontFace: DISP, fontSize: 24 });
}
{
  const s = content("02 Problem & context", "02 — CONTEXT", "Decide how much thinking each question deserves",
    "Mapped directly to the hackathon brief: estimator, graph generation, execution, confidence, escalation or termination.");
  const cells = [
    ["PROBLEM STATEMENT", "Build an inference system that chooses, per query, the model, retrieval, tools, verification and budget, and knows when to stop, instead of one fixed pipeline."],
    ["TARGET USERS", "Teams shipping LLM features at scale: support and knowledge assistants, analyst tools over company documents, platform teams paying per-token bills."],
    ["WHY IT MATTERS", "Most traffic is easy. Large-model prices on every request waste money and seconds; small models alone silently ship wrong answers."],
    ["MAPPED CHALLENGE", "SNH'26 AI track: NeuroRoute, Self-Optimizing AI Inference Architecture. Estimator → graph → execution → confidence → escalation."],
  ];
  cells.forEach(([h, b], i) => {
    const x = L + (i % 2) * 6.05, y = 2.55 + Math.floor(i / 2) * 2.05;
    label(s, h, { x, y, w: 5.5, color: PINK });
    T(s, b, { x, y: y + 0.4, w: 5.4, h: 1.4, fontSize: 16, lineSpacingMultiple: 1.15 });
  });
}

// =================================================================================================================
// 03 SOLUTION OVERVIEW
pres.addSection({ title: "03 Solution overview" });
{
  const s = blank("03 Solution overview", "Give the answer before the mechanism. Ranges are two separate runs: cached and fully fresh.");
  kicker(s, "03 — THE ANSWER");
  T(s, [{ text: "NeuroRoute spends computation ", options: { breakLine: false } }, { text: "only where it changes the answer.", options: { color: PINK } }],
    { x: L, y: 1.25, w: 10.8, h: 2.0, fontFace: DISP, fontSize: 44, lineSpacingMultiple: 0.95 });
  const stats = [
    ["≥ 83%", "Sonnet-level accuracy on questions it never saw while being tuned", GREEN],
    ["17–20%", "lower model cost than Sonnet alone, on the same questions", PINK],
    ["87%", "on company-document questions (Sonnet alone: 7%)", GOLD],
  ];
  stats.forEach(([v, d, c], i) => {
    const x = L + i * 4.0;
    T(s, v, { x, y: 4.0, w: 3.9, h: 1.2, fontFace: LIGHT, fontSize: 66, color: c });
    T(s, d, { x, y: 5.25, w: 3.4, h: 0.9, fontSize: 14, color: MUTED, lineSpacingMultiple: 1.1 });
  });
  label(s, "42 HELD-OUT TEST QUESTIONS · 94-QUESTION GRADED BENCHMARK · AMAZON BEDROCK", { x: L, y: 6.85, w: W, color: FAINT });
}
{
  const s = content("03 Solution overview", "03 — ARCHITECTURE", "One loop. Every decision on the record",
    "Walk left to right. The gold loop is the only way back: escalation, checked against the budget, at most twice.");
  const nodes = [
    ["Estimate", "Which path? Rules + a measured document match"],
    ["Plan", "A template, or a validated graph from the planner"],
    ["Execute", "Independent steps in parallel, every call metered"],
    ["Check", "Self-consistency, grounded verifier, rule checks"],
    ["Stop", "With a reason: confident, budget, top tier…"],
  ];
  const gx = 2.42, y = 2.75, d = 0.62;
  nodes.forEach(([h, b], i) => {
    const cx = L + 0.4 + i * gx;
    circle(s, cx, y, d, i === 4 ? GREEN : PINK);
    T(s, String(i + 1), { x: cx, y, w: d, h: d, fontFace: MONO, fontSize: 14, color: i === 4 ? GREEN : PINK, align: "center", valign: "middle" });
    if (i < 4) s.addShape(pres.shapes.LINE, { x: cx + d + 0.12, y: y + d / 2, w: gx - d - 0.24, h: 0, line: { color: FAINT, width: 1, endArrowType: "triangle" }, objectName: "flow" });
    T(s, h, { x: cx - 0.1, y: y + 0.85, w: 2.2, h: 0.45, fontFace: DISP, fontSize: 20 });
    T(s, b, { x: cx - 0.1, y: y + 1.32, w: 2.05, h: 0.85, fontSize: 12.5, color: MUTED, lineSpacingMultiple: 1.1 });
  });
  // escalation loop: Check (3) back to Plan (1), drawn above the nodes
  const xp = L + 0.4 + 1 * gx + d / 2, xc = L + 0.4 + 3 * gx + d / 2, top = 2.3;
  s.addShape(pres.shapes.LINE, { x: xc, y: top, w: 0, h: y - top, line: { color: GOLD, width: 1.25 }, objectName: "loop" });
  s.addShape(pres.shapes.LINE, { x: xp, y: top, w: xc - xp, h: 0, line: { color: GOLD, width: 1.25 }, objectName: "loop" });
  s.addShape(pres.shapes.LINE, { x: xp, y: top, w: 0, h: y - top - 0.02, line: { color: GOLD, width: 1.25, endArrowType: "triangle" }, objectName: "loop" });
  T(s, "not confident → climb one tier, if the budget allows · max 2", { x: xp - 0.6, y: top - 0.34, w: xc - xp + 1.2, h: 0.28, fontFace: MONO, fontSize: 10.5, color: GOLD, align: "center" });
  hline(s, L, 5.55, W);
  label(s, "EVERY QUERY LEAVES A TRACE", { x: L, y: 5.75, w: 4, color: PINK });
  T(s, "route and reason · graph · each step's model, tokens, cost, latency · checks passed or failed · stop reason", { x: L, y: 6.05, w: W, h: 0.4, fontSize: 13, color: MUTED });
}
{
  const s = content("03 Solution overview", "03 — THE PATHS", "Four paths, from free to fifty times the price",
    "The estimator picks the cheapest path that can answer; the check decides whether to climb. Costs are typical single-query costs measured live.");
  const rows = [
    ["B2", "Calculator", "arithmetic, no model call", "$0", 0.02, "7FB8FF"],
    ["A", "Nova Micro + 3 samples", "simple questions, self-checked", "$0.0002", 0.12, GREEN],
    ["B1", "Retrieve → Nova Lite → verifier", "questions about the indexed documents", "$0.0002", 0.12, GOLD],
    ["C", "Claude Sonnet 4.6 / planner", "hard reasoning, or escalation", "≈ $0.01", 1.0, PINK],
  ];
  rows.forEach(([t, h, b, price, frac, c], i) => {
    const y = 2.6 + i * 0.95;
    T(s, t, { x: L, y: y - 0.05, w: 0.9, h: 0.6, fontFace: LIGHT, fontSize: 34, color: c });
    T(s, h, { x: L + 1.0, y, w: 4.2, h: 0.35, fontFace: DISP, fontSize: 17 });
    T(s, b, { x: L + 1.0, y: y + 0.38, w: 4.2, h: 0.3, fontSize: 12.5, color: MUTED });
    const bx = 6.0, bw = 4.9;
    s.addShape(pres.shapes.RECTANGLE, { x: bx, y: y + 0.2, w: Math.max(0.04, bw * frac), h: 0.16, fill: { color: c }, line: { color: c, width: 0 }, objectName: "cost bar " + t });
    tag(s, bx + Math.max(0.04, bw * frac) + 0.2, y + 0.11, price, c);
    if (i < rows.length - 1) hline(s, L, y + 0.82, W);
  });
  label(s, "BAR LENGTH = TYPICAL COST PER QUERY · MEASURED LIVE ON AMAZON BEDROCK", { x: L, y: 6.5, w: W, color: FAINT });
}
{
  const s = content("03 Solution overview", "03 — THE ESTIMATOR", "Retrieval is measured, not guessed",
    "We embed the question and compare it with the document index. The gap between the two groups is wide, so one threshold separates them. This fixed a real bug: any question with 'according to' used to search Alphabet's filings.");
  const ax = L + 0.2, aw = 8.0, ay = 4.35, X = (v) => ax + v * aw;
  const other = [0.12, 0.128, 0.137, 0.148, 0.16, 0.17, 0.18, 0.19, 0.2, 0.21, 0.238, 0.253];
  const docs = [0.587, 0.63, 0.64, 0.646, 0.664, 0.706, 0.724, 0.747, 0.765];
  hline(s, ax, ay, aw, FAINT);
  [0, 0.25, 0.5, 0.75, 1].forEach((v) => label(s, v.toFixed(2), { x: X(v) - 0.25, y: ay + 0.12, w: 0.5, align: "center" }));
  const dot = (v, i, c) => s.addShape(pres.shapes.OVAL, { x: X(v) - 0.08, y: ay - 0.26 - (i % 3) * 0.22, w: 0.16, h: 0.16, fill: { color: c }, line: { color: c, width: 0 }, objectName: "dot" });
  other.forEach((v, i) => dot(v, i, MUTED));
  docs.forEach((v, i) => dot(v, i, GREEN));
  s.addShape(pres.shapes.LINE, { x: X(0.4), y: 3.0, w: 0, h: ay - 3.0 + 0.05, line: { color: GOLD, width: 1.5, dashType: "dash" }, objectName: "threshold" });
  T(s, "retrieve only above 0.40", { x: X(0.4) + 0.12, y: 3.0, w: 3, h: 0.3, fontFace: MONO, fontSize: 11, color: GOLD });
  T(s, "general questions\n0.12 – 0.25", { x: X(0.1), y: ay + 0.5, w: 2.2, h: 0.6, fontFace: MONO, fontSize: 11, color: MUTED });
  T(s, "about the filings\n0.59 – 0.77", { x: X(0.58), y: ay + 0.5, w: 2.2, h: 0.6, fontFace: MONO, fontSize: 11, color: GREEN });
  label(s, "COSINE SIMILARITY: QUESTION ↔ DOCUMENT INDEX (TITAN V2)", { x: ax, y: 2.45, w: 7 });
  // the story, on the right
  T(s, "“What is the meaning of life, according to Jiddu Krishnamurti?”", { x: 9.55, y: 2.6, w: 3.0, h: 1.3, fontSize: 15, italic: true, lineSpacingMultiple: 1.1 });
  T(s, "0.12", { x: 9.55, y: 3.95, w: 3, h: 0.9, fontFace: LIGHT, fontSize: 54, color: MUTED });
  T(s, "Before: sent to Alphabet's filings and refused. Now: no retrieval, a real answer.", { x: 9.55, y: 4.9, w: 3.0, h: 1.0, fontSize: 12.5, color: MUTED, lineSpacingMultiple: 1.1 });
}
{
  const s = content("03 Solution overview", "03 — BUILT DURING THE HACKATHON", "What we built, and what it runs on",
    "Everything on the left was built during the hackathon and is in the repo with 46 unit tests.");
  const built = ["Rule estimator with a measured document-match gate", "Template graphs and a JSON graph planner with a strict validator",
    "Parallel DAG executor, cost and latency metered per step", "Self-consistency confidence, chosen by a controlled experiment",
    "Budgeted escalation with explicit stop reasons", "Cited evidence calculator for numbers from documents",
    "94-question graded benchmark with a dev/test split", "Live streaming demo UI, promo and explainer videos"];
  built.forEach((b, i) => {
    const y = 2.55 + i * 0.5;
    T(s, String(i + 1).padStart(2, "0"), { x: L, y, w: 0.5, h: 0.4, fontFace: MONO, fontSize: 11, color: PINK });
    T(s, b, { x: L + 0.55, y: y - 0.03, w: 6.2, h: 0.4, fontSize: 15 });
  });
  vline(s, 7.75, 2.55, 3.9);
  const stack = [["MODELS", "Nova Micro · Nova Lite · Claude Sonnet 4.6 · Titan Embeddings v2"], ["PLATFORM", "Amazon Bedrock · Converse API"],
    ["CODE", "Python 3.12 · asyncio · boto3 · NumPy · SQLite"], ["DEMO & MEDIA", "HTML/JS live UI · NDJSON streaming · Remotion · ElevenLabs"]];
  stack.forEach(([h, v], i) => {
    const y = 2.55 + i * 1.0;
    label(s, h, { x: 8.15, y, w: 4.4, color: PINK });
    T(s, v, { x: 8.15, y: y + 0.32, w: 4.4, h: 0.6, fontSize: 14, color: INK, lineSpacingMultiple: 1.1 });
  });
}

// =================================================================================================================
// 04 TRACK-SPECIFIC: AI
pres.addSection({ title: "04 AI approach" });
{
  const s = content("04 AI approach", "04 — AI APPROACH  ·  GENAI ROUTING · RAG · BOUNDED AGENT", "Six AI components, one bounded system",
    "Models suggest; code decides. The planner's output and every number from a document are validated by code before they are trusted.");
  const comps = [
    ["Estimator", "Rules flag arithmetic, multiple choice, risk and multi-step work; one Titan embedding decides retrieval."],
    ["RAG", "Top-k passages from the filing index, answered by Nova Lite, checked by a grounded Nova Micro verifier."],
    ["Planner", "Nova Lite writes a JSON graph of up to 6 nodes; code validates operations, dependencies and budget first."],
    ["Self-consistency", "Three extra Nova Micro samples; escalate unless at least 2 of 3 agree with the answer."],
    ["Evidence calculator", "The model quotes figures; code checks each quote exists in the source, then does the maths."],
    ["Escalation policy", "Climb one tier only if spent + expected cost fits the question's budget; at most twice."],
  ];
  comps.forEach(([h, b], i) => {
    const x = L + (i % 3) * 4.0, y = 2.55 + Math.floor(i / 3) * 2.05;
    T(s, String(i + 1).padStart(2, "0"), { x, y, w: 1, h: 0.6, fontFace: LIGHT, fontSize: 30, color: PINK });
    T(s, h, { x, y: y + 0.62, w: 3.6, h: 0.4, fontFace: DISP, fontSize: 17 });
    T(s, b, { x, y: y + 1.02, w: 3.55, h: 0.95, fontSize: 12.5, color: MUTED, lineSpacingMultiple: 1.12 });
  });
}

// =================================================================================================================
// 05 IMPACT & DEMO
pres.addSection({ title: "05 Impact & demo" });
{
  const s = blank("05 Impact & demo", "The turning point of the project. Pause after the number.");
  kicker(s, "05 — THE HARDEST PROBLEM");
  T(s, [
    { text: "Our first self-check let ", options: {} },
    { text: "10 of 15", options: { color: PINK } },
    { text: " wrong answers through.", options: {} },
  ], { x: L, y: 1.9, w: 11.2, h: 2.4, fontFace: DISP, fontSize: 54, lineSpacingMultiple: 0.95 });
  T(s, "So we stopped guessing and ran a controlled experiment.", { x: L, y: 4.6, w: 10, h: 0.5, fontSize: 22, color: MUTED });
}
{
  const s = content("05 Impact & demo", "05 — THE EXPERIMENT", "Four ways to catch a wrong answer",
    "Same 52 development questions, same cached Nova Micro answers, gold answers used only for scoring. The threshold was chosen on dev and confirmed once on the untouched test split.");
  s.addChart(pres.charts.BAR, [{ name: "Caught", labels: ["Rule checks (before)", "Nova Micro verifier", "Nova Lite verifier", "Self-consistency, ≥2 of 3"], values: [6, 3, 6, 17] }], {
    x: L - 0.1, y: 2.45, w: 7.3, h: 3.9, barDir: "bar", chartColors: ["4A4A4F", "4A4A4F", "4A4A4F", GREEN], varyColors: true,
    showValue: true, dataLabelPosition: "outEnd", dataLabelColor: INK, dataLabelFontSize: 16, dataLabelFontFace: LIGHT,
    catAxisLabelColor: INK, catAxisLabelFontSize: 13, catAxisLabelFontFace: BODY, catAxisOrientation: "maxMin", catAxisLineShow: false,
    valAxisHidden: true, valAxisMinVal: 0, valAxisMaxVal: 19, valGridLine: { style: "none" }, catGridLine: { style: "none" },
    showLegend: false, barGapWidthPct: 70,
  });
  label(s, "WRONG ANSWERS CAUGHT, OF 19 · DEV SPLIT", { x: L, y: 2.45, w: 6 });
  T(s, "17/19", { x: 8.45, y: 2.45, w: 4, h: 1.2, fontFace: LIGHT, fontSize: 72, color: GREEN });
  T(s, "caught by asking the small model three more times and checking agreement", { x: 8.45, y: 3.65, w: 4.0, h: 0.8, fontSize: 14, color: MUTED, lineSpacingMultiple: 1.1 });
  hline(s, 8.45, 4.6, 4.1);
  T(s, [{ text: "Model verifiers approved answers that only said ", options: {} }, { text: "“check the official report.”", options: { italic: true, color: INK } }],
    { x: 8.45, y: 4.8, w: 4.1, h: 0.8, fontSize: 13, color: MUTED, lineSpacingMultiple: 1.1 });
  T(s, "Confirmed once on the untouched test split: 8 of 11 caught.", { x: 8.45, y: 5.65, w: 4.1, h: 0.6, fontSize: 13, color: MUTED });
}
{
  const s = content("05 Impact & demo", "05 — PROOF", "Measured on questions it never saw",
    "Ranges are two separate runs on the same 42 test questions: cached (90.5%, $0.067) and fully fresh (83.3%, $0.076). One question is about 2.4 points, so the defensible claim is 'matches or beats'.");
  const bar = (y, name, lo, hi, max, color, text, base) => {
    const bx = L + 2.7, bw = 6.6;
    T(s, name, { x: L, y: y - 0.06, w: 2.5, h: 0.35, fontSize: 14, color: base ? MUTED : INK, align: "right" });
    s.addShape(pres.shapes.RECTANGLE, { x: bx, y, w: bw * lo / max, h: 0.22, fill: { color }, line: { color, width: 0 }, objectName: "bar " + name });
    if (hi > lo) s.addShape(pres.shapes.RECTANGLE, { x: bx + bw * lo / max, y, w: bw * (hi - lo) / max, h: 0.22, fill: { color, transparency: 60 }, line: { color, width: 0 }, objectName: "range " + name });
    T(s, text, { x: bx + bw * hi / max + 0.2, y: y - 0.1, w: 2.6, h: 0.4, fontFace: LIGHT, fontSize: 18, color: base ? MUTED : color });
  };
  label(s, "ACCURACY · 42 TEST QUESTIONS", { x: L, y: 2.35, w: 6, color: PINK });
  bar(2.78, "Sonnet alone", 83.3, 83.3, 100, FAINT, "83.3%", true);
  bar(3.2, "NeuroRoute", 83.3, 90.5, 100, GREEN, "83.3 – 90.5%");
  label(s, "MODEL COST · SAME QUESTIONS", { x: L, y: 3.8, w: 6, color: PINK });
  bar(4.23, "Sonnet alone", 0.0912, 0.0912, 0.0912, FAINT, "$0.091", true);
  bar(4.65, "NeuroRoute", 0.067, 0.0757, 0.0912, PINK, "$0.067 – 0.076");
  label(s, "COMPANY-DOCUMENT QUESTIONS · ALL 94", { x: L, y: 5.25, w: 6, color: PINK });
  bar(5.68, "Sonnet alone", 7, 7, 100, FAINT, "7%", true);
  bar(6.1, "NeuroRoute", 87, 87, 100, GOLD, "87%");
  T(s, "Retrieve → Sonnet: 80%", { x: L + 2.7, y: 6.4, w: 4, h: 0.25, fontFace: MONO, fontSize: 9.5, color: MUTED });
}
{
  const s = content("05 Impact & demo", "05 — IMPACT", "Why it matters beyond this hackathon",
    "Impact on the left, what is genuinely new on the right.");
  const impact = [["Efficiency", "Easy traffic stays on paths that cost fractions of a cent; the large model is paid for only when it is needed."],
    ["Trust", "Every answer carries its checks, cost and stop reason; numbers from documents carry citations."],
    ["Scale", "Pluggable tiers and models, a budget per query, every decision logged for audit."]];
  impact.forEach(([h, b], i) => {
    const y = 2.55 + i * 1.3;
    T(s, h, { x: L, y, w: 5, h: 0.4, fontFace: DISP, fontSize: 19, color: GREEN });
    T(s, b, { x: L, y: y + 0.42, w: 5.3, h: 0.8, fontSize: 14, color: MUTED, lineSpacingMultiple: 1.12 });
  });
  vline(s, 6.55, 2.6, 3.8);
  label(s, "WHAT IS DIFFERENT", { x: 7.0, y: 2.55, w: 5, color: PINK });
  const diff = ["The confidence method was chosen by experiment, not by assumption", "Retrieval is decided by measured similarity, not keywords",
    "Planner output is validated, never executed blindly", "Honest evaluation: held-out split, graded gold answers, gold errors logged"];
  diff.forEach((d, i) => {
    const y = 3.0 + i * 0.82;
    circle(s, 7.0, y + 0.06, 0.18, PINK, PINK);
    T(s, d, { x: 7.4, y, w: 5.1, h: 0.75, fontSize: 15, lineSpacingMultiple: 1.1 });
  });
}
{
  const s = content("05 Impact & demo", "05 — DEMO FLOW", "In the demo, watch for four moments",
    "Run python server.py --live and scroll to the end. Type each question; point at the tier badge, the node graph, the running cost and the stop reason.");
  const steps = [
    ["Escalation", "“Which Gilbert and Sullivan operetta is sub-titled The Slave of Duty?”", "Three samples disagree, so it climbs to Sonnet and gets it right.", GOLD],
    ["Free answer", "“17 × 23 + 4”", "Calculator path: no model call, $0, instant.", "7FB8FF"],
    ["Grounded", "“Alphabet Q3 cloud growth”", "Matches the filings, so it retrieves, verifies and shows the cost.", GREEN],
    ["No false retrieval", "“Meaning of life, according to Krishnamurti?”", "Similarity 0.12: no document search, a real answer.", PINK],
  ];
  const cw = W / 4;
  hline(s, L, 2.86, W - 0.3, FAINT);
  steps.forEach(([h, q, w, c], i) => {
    const x = L + i * cw;
    circle(s, x, 2.7, 0.32, c, BG);
    T(s, String(i + 1), { x, y: 2.7, w: 0.32, h: 0.32, fontFace: MONO, fontSize: 11, color: c, align: "center", valign: "middle" });
    T(s, h, { x, y: 3.3, w: cw - 0.35, h: 0.45, fontFace: DISP, fontSize: 18 });
    T(s, q, { x, y: 3.85, w: cw - 0.35, h: 1.0, fontFace: MONO, fontSize: 11, color: MUTED, lineSpacingMultiple: 1.15 });
    T(s, w, { x, y: 4.95, w: cw - 0.4, h: 1.1, fontSize: 14, lineSpacingMultiple: 1.1 });
  });
  label(s, "ON EVERY ANSWER: TIER BADGE · LIVE NODE GRAPH · RUNNING COST · STOP REASON", { x: L, y: 6.45, w: W, color: PINK });
}

// =================================================================================================================
// AI TRACK CHECKLIST
pres.addSection({ title: "AI track checklist" });
{
  const s = content("AI track checklist", "AI TRACK CHECKLIST — 1/2", "Spec sheet",
    "No fine-tuning and no GPUs: the system's value comes from routing and checking, on fully managed Bedrock models.");
  const rows = [
    ["MODELS", "Nova Micro (small) · Nova Lite (medium, planner) · Claude Sonnet 4.6 (large) · Titan Embeddings v2"],
    ["PROVIDER", "Amazon Bedrock, Converse API, ap-southeast-2; Sonnet via the au. cross-region inference profile"],
    ["DATASETS", "94 graded questions · TriviaQA, GSM8K, MMLU-Pro, arithmetic, 15 on Alphabet's Q3 2025 filings · 52 dev / 42 test"],
    ["FINE-TUNING", "None. Models are used as served; behaviour comes from routing, prompts and validation"],
    ["TRAINING TIME", "None. One-off index build: 300 chunks embedded once"],
    ["GPU / VRAM", "None. Serverless inference on Bedrock; the orchestrator runs on a laptop CPU"],
    ["EMBEDDINGS", "Titan v2 · 512-d, normalised · 300 chunks (1,200 chars, 200 overlap) · NumPy cosine index · top-k 4 or 8"],
    ["PIPELINES", "RAG: retrieve → Nova Lite → grounded verifier · Agent: ≤ 6-node JSON graph, validated before it runs"],
  ];
  rows.forEach(([k, v], i) => {
    const y = 2.4 + i * 0.53;
    label(s, k, { x: L, y: y + 0.05, w: 2.3, color: PINK });
    T(s, v, { x: L + 2.4, y, w: W - 2.4, h: 0.45, fontSize: 13 });
    hline(s, L, y + 0.47, W);
  });
}
{
  const s = content("AI track checklist", "AI TRACK CHECKLIST — 2/2  ·  TOKENS & LATENCY", "What a question actually costs",
    "Four single live runs, uncached, on 5 Dec 2026. Each latency includes about 2.2 s for the first embedding call of a freshly started process; a warm server pays about 0.36 s.");
  const receipts = [
    ["SIMPLE TRIVIA", "A → C", [["model calls", "5"], ["tokens in", "84"], ["tokens out", "1,528"]], "$0.00078", "7.3 s"],
    ["COMPANY DOCUMENT", "B1 → C", [["model calls", "6"], ["tokens in", "8,551"], ["tokens out", "235"]], "$0.0096", "6.7 s"],
    ["HARD ANALYSIS", "C · planner", [["model calls", "2"], ["tokens in", "716"], ["tokens out", "1,008"]], "$0.00019", "6.0 s"],
    ["ARITHMETIC", "B2", [["model calls", "0"], ["tokens in", "0"], ["tokens out", "0"]], "$0", "<1 ms*"],
  ];
  const cw = 2.8, gap = (W - 4 * cw) / 3;
  receipts.forEach(([h, path, lines, cost, lat], i) => {
    const x = L + i * (cw + gap), y = 2.45;
    s.addShape(pres.shapes.RECTANGLE, { x, y, w: cw, h: 3.55, fill: { color: PAPER }, line: { color: PAPER, width: 0 }, objectName: "receipt " + h });
    const pad = 0.22, iw = cw - 2 * pad;
    T(s, h, { x: x + pad, y: y + 0.22, w: iw, h: 0.3, fontFace: MONO, fontSize: 11, bold: true, color: PAPER_INK });
    T(s, "path  " + path, { x: x + pad, y: y + 0.52, w: iw, h: 0.3, fontFace: MONO, fontSize: 10.5, color: "6B6B6B" });
    const dash = "- - - - - - - - - - - - - - -";
    T(s, dash, { x: x + pad, y: y + 0.86, w: iw, h: 0.25, fontFace: MONO, fontSize: 9, color: "9A9A9A" });
    lines.forEach(([k, v], j) => {
      T(s, k, { x: x + pad, y: y + 1.12 + j * 0.34, w: iw, h: 0.3, fontFace: MONO, fontSize: 11, color: PAPER_INK });
      T(s, v, { x: x + pad, y: y + 1.12 + j * 0.34, w: iw, h: 0.3, fontFace: MONO, fontSize: 11, color: PAPER_INK, align: "right" });
    });
    T(s, dash, { x: x + pad, y: y + 2.18, w: iw, h: 0.25, fontFace: MONO, fontSize: 9, color: "9A9A9A" });
    T(s, "TOTAL", { x: x + pad, y: y + 2.5, w: iw, h: 0.4, fontFace: MONO, fontSize: 11, bold: true, color: PAPER_INK, valign: "middle" });
    T(s, cost, { x: x + pad, y: y + 2.42, w: iw, h: 0.5, fontFace: DISP, fontSize: 22, color: PAPER_INK, align: "right", valign: "middle" });
    T(s, "latency", { x: x + pad, y: y + 3.0, w: iw, h: 0.3, fontFace: MONO, fontSize: 11, color: "6B6B6B" });
    T(s, lat, { x: x + pad, y: y + 3.0, w: iw, h: 0.3, fontFace: MONO, fontSize: 11, color: "6B6B6B", align: "right" });
  });
  label(s, "*CALCULATOR STEP · BENCHMARK MEDIANS, 94 QUESTIONS UNCACHED: NEUROROUTE 4.0 s · SONNET 5.3 s · MICRO 6.0 s", { x: L, y: 6.25, w: W, color: MUTED });
  label(s, "TIER A p90 ≈ 26 s UNDER LOAD (ACCOUNT RATE LIMITS); A SINGLE TIER-A QUERY MEASURED 3.2 s", { x: L, y: 6.52, w: W, color: GOLD });
}

// =================================================================================================================
// CLOSE
pres.addSection({ title: "Limits & close" });
{
  const s = content("Limits & close", "HONEST LIMITS", "What isn't finished, yet",
    "Saying this out loud is part of the evaluation design: these are the next steps, not hidden gaps.");
  const lim = [["Image and audio", "detected and reported, not yet handled"], ["A learned estimator", "today it is rules plus one measured signal"],
    ["The feedback loop", "plumbing is built, no labelled data yet"], ["A bigger test set", "one question ≈ 2.4 points; runs vary slightly"]];
  lim.forEach(([h, b], i) => {
    const x = L + (i % 2) * 6.05, y = 2.85 + Math.floor(i / 2) * 1.75;
    circle(s, x, y + 0.08, 0.26, GOLD, BG);
    T(s, h, { x: x + 0.5, y, w: 5.2, h: 0.45, fontFace: DISP, fontSize: 20 });
    T(s, b, { x: x + 0.5, y: y + 0.5, w: 5.2, h: 0.4, fontSize: 14, color: MUTED });
  });
}
{
  const s = blank("Limits & close", "End on the line, then point at the QR code.");
  T(s, [{ text: "Spend computation only", options: { breakLine: true } }, { text: "where it ", options: {} }, { text: "changes the answer.", options: { color: PINK } }],
    { x: L, y: 1.75, w: 9.0, h: 2.0, fontFace: DISP, fontSize: 48, lineSpacingMultiple: 0.95 });
  T(s, [{ text: "Neuro", options: { color: INK } }, { text: "Route", options: { color: PINK } }], { x: L, y: 4.55, w: 5, h: 0.5, fontFace: DISP, fontSize: 24 });
  const links = [["REPO", REPO], ["PROMO · 30 s", "submission/videos/neuroroute_promo.mp4"], ["EXPLAINER · 3 min", "submission/videos/neuroroute_explainer.mp4"], ["RUN", "python server.py --live"]];
  links.forEach(([k, v], i) => {
    label(s, k, { x: L, y: 5.3 + i * 0.36, w: 2.2 });
    T(s, v, { x: L + 2.2, y: 5.27 + i * 0.36, w: 6, h: 0.3, fontFace: MONO, fontSize: 11 });
  });
  s.addImage({ path: "assets/qr_repo.png", x: 9.85, y: 1.6, w: 2.7, h: 2.7, altText: "QR code linking to the NeuroRoute GitHub repository" });
  label(s, "SCAN · CODE, DATA, RESULTS", { x: 9.85, y: 4.45, w: 2.9, align: "left" });
}

(async () => {
  const out = "NeuroRoute_SNH26_submission.pptx";
  await pres.writeFile({ fileName: out });
  await applyTheme(out, THEME);
  console.log("wrote", out);
})();
