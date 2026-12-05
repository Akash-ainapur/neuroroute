// SNH'26 submission deck for NeuroRoute, following https://snh.hiringspectov.com/submission/format/
// node build_deck.js  →  NeuroRoute_SNH26_submission.pptx
const pptxgen = require("pptxgenjs");
const { applyTheme } = require(process.env.PPTX_SKILL + "/scripts/apply_theme.js");

const BG = "0B0B0D", CARD = "18181B", LINE = "2C2C30", INK = "F5F5F7", DIM = "9A9AA0";
const PINK = "FF9FC8", GREEN = "5BE49B", GOLD = "FFD27F", BLUE = "7FB8FF", RED = "FF6A4D";
const THEME = {
  name: "NeuroRoute", headFontFace: "Calibri", bodyFontFace: "Calibri",
  colors: { dk1: "0B0B0D", lt1: "FFFFFF", dk2: "18181B", lt2: "F5F5F7", accent1: PINK, accent2: GREEN, accent3: GOLD,
    accent4: BLUE, accent5: RED, accent6: DIM, hlink: PINK, folHlink: GOLD },
};
const REPO = "github.com/Akash-ainapur/neuroroute";

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE";                       // 13.33 x 7.5 in
pres.theme = { headFontFace: "Calibri", bodyFontFace: "Calibri" };
pres.title = "NeuroRoute — SNH'26 submission";
pres.author = "NeuroRoute team";

const footer = [
  { text: { text: "NeuroRoute  ·  SNH'26  ·  AI track", options: { x: 0.6, y: 7.0, w: 6, h: 0.3, fontSize: 10, color: DIM, margin: 0 } } },
];
pres.defineSlideMaster({
  title: "NR_TITLE", background: { color: BG },
  objects: [{ placeholder: { options: { name: "title", type: "title", x: 0.8, y: 2.2, w: 11.7, h: 1.4, fontSize: 60, bold: true, color: INK, valign: "middle", margin: 0 }, text: "" } }],
});
pres.defineSlideMaster({
  title: "NR_CONTENT", background: { color: BG },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.62, w: 12.1, h: 0.8, fontSize: 34, bold: true, color: INK, valign: "top", align: "left", margin: 0 }, text: "" } },
    ...footer,
  ],
  slideNumber: { x: 12.2, y: 7.0, w: 0.5, h: 0.3, fontSize: 10, color: DIM, align: "right" },
});

// helpers ------------------------------------------------------------------------------------------------
const kicker = (s, t) => s.addText(t.toUpperCase(), { x: 0.6, y: 0.3, w: 12, h: 0.3, fontSize: 12, bold: true, color: PINK, charSpacing: 3, margin: 0, isTextBox: true, objectName: "kicker" });
const content = (section, k, title) => {
  const s = pres.addSlide({ masterName: "NR_CONTENT", sectionTitle: section });
  kicker(s, k);
  s.addText(title, { placeholder: "title" });
  return s;
};
const card = (s, x, y, w, h, name) => s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.12, fill: { color: CARD }, line: { color: LINE, width: 0.75 }, objectName: name });
const txt = (s, t, o) => s.addText(t, { isTextBox: true, margin: 0, color: INK, fontSize: 15, valign: "top", ...o });
const dot = (s, x, y, color, label) => {
  s.addShape(pres.shapes.OVAL, { x, y, w: 0.42, h: 0.42, fill: { color }, line: { color, width: 0 }, objectName: "dot " + label });
  txt(s, label, { x, y: y + 0.01, w: 0.42, h: 0.4, fontSize: 14, bold: true, color: BG, align: "center", valign: "middle" });
};
const bullets = (items, o = {}) => items.map((it, i) => ({
  text: it, options: { bullet: { indent: 18 }, breakLine: i < items.length - 1, paraSpaceAfter: 6, ...o },
}));

// 1 · Basic information ---------------------------------------------------------------------------------------
pres.addSection({ title: "01 Basic information" });
{
  const s = pres.addSlide({ masterName: "NR_TITLE", sectionTitle: "01 Basic information" });
  txt(s, "SNH'26  ·  PROJECT SUBMISSION", { x: 0.8, y: 1.55, w: 8, h: 0.4, fontSize: 14, bold: true, color: PINK, charSpacing: 3 });
  s.addText([{ text: "Neuro", options: { color: INK } }, { text: "Route", options: { color: PINK } }], { placeholder: "title" });
  txt(s, "Self-optimizing AI inference: spend computation only where it changes the answer", { x: 0.8, y: 3.6, w: 11.5, h: 0.5, fontSize: 22, color: DIM });
  const rows = [["Full name", "[Your full name]"], ["Track", "AI"], ["Project ID", "[Your project ID]"],
    ["Project title", "NeuroRoute — Self-Optimizing AI Inference Architecture"]];
  rows.forEach(([k, v], i) => {
    txt(s, k, { x: 0.8, y: 4.6 + i * 0.48, w: 2.2, h: 0.4, fontSize: 15, color: DIM });
    txt(s, v, { x: 3.0, y: 4.6 + i * 0.48, w: 9.4, h: 0.4, fontSize: 15, bold: true, color: v.startsWith("[") ? GOLD : INK });
  });
  txt(s, REPO + "   ·   demo: python server.py --live", { x: 0.8, y: 6.75, w: 11.5, h: 0.35, fontSize: 12, color: DIM });
  s.addNotes("Fill in your full name and project ID before submitting (shown in gold). Code, benchmark, results and both videos are in the GitHub repo.");
}

// 2 · Problem & context -----------------------------------------------------------------------------------------
pres.addSection({ title: "02 Problem & context" });
{
  const s = content("02 Problem & context", "02 · Problem & context", "One model for every question is the wrong trade");
  card(s, 0.6, 1.75, 3.9, 2.35, "stat large");
  txt(s, "Always the largest model", { x: 0.85, y: 1.95, w: 3.4, h: 0.35, fontSize: 15, color: DIM });
  txt(s, "83.3%  ·  $0.091", { x: 0.85, y: 2.4, w: 3.5, h: 0.8, fontSize: 30, bold: true });
  txt(s, "accurate, but pays top price even for 2 + 2", { x: 0.85, y: 3.3, w: 3.4, h: 0.6, fontSize: 13, color: DIM });
  card(s, 0.6, 4.3, 3.9, 2.35, "stat small");
  txt(s, "Always the smallest model", { x: 0.85, y: 4.5, w: 3.4, h: 0.35, fontSize: 15, color: DIM });
  txt(s, "73.8%  ·  $0.002", { x: 0.85, y: 4.95, w: 3.5, h: 0.8, fontSize: 30, bold: true, color: RED });
  txt(s, "cheap, but wrong about 1 time in 4", { x: 0.85, y: 5.85, w: 3.4, h: 0.6, fontSize: 13, color: DIM });
  txt(s, "same 42 held-out test questions · Amazon Bedrock", { x: 0.6, y: 6.7, w: 3.9, h: 0.3, fontSize: 10, color: DIM });

  const blocks = [
    ["Problem statement", "Build an inference system that decides, per query, which model, retrieval, tool and verification to use, how much budget to allow, and when to stop, instead of a fixed pipeline."],
    ["Target users", "Teams running LLM features at scale: support and knowledge assistants, analyst tools over company documents, platform teams paying per-token bills."],
    ["Why it matters", "Most traffic is easy. Paying large-model prices for every request wastes money and latency; using only small models silently ships wrong answers."],
    ["Mapped challenge", "SNH'26 AI track: “NeuroRoute — Self-Optimizing AI Inference Architecture” (estimator → graph → execution → confidence → escalation/termination)."],
  ];
  blocks.forEach(([h, b], i) => {
    const y = 1.75 + i * 1.22;
    txt(s, h, { x: 4.95, y, w: 7.8, h: 0.35, fontSize: 17, bold: true, color: PINK });
    txt(s, b, { x: 4.95, y: y + 0.38, w: 7.8, h: 0.8, fontSize: 14 });
  });
  s.addNotes("Numbers: test split of the project benchmark (42 questions never used for tuning). Sonnet 4.6 alone vs Nova Micro alone.");
}

// 3 · Solution overview: architecture ----------------------------------------------------------------------------
pres.addSection({ title: "03 Solution overview" });
{
  const s = content("03 Solution overview", "03 · Solution overview", "Architecture: one loop, six decisions, every step traced");
  const stages = [["Query", DIM], ["Complexity\nestimator", PINK], ["Graph\ntemplate / planner", PINK], ["Parallel\nexecutor", PINK], ["Confidence\ncheck", PINK], ["Stop\nwith reason", GREEN]];
  const w = 1.72, gap = 0.36, y = 1.95;
  stages.forEach(([t, c], i) => {
    const x = 0.6 + i * (w + gap);
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h: 1.05, rectRadius: 0.12, fill: { color: CARD }, line: { color: c, width: 1.5 }, objectName: "stage " + i });
    txt(s, t, { x, y, w, h: 1.05, fontSize: 14, bold: true, align: "center", valign: "middle" });
    if (i < stages.length - 1) s.addShape(pres.shapes.LINE, { x: x + w + 0.04, y: y + 0.52, w: gap - 0.08, h: 0, line: { color: DIM, width: 1.25, endArrowType: "triangle" }, objectName: "arrow " + i });
  });
  // escalation loop: confidence → back to graph
  const xg = 0.6 + 2 * (w + gap) + w / 2, xc = 0.6 + 4 * (w + gap) + w / 2;
  s.addShape(pres.shapes.LINE, { x: xc, y: y + 1.05, w: 0, h: 0.45, line: { color: GOLD, width: 1.5 }, objectName: "loop down" });
  s.addShape(pres.shapes.LINE, { x: xg, y: y + 1.5, w: xc - xg, h: 0, line: { color: GOLD, width: 1.5 }, objectName: "loop across" });
  s.addShape(pres.shapes.LINE, { x: xg, y: y + 1.05, w: 0, h: 0.45, flipV: true, line: { color: GOLD, width: 1.5, endArrowType: "triangle" }, objectName: "loop up" });
  txt(s, "not confident → escalate one tier if the budget allows (max 2)", { x: xg, y: y + 1.6, w: xc - xg, h: 0.35, fontSize: 13, color: GOLD, align: "center" });

  const tiers = [["A", "Nova Micro + 3 self-consistency samples", GREEN], ["B1", "retrieve → Nova Lite → verifier", GOLD], ["B2", "safe calculator (no model)", BLUE], ["C", "Claude Sonnet 4.6 / bounded planner", PINK]];
  tiers.forEach(([t, d, c], i) => {
    const x = 0.6 + i * 3.08;
    card(s, x, 4.25, 2.9, 1.25, "tier " + t);
    txt(s, t, { x: x + 0.25, y: 4.38, w: 1, h: 0.5, fontSize: 26, bold: true, color: c });
    txt(s, d, { x: x + 0.25, y: 4.9, w: 2.5, h: 0.55, fontSize: 13, color: INK });
  });
  card(s, 0.6, 5.75, 12.1, 0.95, "trace store");
  txt(s, "Trace store (SQLite)", { x: 0.85, y: 5.9, w: 3, h: 0.35, fontSize: 15, bold: true });
  txt(s, "route and reason · graph · every step's model, tokens, cost, latency · confidence checks · stop reason: confident · top_tier · budget · max_escalations · insufficient_evidence · tool_error", { x: 0.85, y: 6.25, w: 11.6, h: 0.4, fontSize: 12, color: DIM });
  s.addNotes("Code: neuroroute/controller.py is the loop; brain/estimator.py, graph_builder.py, planner.py, executor.py, confidence.py, policy.py; storage/trace_store.py.");
}
{
  const s = content("03 Solution overview", "03 · Solution overview", "Technologies, and what was built during the hackathon");
  card(s, 0.6, 1.75, 5.6, 4.1, "tech card");
  txt(s, "Key technologies", { x: 0.9, y: 1.95, w: 5, h: 0.4, fontSize: 18, bold: true, color: PINK });
  txt(s, bullets([
    "Amazon Bedrock (Converse API): Nova Micro, Nova Lite, Claude Sonnet 4.6",
    "Titan Text Embeddings v2 (512-d) + NumPy cosine index",
    "Python 3.12 asyncio · boto3 · SQLite traces",
    "Standard-library HTTP server streaming NDJSON events",
    "Animated HTML/JS demo UI",
    "Remotion + ElevenLabs for the promo and explainer videos",
  ]), { x: 0.9, y: 2.5, w: 5.1, h: 3.2, fontSize: 15 });
  card(s, 6.5, 1.75, 6.2, 4.1, "built card");
  txt(s, "Built during the hackathon", { x: 6.8, y: 1.95, w: 5.6, h: 0.4, fontSize: 18, bold: true, color: GREEN });
  txt(s, bullets([
    "Rule estimator + measured document-match gate",
    "Template graphs and a JSON graph planner with a strict validator",
    "Parallel DAG executor with per-step cost/latency metering",
    "Confidence checks; self-consistency chosen by experiment",
    "Budgeted escalation ladder with explicit stop reasons",
    "Cited evidence calculator for numbers from documents",
    "94-question graded benchmark, baselines, dev/test split",
    "Live streaming demo UI · 46 unit tests",
  ]), { x: 6.8, y: 2.5, w: 5.7, h: 3.25, fontSize: 15 });
}

// 4 · Track-specific: AI ------------------------------------------------------------------------------------------
pres.addSection({ title: "04 AI approach" });
{
  const s = content("04 AI approach", "04 · Track-specific: AI", "AI approach: routing, RAG and a bounded agentic planner");
  const comps = [
    ["1", PINK, "Complexity estimator", "Rules flag arithmetic, multiple choice, risk and multi-step; a Titan embedding decides retrieval (≥ 0.40 similarity to the index)."],
    ["2", GOLD, "RAG pipeline", "Top-k passages from the filing index, answered by Nova Lite, checked by a grounded Nova Micro verifier."],
    ["3", PINK, "Bounded graph planner (agentic)", "For hard questions Nova Lite writes a JSON graph (≤ 6 nodes); code validates ops, dependencies, roles and budget before anything runs."],
    ["4", GREEN, "Self-consistency confidence", "Three extra Nova Micro samples; escalate unless at least 2 of 3 agree with the answer."],
    ["5", BLUE, "Evidence calculator", "The model extracts quoted figures; code checks each quote is in the source, then computes. No citation, no answer."],
    ["6", RED, "Escalation policy", "Climb one tier only if spent + expected next cost fits the question's budget; at most 2 escalations."],
  ];
  comps.forEach(([n, c, h, b], i) => {
    const col = i % 2, row = Math.floor(i / 2);
    const x = 0.6 + col * 6.15, y = 1.8 + row * 1.65;
    card(s, x, y, 5.95, 1.45, "component " + n);
    dot(s, x + 0.25, y + 0.25, c, n);
    txt(s, h, { x: x + 0.85, y: y + 0.22, w: 4.9, h: 0.4, fontSize: 16, bold: true });
    txt(s, b, { x: x + 0.85, y: y + 0.62, w: 4.9, h: 0.8, fontSize: 13, color: DIM });
  });
}

// 5 · Impact & demo -----------------------------------------------------------------------------------------------
pres.addSection({ title: "05 Impact & demo" });
{
  const s = content("05 Impact & demo", "05 · Innovation", "Confidence: we ran an experiment instead of guessing");
  s.addChart(pres.charts.BAR, [{ name: "Wrong answers caught (of 19)", labels: ["Rule checks (before)", "Nova Micro verifier", "Nova Lite verifier", "Self-consistency ≥2 of 3"], values: [6, 3, 6, 17] }], {
    x: 0.6, y: 1.7, w: 7.4, h: 4.6, barDir: "bar", chartColors: [DIM, DIM, DIM, GREEN], varyColors: true,
    showValue: true, dataLabelPosition: "outEnd", dataLabelColor: INK, dataLabelFontSize: 14, dataLabelFontFace: "+mn-lt",
    catAxisLabelColor: INK, catAxisLabelFontSize: 13, catAxisLabelFontFace: "+mn-lt", catAxisOrientation: "maxMin",
    valAxisHidden: true, valAxisMaxVal: 19, valAxisMinVal: 0, valGridLine: { style: "none" }, catGridLine: { style: "none" },
    showLegend: false, showTitle: true, title: "Development split · wrong Nova Micro answers caught (of 19)", titleColor: DIM, titleFontSize: 13, titleFontFace: "+mn-lt",
    catAxisLineShow: false, barGapWidthPct: 60,
  });
  card(s, 8.4, 1.7, 4.3, 4.6, "experiment findings");
  txt(s, "What we learned", { x: 8.7, y: 1.9, w: 3.8, h: 0.4, fontSize: 17, bold: true, color: PINK });
  txt(s, bullets([
    "The first version passed 10 of 15 wrong answers",
    "Model verifiers approved non-answers such as “check the official report”",
    "Self-consistency caught 17 of 19 on dev; confirmed once on the untouched test split (8 of 11)",
    "Limit: a model that is consistently wrong is not caught",
  ]), { x: 8.7, y: 2.45, w: 3.8, h: 3.7, fontSize: 14 });
  txt(s, "experiments/confidence/ · gold answers used only for scoring · threshold chosen on dev", { x: 0.6, y: 6.45, w: 12, h: 0.3, fontSize: 11, color: DIM });
}
{
  const s = content("05 Impact & demo", "05 · Impact", "Sonnet-level accuracy at lower cost, on held-out questions");
  const stats = [["83–90%", "test accuracy, two runs\n(Sonnet alone: 83.3%)", GREEN], ["17–20%", "lower model cost than\nSonnet alone", PINK], ["87%", "document questions\n(Sonnet alone: 7%; retrieve → Sonnet: 80%)", GOLD]];
  stats.forEach(([v, l, c], i) => {
    const x = 0.6 + i * 4.1;
    card(s, x, 1.75, 3.9, 2.15, "stat " + i);
    txt(s, v, { x: x + 0.3, y: 1.95, w: 3.4, h: 0.95, fontSize: 50, bold: true, color: c });
    txt(s, l, { x: x + 0.3, y: 2.95, w: 3.4, h: 0.85, fontSize: 13, color: DIM });
  });
  txt(s, "Expected impact", { x: 0.6, y: 4.2, w: 6, h: 0.4, fontSize: 17, bold: true, color: PINK });
  txt(s, bullets([
    "Efficiency: easy traffic stays on $0.00002 paths; the large model is paid for only when needed",
    "Trust: every answer carries its checks, cost and stop reason; document numbers carry citations",
    "Scale: pluggable tiers and models, budgets per query, all decisions logged for audit",
  ]), { x: 0.6, y: 4.7, w: 6, h: 2.1, fontSize: 14 });
  txt(s, "Key differentiators", { x: 6.9, y: 4.2, w: 5.8, h: 0.4, fontSize: 17, bold: true, color: GREEN });
  txt(s, bullets([
    "Confidence method chosen by a controlled experiment, not by assumption",
    "Retrieval decided by measured similarity, not keywords",
    "Planner output is validated code, never executed blindly",
    "Honest evaluation: dev/test split, graded gold answers, gold errors logged",
  ]), { x: 6.9, y: 4.7, w: 5.8, h: 2.1, fontSize: 14 });
  s.addNotes("Accuracy range = cached run (90.5%) and fully fresh run (83.3%) on the same 42 test questions; one question is about 2.4 points.");
}
{
  const s = content("05 Impact & demo", "05 · Demo flow", "Demo: what the jury should notice");
  const steps = [
    ["Simple trivia", "“Which Gilbert and Sullivan operetta is sub-titled The Slave of Duty?”", "Tier A runs the answer and 3 samples in parallel; they disagree, so it escalates to Sonnet and returns the right answer."],
    ["Arithmetic", "“17 × 23 + 4”", "Tier B2: the calculator answers instantly, no model call, $0."],
    ["Company document", "“Alphabet Q3 cloud growth”", "The document-match gate sends it to retrieval; the answer is grounded and verified, with cost on screen."],
    ["General knowledge", "“What is the meaning of life according to Jiddu Krishnamurti?”", "No document match (0.12), so no retrieval: a full answer instead of “not in the sources”."],
  ];
  steps.forEach(([h, q, w], i) => {
    const y = 1.75 + i * 1.22;
    dot(s, 0.6, y + 0.05, [GREEN, BLUE, GOLD, PINK][i], String(i + 1));
    txt(s, h, { x: 1.25, y, w: 3, h: 0.4, fontSize: 17, bold: true });
    txt(s, q, { x: 1.25, y: y + 0.42, w: 4.2, h: 0.65, fontSize: 13, italic: true, color: DIM });
    txt(s, w, { x: 5.7, y: y + 0.05, w: 7, h: 0.95, fontSize: 14 });
  });
  txt(s, "Watch the tier badge, the node graph lighting up, the running cost and the stop reason on every answer.", { x: 0.6, y: 6.6, w: 12, h: 0.35, fontSize: 13, color: PINK });
}

// AI track checklist -------------------------------------------------------------------------------------------------
pres.addSection({ title: "AI track checklist" });
{
  const s = content("AI track checklist", "AI track checklist", "Models, data, training and infrastructure");
  const H = (t) => ({ text: t, options: { bold: true, color: PINK, fill: { color: CARD } } });
  const rows = [
    ["Models used", "Amazon Nova Micro (small), Amazon Nova Lite (medium, planner), Claude Sonnet 4.6 (large), Titan Text Embeddings v2"],
    ["Model / provider", "Amazon Bedrock, Converse API, ap-southeast-2 (Sonnet via the au. cross-region inference profile)"],
    ["Dataset(s)", "94-question graded benchmark: TriviaQA, GSM8K, MMLU-Pro, generated arithmetic, 15 questions on Alphabet's Q3 2025 8-K / 424B2 filings; 52 dev / 42 test"],
    ["Fine-tuning", "None. All models are used as served; behaviour comes from routing, prompts and validation"],
    ["Training time", "None. One-off index build: 300 chunks embedded once with Titan v2"],
    ["GPU + VRAM", "None. Fully managed serverless inference on Bedrock; the orchestrator runs on a laptop CPU"],
    ["Embedding / vector DB", "Titan v2, 512 dimensions, normalised; 300 chunks (1,200 chars, 200 overlap) in a NumPy cosine index; top-k 4 or 8"],
    ["RAG / agent pipeline", "retrieve → Nova Lite answer → Nova Micro grounded verifier; planner emits a ≤ 6-node JSON graph, validated before execution"],
  ];
  s.addTable([[H("Item"), H("NeuroRoute")], ...rows.map(([a, b]) => [{ text: a, options: { bold: true, color: INK } }, { text: b, options: { color: INK } }])], {
    x: 0.6, y: 1.65, w: 12.1, colW: [2.6, 9.5], fontSize: 13, fontFace: "Calibri", border: { type: "solid", color: LINE, pt: 0.75 },
    fill: { color: BG }, valign: "middle", rowH: 0.56, margin: [4, 8, 4, 8],
  });
}
{
  const s = content("AI track checklist", "AI track checklist", "Token usage and end-to-end latency");
  const H = (t) => ({ text: t, options: { bold: true, color: PINK, fill: { color: CARD } } });
  const rows = [
    ["Simple trivia", "A → C", "84 in / 1,528 out\n(4 × Micro + Sonnet)", "$0.00078", "7.3 s"],
    ["Document question", "B1 → C", "8,551 in / 235 out\n(+34 embedding)", "$0.0096", "6.7 s"],
    ["Hard analysis (planner)", "C", "716 in / 1,008 out\n(Lite plan + Micro)", "$0.00019", "6.0 s"],
    ["Arithmetic", "B2", "0 model tokens", "$0", "< 1 ms calc"],
  ];
  s.addTable([[H("Scenario"), H("Tiers"), H("Tokens"), H("Cost"), H("Latency")], ...rows.map((r) => r.map((c) => ({ text: c, options: { color: INK } })))], {
    x: 0.6, y: 1.65, w: 7.6, colW: [2.1, 0.95, 2.45, 1.05, 1.05], fontSize: 13, fontFace: "Calibri", border: { type: "solid", color: LINE, pt: 0.75 },
    fill: { color: BG }, valign: "middle", rowH: 0.75, margin: [4, 8, 4, 8],
  });
  txt(s, "Single live runs, uncached (5 Dec 2026). Each latency includes ~2.2 s for the first embedding call in a fresh process; a warm server pays ~0.36 s.", { x: 0.6, y: 5.6, w: 7.6, h: 0.75, fontSize: 12, color: DIM });

  card(s, 8.55, 1.65, 4.15, 4.6, "latency card");
  txt(s, "Benchmark latency, 94 questions, uncached", { x: 8.8, y: 1.85, w: 3.7, h: 0.6, fontSize: 15, bold: true, color: PINK });
  const lat = [["Sonnet alone", "5.3 s median"], ["Nova Micro alone", "6.0 s median"], ["NeuroRoute", "4.0 s median"], ["  calculator", "≈ 0 s"], ["  documents (B1)", "1.8 s"], ["  hard (C)", "3.2 s"]];
  lat.forEach(([a, b], i) => {
    txt(s, a, { x: 8.8, y: 2.6 + i * 0.45, w: 2.2, h: 0.4, fontSize: 14, color: a.startsWith("  ") ? DIM : INK });
    txt(s, b, { x: 10.9, y: 2.6 + i * 0.45, w: 1.65, h: 0.4, fontSize: 14, bold: true, align: "right" });
  });
  txt(s, "Tier A p90 rises to ~26 s under load: four parallel Micro calls hit this account's Bedrock rate limit. A single tier-A query measured 3.2 s.", { x: 8.8, y: 5.4, w: 3.7, h: 1.2, fontSize: 12, color: GOLD });
}

// close ----------------------------------------------------------------------------------------------------------------
pres.addSection({ title: "Limits & links" });
{
  const s = content("Limits & links", "Honest limits · links", "What is not finished, and where to find everything");
  const lim = ["Image and audio paths are detected but not built", "Estimator is rules plus one measured signal, not a learned classifier",
    "Feedback loop has its plumbing (labelled outcomes → tier policy) but no labelled data yet", "Small test set: one question is about 2.4 accuracy points; results vary a little between runs"];
  lim.forEach((t, i) => {
    s.addShape(pres.shapes.OVAL, { x: 0.65, y: 1.92 + i * 0.75, w: 0.24, h: 0.24, fill: { color: BG }, line: { color: GOLD, width: 1.5 }, objectName: "limit " + i });
    txt(s, t, { x: 1.1, y: 1.82 + i * 0.75, w: 6.2, h: 0.6, fontSize: 15 });
  });
  card(s, 7.4, 1.75, 5.3, 3.3, "links card");
  txt(s, "Links", { x: 7.7, y: 1.95, w: 4.2, h: 0.4, fontSize: 17, bold: true, color: PINK });
  txt(s, bullets([
    "Repo: " + REPO,
    "30 s promo: promo/videos/neuroroute_promo.mp4",
    "3 min explainer: promo/videos/…explainer.mp4",
    "Run: python server.py --live",
    "Results: python eval/report.py --split test",
  ]), { x: 7.7, y: 2.45, w: 4.8, h: 2.5, fontSize: 13 });
  txt(s, "Spend computation only where it changes the answer.", { x: 0.6, y: 5.95, w: 12, h: 0.5, fontSize: 22, bold: true, color: PINK });
}

(async () => {
  const out = "NeuroRoute_SNH26_submission.pptx";
  await pres.writeFile({ fileName: out });
  await applyTheme(out, THEME);
  console.log("wrote", out);
})();
