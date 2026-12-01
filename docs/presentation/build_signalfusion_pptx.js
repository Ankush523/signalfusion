/**
 * SignalFusion review deck.
 * Run: NODE_PATH=/tmp/sf-pptx/node_modules node docs/presentation/build_signalfusion_pptx.js
 */
const path = require("path");
const PptxGenJS = require("pptxgenjs");
const { applyTheme } = require("/Users/ankush/.agents/skills/pptx/scripts/apply_theme.js");

const ROOT = "/Users/ankush/Developer/signalfusion";
const CHARTS = path.join(ROOT, "outputs/charts/final/step26-20261201");
const OUT = path.join(ROOT, "docs/presentation/signalfusion_presentation.pptx");

const THEME = {
  name: "SignalFusion",
  headFontFace: "Cambria",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "102433",
    lt1: "FFFFFF",
    dk2: "3E5563",
    lt2: "E7F0F2",
    accent1: "0F766E",
    accent2: "1B4F72",
    accent3: "B4533A",
    accent4: "C47B2B",
    accent5: "5C7380",
    accent6: "1A9A84",
    hlink: "0F766E",
    folHlink: "1B4F72",
  },
};

const HEAD = "Cambria";
const BODY = "Calibri";
const MONO = "Courier New";

const ASPECT = {
  emerging_ranking: 1681 / 803,
  tmi_overview: 1908 / 988,
  hype_gap: 1341 / 1022,
  lead_lag: 1431 / 1156,
  SF002_timeseries: 1681 / 685,
  SF015_timeseries: 1681 / 685,
  SF019_timeseries: 1681 / 685,
  benchmark_runtime: 1680 / 1027,
  benchmark_storage: 1681 / 697,
};

function shadow() {
  return { type: "outer", color: "102433", blur: 16, opacity: 0.1, offset: 4, angle: 90 };
}

function hairline(color = "D5E1E6") {
  return [
    { pt: 0, color: "FFFFFF" },
    { pt: 0, color: "FFFFFF" },
    { pt: 0.75, color },
    { pt: 0, color: "FFFFFF" },
  ];
}

function cite(slide, cue, sources, flagged) {
  const head = flagged
    ? "Provisional baseline. Source corrections and independent validation remain open.\n\n"
    : "";
  const src = sources && sources.length ? "\n\nSources\n" + sources.join("\n") : "";
  slide.addNotes(head + cue + src);
}

async function main() {
  const pres = new PptxGenJS();
  pres.defineLayout({ name: "SF_WIDE", width: 13.333, height: 7.5 });
  pres.layout = "SF_WIDE";
  pres.title = "SignalFusion";
  pres.author = "Ankush Dutta, Madeleine Pelli, Rahul Radhakrishna";
  pres.subject = "Research-led technology discovery and signal comparison";
  pres.company = "SignalFusion";
  pres.theme = { headFontFace: HEAD, bodyFontFace: BODY };

  const C = pres.SchemeColor;
  const S = pres.shapes;

  pres.defineSlideMaster({
    title: "cover",
    background: { color: THEME.colors.dk1 },
    objects: [
      {
        placeholder: {
          options: {
            name: "title",
            type: "title",
            x: 0.7,
            y: 1.85,
            w: 11.8,
            h: 1.05,
            fontFace: HEAD,
            fontSize: 60,
            bold: false,
            color: C.background1,
            margin: 0,
            valign: "middle",
          },
        },
      },
      {
        placeholder: {
          options: {
            name: "subtitle",
            type: "body",
            x: 0.7,
            y: 3.05,
            w: 10.4,
            h: 1.15,
            fontFace: BODY,
            fontSize: 24,
            color: C.background2,
            margin: 0,
            valign: "top",
          },
        },
      },
    ],
  });

  pres.defineSlideMaster({
    title: "content",
    background: { color: C.background1 },
    margin: [0.3, 0.5, 0.5, 0.55],
    slideNumber: { x: 12.15, y: 7.08, w: 0.7, h: 0.26, fontFace: BODY, fontSize: 12, color: "5C7380" },
    objects: [
      {
        text: {
          text: "SignalFusion   ·   provisional research review",
          options: {
            x: 0.55,
            y: 7.08,
            w: 9.2,
            h: 0.26,
            fontFace: BODY,
            fontSize: 12,
            color: C.accent5,
            margin: 0,
          },
        },
      },
      {
        placeholder: {
          options: {
            name: "title",
            type: "title",
            x: 0.55,
            y: 0.28,
            w: 12.2,
            h: 0.72,
            fontFace: HEAD,
            fontSize: 30,
            bold: true,
            color: C.text1,
            margin: 0,
            valign: "middle",
          },
        },
      },
      {
        placeholder: {
          options: {
            name: "subtitle",
            type: "body",
            x: 0.55,
            y: 1.05,
            w: 12.2,
            h: 0.4,
            fontFace: BODY,
            fontSize: 16,
            color: C.text2,
            margin: 0,
            valign: "top",
          },
        },
      },
    ],
  });

  pres.defineSlideMaster({
    title: "close",
    background: { color: THEME.colors.dk1 },
    objects: [
      {
        placeholder: {
          options: {
            name: "title",
            type: "title",
            x: 0.7,
            y: 0.48,
            w: 11.9,
            h: 0.85,
            fontFace: HEAD,
            fontSize: 32,
            bold: true,
            color: C.background1,
            margin: 0,
            valign: "middle",
          },
        },
      },
      {
        placeholder: {
          options: {
            name: "subtitle",
            type: "body",
            x: 0.7,
            y: 1.38,
            w: 11.4,
            h: 0.42,
            fontFace: BODY,
            fontSize: 16,
            color: C.background2,
            margin: 0,
          },
        },
      },
    ],
  });

  function contentSlide(section, title, subtitle) {
    const slide = pres.addSlide({ masterName: "content", sectionTitle: section });
    slide.addText(title, { placeholder: "title" });
    slide.addText(subtitle || " ", { placeholder: "subtitle" });
    return slide;
  }

  function round(slide, x, y, w, h, opts) {
    slide.addShape(S.ROUNDED_RECTANGLE, {
      x, y, w, h,
      fill: { color: opts.fill || C.background2 },
      rectRadius: opts.radius == null ? 0.1 : opts.radius,
      shadow: opts.shadow === false ? undefined : shadow(),
      objectName: opts.name || "Card",
    });
  }

  function text(slide, value, o) {
    slide.addText(value, Object.assign({
      fontFace: BODY,
      color: C.text1,
      margin: 0,
      isTextBox: true,
      valign: "top",
    }, o));
  }

  function imageIn(slide, file, box, alt, align) {
    const aspect = ASPECT[file];
    let w = box.w;
    let h = w / aspect;
    if (h > box.h) {
      h = box.h;
      w = h * aspect;
    }
    const x = box.x + (box.w - w) / 2;
    const y = align === "top" ? box.y : box.y + (box.h - h) / 2;
    slide.addImage({
      path: path.join(CHARTS, file + ".png"),
      x, y, w, h,
      altText: alt,
      objectName: file,
    });
  }

  // ---------------------------------------------------------------------------
  pres.addSection({ title: "Open" });

  {
    const slide = pres.addSlide({ masterName: "cover", sectionTitle: "Open" });
    slide.addShape(S.OVAL, {
      x: 0.72, y: 1.22, w: 0.16, h: 0.16,
      fill: { color: C.accent1 },
      objectName: "Signal mark",
    });
    text(slide, "Research review  ·  1 December 2026", {
      x: 1.02, y: 1.14, w: 8, h: 0.32,
      fontSize: 14, color: C.accent6, valign: "middle",
    });
    slide.addText("SignalFusion", { placeholder: "title" });
    slide.addText("Research-led technology discovery and signal comparison", { placeholder: "subtitle" });

    const people = [
      ["Ankush Dutta", "Developer signals, scoring, Spark"],
      ["Madeleine Pelli", "OpenAlex discovery and research"],
      ["Rahul Radhakrishna", "Media signals and aliases"],
    ];
    people.forEach((p, i) => {
      const x = 0.7 + i * 3.7;
      text(slide, p[0], { x, y: 4.55, w: 3.4, h: 0.36, fontSize: 18, fontFace: HEAD, color: C.background1 });
      text(slide, p[1], { x, y: 4.95, w: 3.4, h: 0.4, fontSize: 14, color: C.background2 });
    });
    text(slide, "November 2024 – October 2026", {
      x: 0.7, y: 6.45, w: 6, h: 0.34,
      fontSize: 16, color: C.accent6,
    });
    text(slide, "11 technologies  ·  24 months  ·  frozen baseline", {
      x: 6.4, y: 6.45, w: 6.2, h: 0.34,
      fontSize: 16, color: C.background2, align: "right",
    });
    cite(slide,
      "Introduce the question: how do research, public developer activity and media attention compare for technologies selected from growing research topics? Explain that the team is reviewing a frozen baseline with known source findings.",
      ["PROJECT_CONTEXT.md §§1, 21, 22"]);
  }

  {
    const slide = contentSlide("Open",
      "Activity and recent momentum give different answers",
      "October 2026 baseline, 11 technologies, one frozen calibration");
    const cards = [
      {
        x: 0.55, kicker: "Only positive eligible mover", value: "61.74",
        name: "Access control systems", delta: "+12.07",
        deltaColor: C.accent1,
        body: "Three-month TMI change. The only positive value among six technologies with TMI at or above 30.",
      },
      {
        x: 6.95, kicker: "High level, not acceleration", value: "99.01",
        name: "Multi-agent systems", delta: "−0.99",
        deltaColor: C.accent3,
        body: "Three-month TMI change. The index is near the ceiling, and the recent move is still slightly down.",
      },
    ];
    cards.forEach((card) => {
      round(slide, card.x, 1.7, 5.85, 4.85, { name: card.name + " card" });
      text(slide, card.kicker, {
        x: card.x + 0.35, y: 1.95, w: 5.15, h: 0.32,
        fontSize: 14, color: C.accent1,
      });
      text(slide, card.value, {
        x: card.x + 0.35, y: 2.35, w: 5.15, h: 1.05,
        fontFace: HEAD, fontSize: 60, color: C.text1,
      });
      text(slide, card.name, {
        x: card.x + 0.35, y: 3.45, w: 5.15, h: 0.4,
        fontFace: HEAD, fontSize: 22, color: C.text1,
      });
      text(slide, card.delta, {
        x: card.x + 0.35, y: 4.05, w: 5.15, h: 0.55,
        fontFace: HEAD, fontSize: 28, color: card.deltaColor,
      });
      text(slide, card.body, {
        x: card.x + 0.35, y: 4.75, w: 5.15, h: 1.4,
        fontSize: 16, color: C.text2,
      });
    });
    cite(slide,
      "Ask the audience to distinguish a high level from recent acceleration. Both findings use the same frozen global calibration.",
      ["outputs/tables/analytics/momentum-20261201-v2/emerging_ranking.csv"],
      true);
  }

  // ---------------------------------------------------------------------------
  pres.addSection({ title: "Method" });

  {
    const slide = contentSlide("Method",
      "The question starts with research discovery",
      "Compare monthly signals after narrowing the research candidates");
    text(slide, "Which growing research topics also show public developer activity and media attention?", {
      x: 0.55, y: 1.65, w: 12.2, h: 1.15,
      fontFace: HEAD, fontSize: 28, color: C.text1,
    });
    const cols = [
      ["Unit of analysis", "One technology per calendar month.\n11 technologies, 24 months.\nPublications, PushEvents, and unique article URLs."],
      ["What this is not", "Not customers, deployments, commercial value, or scientific truth.\nA negative Hype Gap is not an investment signal."],
    ];
    cols.forEach((col, i) => {
      const x = 0.55 + i * 6.4;
      round(slide, x, 3.15, 6.1, 2.7, { name: col[0] });
      text(slide, col[0], {
        x: x + 0.35, y: 3.35, w: 5.4, h: 0.42,
        fontFace: HEAD, fontSize: 22, color: C.text1,
      });
      text(slide, col[1], {
        x: x + 0.35, y: 3.9, w: 5.4, h: 1.7,
        fontSize: 18, color: C.text2,
      });
    });
    cite(slide,
      "Technology selection uses the full discovery window. Do not present this as a historical real-time investment screen. The project compares publications, PushEvents and unique normalized article URLs.",
      ["PROJECT_CONTEXT.md §§1–3", "config/project.yml"]);
  }

  {
    const slide = contentSlide("Method",
      "Production transforms connect the source layers",
      "Python and PySpark keep acquisition, matching and scoring separate");
    const stages = [
      ["01", "Bronze", "OpenAlex snapshots\nGH Archive events\nGDELT raw exports"],
      ["02", "Silver", "Canonical technology matches\nSource IDs and exclusions\nCoverage evidence"],
      ["03", "Gold", "Monthly features in Parquet\nR, D, M and TMI\nRankings and lag summaries"],
    ];
    stages.forEach((st, i) => {
      const x = 0.55 + i * 4.2;
      round(slide, x, 1.7, 3.95, 2.95, { name: st[1] });
      slide.addShape(S.OVAL, {
        x: x + 0.32, y: 1.98, w: 0.52, h: 0.52,
        fill: { color: C.accent1 },
        objectName: st[0] + " mark",
      });
      text(slide, st[0], {
        x: x + 0.32, y: 1.98, w: 0.52, h: 0.52,
        fontFace: HEAD, fontSize: 13, color: C.background1, align: "center", valign: "middle",
      });
      text(slide, st[1], {
        x: x + 0.32, y: 2.68, w: 3.3, h: 0.48,
        fontFace: HEAD, fontSize: 26, color: C.text1,
      });
      text(slide, st[2], {
        x: x + 0.32, y: 3.3, w: 3.3, h: 1.5,
        fontSize: 16, color: C.text2,
      });
    });
    text(slide, "SentenceTransformers and Chroma suggest aliases. Reviewed rules determine the matches. Notebooks stay exploratory.", {
      x: 0.55, y: 5.0, w: 12.2, h: 0.85,
      fontSize: 18, color: C.text1,
    });
    cite(slide,
      "Explain where raw provenance is retained and why the Gold table stays at one row per technology-month. Notebooks remain exploratory. No streaming or orchestration system is required.",
      ["docs/steps_1_12.md", "docs/steps_15_22.md"]);
  }

  {
    const slide = contentSlide("Method",
      "The shortlist stays inside the corrected Top 50",
      "Eight quarterly primary-topic snapshots, reproducible locally");
    const steps = [
      ["4,516", "Metadata topics", "Including zero-count groups"],
      ["3,406", "Pass the filters", "Volume and positive growth"],
      ["Top 50", "Global rank", "Ties broken by topic ID"],
      ["11", "Selected", "All inside that Top 50"],
    ];
    steps.forEach((st, i) => {
      const x = 0.55 + i * 3.2;
      const last = i === 3;
      round(slide, x, 1.68, 3.02, 2.55, {
        name: st[1],
        fill: last ? C.accent1 : C.background2,
      });
      text(slide, st[0], {
        x: x + 0.22, y: 1.84, w: 2.58, h: 0.85,
        fontFace: HEAD, fontSize: 32, color: last ? C.background1 : C.text1,
      });
      text(slide, st[1], {
        x: x + 0.22, y: 2.72, w: 2.58, h: 0.4,
        fontFace: HEAD, fontSize: 16, color: last ? C.background1 : C.text1,
      });
      text(slide, st[2], {
        x: x + 0.22, y: 3.16, w: 2.58, h: 0.7,
        fontSize: 14, color: last ? C.background2 : C.text2,
      });
    });
    const filters = [
      ["Year 1", "At least 50"],
      ["Year 2", "At least 100"],
      ["Annual growth", "Must be positive"],
      ["Quarters", "3 positive comparisons"],
    ];
    filters.forEach((f, i) => {
      const x = 0.55 + i * 3.2;
      round(slide, x, 4.5, 3.02, 1.35, { name: f[0] + " filter", shadow: false });
      text(slide, f[0], {
        x: x + 0.22, y: 4.66, w: 2.58, h: 0.34,
        fontSize: 13, color: C.accent1,
      });
      text(slide, f[1], {
        x: x + 0.22, y: 5.02, w: 2.58, h: 0.55,
        fontFace: HEAD, fontSize: 18, color: C.text1,
      });
    });
    text(slide, "Every candidate has a recorded disposition. These snapshots are local inputs, not a fresh global API census.", {
      x: 0.55, y: 6.05, w: 12.2, h: 0.55,
      fontSize: 15, color: C.text2,
    });
    cite(slide,
      "State filters: Year 1 at least 50, Year 2 at least 100, positive annual growth, at least three positive corresponding-quarter comparisons. Ranking is annual growth descending, then topic ID. Frozen contributor snapshots support local reproduction, not a new global refresh.",
      ["docs/steps_1_12.md", "outputs/tables/discovery/exact-20261124/top50_review.csv"]);
  }

  {
    const slide = contentSlide("Method",
      "The dictionary fixes cross-source identity",
      "Version 1.0.0 keeps source-specific aliases and context rules");
    const cols = [
      ["Alias discovery", "Pinned all-MiniLM-L6-v2.\nPersistent Chroma index.\n631 proposals, each with a disposition."],
      ["Matching rules", "226 source-scoped rows.\nSix explicit ambiguous-acronym rejections.\nUnmatched and ambiguous records stay in the audit log."],
    ];
    cols.forEach((col, i) => {
      const x = 0.55 + i * 6.4;
      round(slide, x, 1.7, 6.1, 2.85, { name: col[0] });
      text(slide, col[0], {
        x: x + 0.35, y: 1.95, w: 5.4, h: 0.5,
        fontFace: HEAD, fontSize: 24, color: C.text1,
      });
      text(slide, col[1], {
        x: x + 0.35, y: 2.6, w: 5.4, h: 1.65,
        fontSize: 18, color: C.text2,
      });
    });
    round(slide, 0.55, 4.8, 12.2, 1.35, { name: "Rule boundary", shadow: false });
    text(slide, "Vector distance proposes terminology. It never sets a count or a score. Assistant review is not independent human validation.", {
      x: 0.85, y: 5.05, w: 11.6, h: 0.9,
      fontSize: 18, color: C.text1, valign: "middle",
    });
    cite(slide,
      "Vector distance proposes terminology but never sets counts or scores. Assistant review is not independent human validation. Source identifiers are preserved.",
      ["docs/steps_1_12.md", "config/dictionary_lock.json"]);
  }

  {
    const slide = contentSlide("Method",
      "Global bounds put the signals on a common scale",
      "Logarithm, exact P5 and P95, then clip to 0–100");
    round(slide, 0.55, 1.62, 12.2, 1.55, { name: "Formula", shadow: false });
    text(slide, "x_log  =  log(1 + x)", {
      x: 0.85, y: 1.75, w: 11.6, h: 0.48,
      fontFace: HEAD, fontSize: 22, color: C.text1,
    });
    text(slide, "score  =  clip( 100 × (x_log − P5) / (P95 − P5) ,  0, 100 )", {
      x: 0.85, y: 2.28, w: 11.6, h: 0.55,
      fontFace: HEAD, fontSize: 22, color: C.accent1,
    });

    const parts = [
      ["R", "Publications", "Normalized publication count"],
      ["D", "PushEvents", "Normalized public push activity"],
      ["M", "Article URLs", "Normalized unique news URLs"],
    ];
    parts.forEach((p, i) => {
      const x = 0.55 + i * 2.85;
      round(slide, x, 3.4, 2.7, 1.7, { name: p[0], shadow: false });
      text(slide, p[0], {
        x: x + 0.18, y: 3.52, w: 2.35, h: 0.48,
        fontFace: HEAD, fontSize: 26, color: C.accent1,
      });
      text(slide, p[1], {
        x: x + 0.18, y: 4.02, w: 2.35, h: 0.32,
        fontSize: 14, color: C.text1,
      });
      text(slide, p[2], {
        x: x + 0.18, y: 4.36, w: 2.35, h: 0.55,
        fontSize: 13, color: C.text2,
      });
    });

    round(slide, 9.1, 3.4, 3.65, 1.7, { name: "Composites", shadow: false, fill: C.accent1 });
    text(slide, "TMI  =  (R + D + M) / 3\n3M change  =  TMI(t) − TMI(t−3)\nHype Gap  =  M − (R + D) / 2", {
      x: 9.28, y: 3.52, w: 3.3, h: 1.45,
      fontSize: 13, color: C.background1,
    });

    const header = ["Component", "Primary count", "P5 log", "P95 log", "Known rows"].map((h) => ({
      text: h,
      options: { fill: { color: "E7F0F2" }, color: "0F766E", bold: true, fontFace: BODY, fontSize: 12, border: hairline("0F766E"), margin: [5, 8, 5, 8], align: "left" },
    }));
    const raw = [
      ["R", "publication_count", "0.000000", "4.324692", "264"],
      ["D", "push_events", "0.000000", "5.472060", "253"],
      ["M", "unique_articles", "0.000000", "3.736465", "242"],
    ];
    const rows = [header, ...raw.map((r) => r.map((cell) => ({
      text: cell,
      options: { fill: { color: "FFFFFF" }, color: "102433", fontFace: BODY, fontSize: 13, border: hairline(), margin: [4, 8, 4, 8] },
    })))];
    slide.addTable(rows, {
      x: 0.55, y: 5.28, w: 12.2, h: 1.45,
      colW: [2.1, 3.3, 2.2, 2.4, 2.2],
      fontFace: BODY,
      objectName: "Normalization bounds",
    });
    cite(slide,
      "Equal weights are the project convention, not learned causal weights. A score of 100 can conceal further raw growth. Percentile bounds are global per metric across the selected technologies and the full reference period, using exact continuous linear percentiles over non-NULL counts. Calibration is retrospective, not leakage-free forecasting.",
      ["outputs/tables/analytics/momentum-20261201-v2/normalization_bounds.json", "PROJECT_CONTEXT.md frozen formulas"]);
  }

  {
    const slide = contentSlide("Method",
      "Unknown source coverage remains missing",
      "June 2025 developer hours and June–July 2025 media coverage");
    const stats = [
      ["264", "Technology-month rows", "The grid keeps every selected month."],
      ["242", "Known TMI values", "A missing component removes TMI."],
      ["187", "Defined 3-month changes", "77 changes stay undefined."],
    ];
    stats.forEach((st, i) => {
      const x = 0.55 + i * 4.2;
      round(slide, x, 1.7, 3.95, 3.15, { name: st[1] });
      text(slide, st[0], {
        x: x + 0.3, y: 1.95, w: 3.35, h: 0.95,
        fontFace: HEAD, fontSize: 48, color: C.accent1,
      });
      text(slide, st[1], {
        x: x + 0.3, y: 3.05, w: 3.35, h: 0.7,
        fontFace: HEAD, fontSize: 18, color: C.text1,
      });
      text(slide, st[2], {
        x: x + 0.3, y: 3.8, w: 3.35, h: 0.7,
        fontSize: 15, color: C.text2,
      });
    });
    round(slide, 0.55, 5.1, 12.2, 1.55, { name: "Null rule", fill: C.accent1 });
    text(slide, "Missing primary counts stay NULL.", {
      x: 0.9, y: 5.28, w: 11.5, h: 0.45,
      fontFace: HEAD, fontSize: 22, color: C.background1,
    });
    text(slide, "They are never replaced with zero. Observed lower bounds are kept separately. Optional December fork gaps do not invalidate primary PushEvents.", {
      x: 0.9, y: 5.78, w: 11.5, h: 0.65,
      fontSize: 16, color: C.background2,
    });
    cite(slide,
      "The 77 undefined changes include startup months and dependencies on source gaps. June 2025 developer coverage lacks two hours. June and July 2025 media coverage is incomplete. Optional December fork counts remain NULL because three records are unattributable, while PushEvents remain usable.",
      ["docs/steps_15_22.md", "outputs/tables/analytics/momentum-20261201-v2/technology_scores.csv"]);
  }

  // ---------------------------------------------------------------------------
  pres.addSection({ title: "Results" });

  {
    const slide = contentSlide("Results",
      "Only access control has positive eligible momentum",
      "Latest TMI ≥ 30, sorted by three-month change. Negative movers stay eligible.");
    imageIn(slide, "emerging_ranking", { x: 0.35, y: 1.55, w: 8.7, h: 5.2 },
      "Horizontal bar chart of October 2026 three-month TMI change. Access control systems is +12.07. The other five eligible technologies are negative, down to −21.41.");
    round(slide, 9.15, 1.7, 3.65, 4.95, { name: "Ranking reading" });
    text(slide, "How to read it", {
      x: 9.4, y: 1.9, w: 3.2, h: 0.35,
      fontFace: HEAD, fontSize: 16, color: C.text1,
    });
    text(slide, "+12.07", {
      x: 9.4, y: 2.35, w: 3.2, h: 0.55,
      fontFace: HEAD, fontSize: 28, color: C.accent1,
    });
    text(slide, "Access control, July to October. Media +9.80, research +2.26, developer activity 0.", {
      x: 9.4, y: 2.95, w: 3.2, h: 1.25,
      fontSize: 14, color: C.text2,
    });
    text(slide, "Not a ranking by the level of TMI. Five technologies sit below 30 and do not enter.", {
      x: 9.4, y: 4.35, w: 3.2, h: 1.15,
      fontSize: 14, color: C.text2,
    });
    text(slide, "Multi-agent systems is near 99 and still falls 0.99.", {
      x: 9.4, y: 5.55, w: 3.2, h: 0.85,
      fontSize: 14, color: C.text1,
    });
    cite(slide,
      "Negative movers remain eligible under the frozen ranking. The rank is not a list of all positive growth technologies or a ranking by current TMI. Access control’s increase is media 9.80, research 2.26, developer zero. Multi-agent systems remains near saturation; its raw publication increase does not raise an already clipped R score.",
      ["outputs/tables/analytics/momentum-20261201-v2/emerging_ranking.csv"],
      true);
  }

  {
    const slide = contentSlide("Results",
      "The full cohort shows different activity trajectories",
      "Global calibration. Gray cells are missing TMI, not zeros.");
    imageIn(slide, "tmi_overview", { x: 0.4, y: 1.55, w: 12.5, h: 5.25 },
      "Heatmap of monthly TMI for 11 technologies from November 2024 to October 2026. Multi-agent systems stays near 100. A gray band marks missing months around June 2025.");
    cite(slide,
      "Gray cells represent missing composite scores. Saturation and different repository coverage limit cross-technology interpretation. The full technology-month grid is retained.",
      ["outputs/tables/analytics/momentum-20261201-v2/technology_scores.csv"],
      true);
  }

  {
    const slide = contentSlide("Results",
      "Hype Gap describes a relative score balance",
      "October 2026. Above the diagonal, media exceeds technical activity.");
    imageIn(slide, "hype_gap", { x: 0.3, y: 1.52, w: 6.7, h: 5.3 },
      "Scatter of October 2026 media score against technical activity. SF015 and SF002 sit above the diagonal. Most technologies sit on the axis of zero media.");
    const gaps = [
      ["SF015", "Access control", "+16.11", true],
      ["SF002", "Multi-agent systems", "+0.57", true],
      ["SF018", "Scientific workflows", "−11.57", false],
      ["SF019", "Math retrieval", "−20.68", false],
      ["SF013", "Quasicrystals", "−31.45", false],
      ["SF017", "Safety assurance", "−37.76", false],
      ["SF014", "AI planning", "−41.33", false],
      ["SF016", "Cognitive computing", "−43.04", false],
      ["SF001", "Cellular automata", "−43.21", false],
      ["SF004", "Evolutionary algorithms", "−55.81", false],
      ["SF003", "Constraint programming", "−62.73", false],
    ];
    const head = ["ID", "Technology", "Gap"].map((h) => ({
      text: h,
      options: { fill: { color: "E7F0F2" }, color: "0F766E", bold: true, fontFace: BODY, fontSize: 11, border: hairline("0F766E"), margin: [3, 6, 3, 6] },
    }));
    const body = gaps.map((g) => {
      const fill = g[3] ? "DCEEEA" : "FFFFFF";
      const color = g[3] ? "0F766E" : "102433";
      return g.slice(0, 3).map((cell, idx) => ({
        text: cell,
        options: {
          fill: { color: fill },
          color: idx === 2 ? color : "102433",
          bold: idx === 2,
          fontFace: BODY,
          fontSize: 11,
          align: idx === 2 ? "right" : "left",
          border: hairline(),
          margin: [2, 6, 2, 6],
        },
      }));
    });
    slide.addTable([head, ...body], {
      x: 7.15, y: 1.58, w: 5.65, h: 5.15,
      colW: [0.85, 3.35, 1.45],
      objectName: "Hype gap key",
      fontFace: BODY,
    });
    cite(slide,
      "The diagonal marks equal media and technical activity. Positive Hype Gap does not establish irrational attention, and negative values do not establish undervaluation. Low M can reflect matching and source limitations. Position describes a normalized balance only.",
      ["outputs/charts/final/step26-20261201/hype_gap.csv"],
      true);
  }

  {
    const slide = contentSlide("Results",
      "Lag maxima vary across technologies and pairs",
      "Signed Pearson r, lags 0–12, at least eight complete pairs");
    imageIn(slide, "lead_lag", { x: 0.25, y: 1.52, w: 7.55, h: 5.3 },
      "Heatmap of exploratory lag maxima for research to developer, research to media, and developer to media. Peaks differ by technology. Some media cells are undefined.");
    const points = [
      ["No single sequence", "The selected peak changes with the technology and the pair. A positive lag compares the first signal now with the second later."],
      ["One clear exception", "Scientific workflows: research to media peaks at 3 months, r = 0.72. Research to developer has no positive association."],
      ["Undefined is real", "Constant-zero media makes both media lags undefined for cognitive computing and mathematical information retrieval."],
    ];
    points.forEach((p, i) => {
      const y = 1.62 + i * 1.7;
      text(slide, p[0], {
        x: 8.0, y, w: 4.8, h: 0.36,
        fontFace: HEAD, fontSize: 16, color: C.text1,
      });
      text(slide, p[1], {
        x: 8.0, y: y + 0.38, w: 4.8, h: 1.15,
        fontSize: 14, color: C.text2,
      });
    });
    cite(slide,
      "Negative maxima mean no positive association. Constant media produces undefined peaks. Ties favor the smallest lag. Search-boundary peaks, multiple comparisons, small samples, trends and autocorrelation make these descriptive rather than causal. There is no significance claim. Full-window cohort selection and calibration make this retrospective analysis, not leakage-free forecasting.",
      ["outputs/tables/analytics/momentum-20261201-v2/lead_lag_summary.csv"],
      true);
  }

  // ---------------------------------------------------------------------------
  pres.addSection({ title: "Case studies" });

  function caseChart(section, title, subtitle, file, alt, facts, cue, sources) {
    const slide = contentSlide(section, title, subtitle);
    imageIn(slide, file, { x: 0.3, y: 1.62, w: 8.35, h: 5.05 }, alt);
    facts.forEach((f, i) => {
      const y = 1.62 + i * 1.28;
      round(slide, 8.8, y, 4.0, 1.16, { name: f[0], shadow: false });
      text(slide, f[0], {
        x: 9.0, y: y + 0.1, w: 3.65, h: 0.28,
        fontSize: 12, color: C.accent1,
      });
      text(slide, f[1], {
        x: 9.0, y: y + 0.4, w: 3.65, h: 0.58,
        fontFace: HEAD, fontSize: 18, color: C.text1,
      });
    });
    cite(slide, cue, sources, true);
  }

  caseChart("Case studies",
    "Multi-agent systems stays near the index ceiling",
    "Raw publications rise while developer and media counts fall",
    "SF002_timeseries",
    "Time series of R, D, M and TMI for multi-agent systems. Scores sit near 100 for most of 2026, with a gray coverage gap in mid-2025.",
    [
      ["Publications", "97  →  180"],
      ["PushEvents", "451  →  208"],
      ["Article URLs", "74  →  40"],
      ["Research score", "Stays clipped at 100"],
    ],
    "July to October: publications 97 to 180, PushEvents 451 to 208, article URLs 74 to 40. R stays clipped at 100, so the publication increase does not raise TMI. October TMI is 99.01 and the three-month change is −0.99. The tested exclusions leave this case unchanged. Source examples establish topic relevance, not causality.",
    [
      "outputs/case_studies/step24-20261201/SF002_monthly_evidence.csv",
      "outputs/case_studies/step24-20261201/lag_sensitivity.csv",
      "outputs/case_studies/step24-20261201/sensitivity_monthly.csv",
      "https://openalex.org/W7166539655",
      "https://github.com/microsoft/autogen",
      "https://www.floydct.com/online_features/press_releases/cognizant-leads-enterprises-into-next-generation-of-ai-adoption-with-neuro-ai-multi-agent-accelerator/article_d5872a87-780b-5461-a426-611cfe5c5a04.html",
    ]);

  {
    const slide = contentSlide("Case studies",
      "One old article changes the evolutionary media lag",
      "The research-to-media peak shifts from eight months to ten");
    const header = ["Measure", "Baseline", "Five exclusions", "Also drop 2021 article"].map((h) => ({
      text: h,
      options: { fill: { color: "E7F0F2" }, color: "0F766E", bold: true, fontFace: BODY, fontSize: 14, border: hairline("0F766E"), margin: [8, 10, 8, 10] },
    }));
    const data = [
      ["Research / media lag", "8 months", "8 months", "10 months"],
      ["Pearson r", "0.548", "0.548", "0.449"],
      ["October TMI", "37.21", "37.21", "37.21"],
      ["3-month TMI change", "−13.08", "−13.08", "−13.08"],
    ];
    const rows = [header, ...data.map((r) => r.map((cell, idx) => ({
      text: cell,
      options: {
        fill: { color: idx === 3 && (r[0].startsWith("Research") || r[0].startsWith("Pearson")) ? "F4E4DE" : "FFFFFF" },
        color: "102433",
        bold: idx === 0 || idx === 3,
        fontFace: BODY,
        fontSize: 16,
        border: hairline(),
        margin: [8, 10, 8, 10],
      },
    })))];
    slide.addTable(rows, {
      x: 0.55, y: 1.7, w: 12.2, h: 3.5,
      colW: [3.3, 2.7, 3.0, 3.2],
      objectName: "Evolutionary lag sensitivity",
      fontFace: BODY,
    });
    round(slide, 0.55, 5.45, 12.2, 1.25, { name: "Dating note", shadow: false });
    text(slide, "The publisher dates the tutorial to 2021. GDELT assigns its detection to September 2026. October TMI and the three-month change do not move.", {
      x: 0.85, y: 5.65, w: 11.6, h: 0.9,
      fontSize: 18, color: C.text1, valign: "middle",
    });
    cite(slide,
      "Excluding the publisher-confirmed 2021 tutorial moves the R-to-M peak from eight to ten months. October TMI and its three-month change stay unchanged. Source examples establish topic relevance, not causality.",
      [
        "outputs/case_studies/step24-20261201/SF004_monthly_evidence.csv",
        "outputs/case_studies/step24-20261201/lag_sensitivity.csv",
        "outputs/case_studies/step24-20261201/sensitivity_monthly.csv",
        "https://openalex.org/W4408806422",
        "https://github.com/jenetics/jenetics",
        "https://venturebeat.com/ai/how-sakana-ais-new-evolutionary-algorithm-builds-powerful-ai-models-without-expensive-retraining/",
      ],
      true);
  }

  caseChart("Case studies",
    "Access control momentum is mainly media-led",
    "Media contributes 9.80 of the 12.07-point TMI increase",
    "SF015_timeseries",
    "Time series for access control systems. Research stays high. Media rises into October 2026 while developer activity stays low.",
    [
      ["Publications", "40  →  54"],
      ["Article matches", "4  →  14"],
      ["PushEvents", "Stay at 2"],
      ["What D cannot see", "Private deployment"],
    ],
    "July to October publications rise from 40 to 54 and article matches from four to 14. PushEvents stay at two. Four public repositories cannot measure private enterprise deployment. October TMI is 61.74. Source examples establish topic relevance, not causality.",
    [
      "outputs/case_studies/step24-20261201/SF015_monthly_evidence.csv",
      "outputs/case_studies/step24-20261201/lag_sensitivity.csv",
      "outputs/case_studies/step24-20261201/sensitivity_monthly.csv",
      "https://openalex.org/W7128959189",
      "https://github.com/apache/casbin",
      "https://www.infoworld.com/article/4122386/descope-introduces-agentic-identity-hub-2-0-for-managing-ai-agents.html",
    ]);

  {
    const slide = contentSlide("Case studies",
      "Workflow systems still decline after exclusions",
      "The July comparator changes. October TMI stays fixed.");
    const header = ["Measure", "Baseline", "Five reviewed exclusions"].map((h) => ({
      text: h,
      options: { fill: { color: "E7F0F2" }, color: "0F766E", bold: true, fontFace: BODY, fontSize: 15, border: hairline("0F766E"), margin: [8, 12, 8, 12] },
    }));
    const data = [
      ["July TMI", "58.53", "56.54"],
      ["October TMI", "37.11", "37.11"],
      ["3-month TMI change", "−21.41", "−19.42"],
      ["Research / media lag", "3 months", "3 months"],
    ];
    const rows = [header, ...data.map((r) => r.map((cell, idx) => ({
      text: cell,
      options: {
        fill: { color: idx === 2 && (r[0].startsWith("July") || r[0].startsWith("3-month")) ? "F4E4DE" : "FFFFFF" },
        color: "102433",
        bold: idx === 0 || idx === 2,
        fontFace: BODY,
        fontSize: 18,
        border: hairline(),
        margin: [10, 12, 10, 12],
      },
    })))];
    slide.addTable(rows, {
      x: 0.55, y: 1.7, w: 12.2, h: 3.55,
      colW: [4.2, 4.0, 4.0],
      objectName: "Workflow sensitivity",
      fontFace: BODY,
    });
    round(slide, 0.55, 5.5, 12.2, 1.2, { name: "Direction note", shadow: false });
    text(slide, "Two confirmed workflow media errors move the earlier month. The recent direction stays negative. Research to developer still has no positive association.", {
      x: 0.85, y: 5.68, w: 11.6, h: 0.85,
      fontSize: 18, color: C.text1, valign: "middle",
    });
    cite(slide,
      "Removing two incorrect workflow media matches changes recent TMI movement from −21.41 to −19.42. R-to-M still peaks at three months, but R-to-D has no positive association. Source examples establish topic relevance, not causality.",
      [
        "outputs/case_studies/step24-20261201/SF018_monthly_evidence.csv",
        "outputs/case_studies/step24-20261201/lag_sensitivity.csv",
        "outputs/case_studies/step24-20261201/sensitivity_monthly.csv",
        "https://openalex.org/W7202024966",
        "https://github.com/broadinstitute/cromwell",
        "https://campustechnology.com/articles/2026/07/01/anthropic-nvidia-move-ai-agents-deeper-into-scientific-workflows.aspx",
      ],
      true);
  }

  caseChart("Case studies",
    "Sparse coverage limits the math retrieval case",
    "Zero matched media makes both media correlations undefined",
    "SF019_timeseries",
    "Time series for mathematical information retrieval. Media is flat at zero. Research and TMI stay low, with a small rise in October 2026.",
    [
      ["Publications in window", "13"],
      ["October TMI", "13.79"],
      ["3-month change", "+5.34"],
      ["Ranking line", "Below TMI 30"],
    ],
    "Only 13 publications match across the window. One October paper versus zero in July drives the positive 5.34-point change. TMI 13.79 stays below the ranking threshold. MathSearch also includes Gerrit mirror activity. Source examples establish topic relevance, not causality.",
    [
      "outputs/case_studies/step24-20261201/SF019_monthly_evidence.csv",
      "outputs/case_studies/step24-20261201/lag_sensitivity.csv",
      "outputs/case_studies/step24-20261201/sensitivity_monthly.csv",
      "https://openalex.org/W7155056609",
      "https://github.com/wikimedia/mediawiki-extensions-MathSearch",
    ]);

  // ---------------------------------------------------------------------------
  pres.addSection({ title: "Review" });

  {
    const slide = contentSlide("Review",
      "Source review found errors that need correction",
      "Assistant checks are technology-stratified and unweighted");
    const header = ["Counted sample", "Correct", "Incorrect", "Unclear", "Decided precision", "Of the sample"].map((h) => ({
      text: h,
      options: { fill: { color: "E7F0F2" }, color: "0F766E", bold: true, fontFace: BODY, fontSize: 13, border: hairline("0F766E"), margin: [8, 8, 8, 8], align: "center" },
    }));
    header[0].options.align = "left";
    const data = [
      ["Research", "52", "0", "3", "52 / 52", "52 / 55"],
      ["Repositories", "47", "0", "0", "47 / 47", "47 / 47"],
      ["Media", "32", "5", "4", "32 / 37", "32 / 41"],
    ];
    const rows = [header, ...data.map((r, ri) => r.map((cell, idx) => ({
      text: cell,
      options: {
        fill: { color: ri === 2 ? "F4E4DE" : "FFFFFF" },
        color: ri === 2 && idx === 2 ? "B4533A" : "102433",
        bold: idx === 0 || ri === 2,
        fontFace: BODY,
        fontSize: 16,
        align: idx === 0 ? "left" : "center",
        border: hairline(),
        margin: [10, 8, 10, 8],
      },
    })))];
    slide.addTable(rows, {
      x: 0.55, y: 1.65, w: 12.2, h: 2.7,
      colW: [2.5, 1.7, 1.8, 1.6, 2.4, 2.2],
      objectName: "Validation sample",
      fontFace: BODY,
    });
    const notes = [
      ["13 of 55", "Excluded research records look relevant. That spot check is a correction lead, not a recall estimate."],
      ["Open", "Independent team review has not closed. The active baseline still contains the identified errors."],
    ];
    notes.forEach((n, i) => {
      const x = 0.55 + i * 6.4;
      round(slide, x, 4.6, 6.1, 2.05, { name: n[0] });
      text(slide, n[0], {
        x: x + 0.3, y: 4.78, w: 5.5, h: 0.45,
        fontFace: HEAD, fontSize: 22, color: i === 0 ? C.accent3 : C.text1,
      });
      text(slide, n[1], {
        x: x + 0.3, y: 5.35, w: 5.5, h: 1.05,
        fontSize: 16, color: C.text2,
      });
    });
    cite(slide,
      "Decided-sample precision is research 52/52, repositories 47/47, media 32/37. Confirmed-correct fractions across all sampled counted matches are research 52/55 (94.5%) and media 32/41 (78.0%). A separate excluded-research spot check has 13 relevant misses among 55 records, with 14 unclear. These checks do not estimate population accuracy or recall. Independent team review remains open. The current baseline retains identified errors.",
      ["outputs/tables/validation/step23-20261201/REPORT.md"],
      true);
  }

  {
    const slide = contentSlide("Review",
      "The benchmark uses actual source records",
      "Identical projected records in each layout. No replicated rows.");
    const nums = [
      ["197,569", "One source hour", "November 2024"],
      ["545,401", "Three source hours", "Nov 2024, April 2025, August 2025"],
    ];
    nums.forEach((n, i) => {
      const x = 0.55 + i * 6.4;
      round(slide, x, 1.65, 6.1, 2.35, { name: n[1] });
      text(slide, n[0], {
        x: x + 0.3, y: 1.8, w: 5.5, h: 0.8,
        fontFace: HEAD, fontSize: 36, color: C.accent1,
      });
      text(slide, n[1], {
        x: x + 0.3, y: 2.65, w: 5.5, h: 0.38,
        fontFace: HEAD, fontSize: 18, color: C.text1,
      });
      text(slide, n[2], {
        x: x + 0.3, y: 3.1, w: 5.5, h: 0.4,
        fontSize: 15, color: C.text2,
      });
    });
    const facts = [
      ["Layouts", "Uncompressed CSV, Snappy Parquet, and Parquet partitioned by month."],
      ["Queries", "Full aggregation, and a selective month. One warmup, then three trials in shuffled order."],
      ["Scope", "Eight common fields. local[2], four shuffle partitions. Not a cold cache or a cluster."],
    ];
    facts.forEach((f, i) => {
      const x = 0.55 + i * 4.2;
      text(slide, f[0], {
        x, y: 4.25, w: 3.95, h: 0.34,
        fontFace: HEAD, fontSize: 16, color: C.accent1,
      });
      text(slide, f[1], {
        x, y: 4.64, w: 3.95, h: 1.15,
        fontSize: 15, color: C.text2,
      });
    });
    round(slide, 0.55, 6.02, 12.2, 0.72, { name: "Benchmark limit", shadow: false });
    text(slide, "Three raw gzip inputs total 247.45 MiB. Write times are single observations, and the filesystem cache was not flushed.", {
      x: 0.8, y: 6.12, w: 11.7, h: 0.52,
      fontSize: 15, color: C.text1, valign: "middle",
    });
    cite(slide,
      "The benchmark projects eight common fields from original GH Archive JSON without replication. It measures local[2] with four shuffle partitions and adaptive execution disabled. Dataset reads and query planning occur inside the timed interval. The OS filesystem cache is not flushed. Conversion and write times are separate single observations. No cold-cache or cluster-scale claim. Three raw gzip inputs total 247.45 MiB. Earlier socket and schema-failed attempts are excluded.",
      ["config/benchmark.yml", "outputs/tables/benchmark/step25-20261201/run.json"]);
  }

  {
    const slide = contentSlide("Review",
      "Parquet is faster for the larger scan in this run",
      "Month partitioning adds overhead at this modest scale");
    imageIn(slide, "benchmark_runtime", { x: 0.3, y: 1.55, w: 8.55, h: 5.2 },
      "Grouped bars of median Spark query seconds. On three hours, Parquet full scan is 0.209 seconds against CSV at 0.354. Partitioned Parquet is slower than unpartitioned Parquet.");
    round(slide, 8.95, 1.7, 3.85, 4.95, { name: "Runtime reading" });
    text(slide, "1.69×", {
      x: 9.2, y: 1.95, w: 3.4, h: 0.7,
      fontFace: HEAD, fontSize: 40, color: C.accent1,
    });
    text(slide, "Full scan, 545,401 records. Unpartitioned Parquet median 0.209s, CSV 0.354s.", {
      x: 9.2, y: 2.75, w: 3.4, h: 1.15,
      fontSize: 15, color: C.text1,
    });
    text(slide, "Partitioned Parquet is slower than unpartitioned on both larger queries. At one hour, CSV is slightly faster.", {
      x: 9.2, y: 4.05, w: 3.4, h: 1.25,
      fontSize: 15, color: C.text2,
    });
    text(slide, "Spark input bytes are not disk I/O.", {
      x: 9.2, y: 5.5, w: 3.4, h: 0.7,
      fontSize: 15, color: C.text2,
    });
    cite(slide,
      "The larger full-scan Parquet speedup over CSV is 1.69 times. Inspect ranges in summary.csv. Partitioned Parquet is slower than unpartitioned for both larger queries. One-hour CSV is slightly faster. Spark input-byte counters are not physical disk I/O. Query-result digests agree across layouts, and exceptAll round trips verify the record multiset.",
      ["outputs/tables/benchmark/step25-20261201/summary.csv"]);
  }

  {
    const slide = contentSlide("Review",
      "Parquet reduces projected storage by about 72%",
      "Same eight-column projection. Sizes exclude sidecars and event logs.");
    round(slide, 0.55, 1.65, 4.55, 5.0, { name: "Storage callout", fill: C.accent1 });
    text(slide, "72.4%", {
      x: 0.85, y: 1.95, w: 4.0, h: 1.0,
      fontFace: HEAD, fontSize: 54, color: C.background1,
    });
    text(slide, "less data-file storage", {
      x: 0.85, y: 3.05, w: 4.0, h: 0.4,
      fontSize: 18, color: C.background2,
    });
    text(slide, "58.36 MiB CSV\n16.12 MiB Parquet\n\n545,401 records. All six record-multiset checks pass.", {
      x: 0.85, y: 3.65, w: 4.0, h: 2.4,
      fontSize: 16, color: C.background1,
    });
    imageIn(slide, "benchmark_storage", { x: 5.3, y: 1.7, w: 7.55, h: 4.95 },
      "Bar chart of storage. Three-hour CSV is 58.36 MiB. Parquet and month-partitioned Parquet are each 16.12 MiB.");
    cite(slide,
      "Exact storage reduction is 72.4 percent for unpartitioned Parquet versus uncompressed CSV. All six record-multiset round trips and query-result checks pass. This comparison does not compare full raw JSON with a smaller projection. Column pruning and compressed columnar storage reduce measured input bytes. The evidence supports Parquet for storage and larger reads, and supports evaluating partition granularity against actual workloads rather than claiming universal speedups.",
      ["outputs/tables/benchmark/step25-20261201/storage.csv"]);
  }

  // ---------------------------------------------------------------------------
  pres.addSection({ title: "Close" });

  {
    const slide = contentSlide("Close",
      "The deliverables support a reproducible review",
      "Scientific conclusions stay provisional until source corrections close");
    const cols = [
      ["Delivered", "Frozen scores and ranked outputs.\nFive evidence-backed case studies.\nA measured Spark benchmark.\nFinal figures, report, and this deck.", C.accent1],
      ["Still required", "Adjudicate the matching and timing findings.\nVersion the corrections and rebuild.\nFinish independent team validation.\nKeep the coverage and cohort limits in the story.", C.accent3],
    ];
    cols.forEach((col, i) => {
      const x = 0.55 + i * 6.4;
      round(slide, x, 1.75, 6.1, 3.55, { name: col[0] });
      slide.addShape(S.OVAL, {
        x: x + 0.35, y: 2.0, w: 0.22, h: 0.22,
        fill: { color: col[2] },
        objectName: col[0] + " mark",
      });
      text(slide, col[0], {
        x: x + 0.72, y: 1.9, w: 5.0, h: 0.42,
        fontFace: HEAD, fontSize: 24, color: C.text1,
      });
      text(slide, col[1], {
        x: x + 0.4, y: 2.6, w: 5.3, h: 2.4,
        fontSize: 18, color: C.text2,
      });
    });
    cite(slide,
      "The engineering artifacts are complete for review. Do not say the scientific definition of done has passed. Before definitive interpretation the team must adjudicate five media errors, research terminology misses, unclear scope, and publisher versus detection dates, then rebuild affected tables. Current source gaps, mirror event-ID limits, retrospective repository selection, full-window calibration and sparse series remain even after corrections.",
      ["PROJECT_CONTEXT.md §23", "outputs/tables/validation/step23-20261201/REPORT.md"]);
  }

  {
    const slide = pres.addSlide({ masterName: "close", sectionTitle: "Close" });
    slide.addText("All figures trace back to saved evidence", { placeholder: "title" });
    slide.addText("Reproduce the benchmark, regenerate the figures, then assemble the report.", { placeholder: "subtitle" });
    round(slide, 0.7, 2.1, 11.9, 2.55, { name: "Commands", fill: C.background1, shadow: false });
    text(slide, "python -m signalfusion.evaluation.spark_benchmark\npython -m signalfusion.evaluation.final_charts\npython -m signalfusion.evaluation.final_report", {
      x: 1.0, y: 2.3, w: 11.3, h: 2.15,
      fontFace: MONO, fontSize: 20, color: C.text1, valign: "middle",
    });
    const end = [
      ["Pinned", "Use the locked environment and new run paths. Generators refuse to overwrite a run."],
      ["Evidence", "The report indexes discovery, scoring, the source review, the cases, and the benchmark."],
      ["Status", "Exploratory differences in activity. Not a causal lifecycle, and not an investment call."],
    ];
    end.forEach((e, i) => {
      const x = 0.7 + i * 4.1;
      text(slide, e[0], {
        x, y: 4.95, w: 3.85, h: 0.32,
        fontFace: HEAD, fontSize: 16, color: C.accent6,
      });
      text(slide, e[1], {
        x, y: 5.35, w: 3.85, h: 1.15,
        fontSize: 14, color: C.background2,
      });
    });
    cite(slide,
      "The report links to acquisition, integration and analytical reproduction instructions. Exact commands in the report also include pytest and the pinned interpreter. Speaker notes in this deck carry the source locators. Read the report for the full evidence index.",
      ["docs/report/signalfusion_report.md", "README.md"]);
  }

  await pres.writeFile({ fileName: OUT });
  await applyTheme(OUT, THEME);
  console.log(OUT);
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
