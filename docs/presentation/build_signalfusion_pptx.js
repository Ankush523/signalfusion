/**
 * SignalFusion review deck.
 * Run: NODE_PATH=/tmp/sf-pptx/node_modules node docs/presentation/build_signalfusion_pptx.js
 */
const path = require("path");
const PptxGenJS = require("pptxgenjs");
const { applyTheme } = require("/Users/ankush/.agents/skills/pptx/scripts/apply_theme.js");

const ROOT = "/Users/ankush/Developer/signalfusion";
const CHARTS = path.join(ROOT, "outputs/charts/final/step26-remediated-20261201");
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
          text: "SignalFusion   ·   corrected research review",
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
    text(slide, "Corrected review  ·  1 December 2026", {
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
    text(slide, "11 technologies  ·  dictionary 1.1.1", {
      x: 6.4, y: 6.45, w: 6.2, h: 0.34,
      fontSize: 16, color: C.background2, align: "right",
    });
    cite(slide,
      "Introduce the original question: can sustained research growth precede similar developer and media acceleration? This corrected retrospective analysis does not establish validated early prediction.",
      ["PROJECT_CONTEXT.md §§1, 21, 22"]);
  }

  {
    const slide = contentSlide("Open",
      "Corrected data changes the emerging ranking",
      "Seven technologies qualify. Two have a positive recent change.");
    const cards = [
      {
        x: 0.55, kicker: "Highest ranked change", value: "64.34",
        name: "Access control systems", delta: "+11.94",
        deltaColor: C.accent1,
        body: "Three-month TMI change. Ranked first among seven technologies with TMI at least 30.",
      },
      {
        x: 6.95, kicker: "Also positive, and small", value: "+0.21",
        name: "Constraint programming", delta: "Second mover",
        deltaColor: C.text1,
        body: "A small positive change does not establish reliable acceleration. Current TMI and recent change answer different questions.",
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
      "Ranking uses TMI at least 30, then sorts by three-month change. Current TMI and acceleration differ. These values include refrozen global bounds after the dictionary 1.1.1 corrections. Multi-agent systems remains near 99 and is slightly down.",
      ["outputs/tables/analytics/remediated-final-20261201/emerging_ranking.csv"]);
  }

  // ---------------------------------------------------------------------------
  pres.addSection({ title: "Method" });

  {
    const slide = contentSlide("Method",
      "The original question remains the target",
      "Retrospective evidence supports descriptive comparisons");
    text(slide, "Can sustained research growth identify technologies before developer and mainstream media activity accelerates?", {
      x: 0.55, y: 1.65, w: 12.2, h: 1.2,
      fontFace: HEAD, fontSize: 26, color: C.text1,
    });
    const cols = [
      ["Measured", "Monthly publications, public PushEvents, and GDELT article URLs. The media mix includes technical blogs, trade sites, and press releases."],
      ["Interpretation", "Technology-specific associations. No universal sequence, and no validated prediction claim."],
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
      "The media mix includes technical blogs, trade sites and press releases. A strictly mainstream-editorial-only result is not established. The unit remains one technology per calendar month.",
      ["PROJECT_CONTEXT.md §1", "docs/report/signalfusion_report.md"]);
  }

  {
    const slide = contentSlide("Method",
      "The source layers preserve identity and coverage",
      "Production Python and PySpark build reproducible monthly tables");
    const stages = [
      ["01", "Bronze", "OpenAlex snapshots\nGH Archive events\nGDELT exports and publisher evidence"],
      ["02", "Silver", "Canonical matches\nSource IDs and exclusions\nExplicit quarantines"],
      ["03", "Gold", "Monthly Parquet\nFrozen R, D and M scores\nTMI, rankings and lags"],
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
    text(slide, "Chroma proposes terminology. Reviewed rules determine the matches. Notebooks stay exploratory.", {
      x: 0.55, y: 5.0, w: 12.2, h: 0.85,
      fontSize: 18, color: C.text1,
    });
    cite(slide,
      "Notebooks remain exploratory. This is batch-first and uses no streaming or orchestration dependency. The Gold table stays at one row per technology-month.",
      ["docs/steps_1_12.md", "config/dictionary_lock.json"]);
  }

  {
    const slide = contentSlide("Method",
      "The shortlist stays inside the corrected Top 50",
      "The cohort and discovery filters remain unchanged");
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
    text(slide, "Every candidate has a recorded disposition. Discovery uses frozen quarterly snapshots, not a new global API refresh.", {
      x: 0.55, y: 6.05, w: 12.2, h: 0.55,
      fontSize: 15, color: C.text2,
    });
    cite(slide,
      "Discovery uses complete-quarter contributor snapshots. It is reproducible from those frozen inputs, not a new global API refresh. Filters remain Year 1 at least 50, Year 2 at least 100, positive annual growth, and at least three positive corresponding-quarter comparisons. Every selected technology ranks within the Top 50.",
      ["outputs/tables/discovery/exact-20261124/top50_topics.csv", "docs/steps_1_12.md"]);
  }

  {
    const slide = contentSlide("Method",
      "Contextual aliases recover the confirmed research misses",
      "Dictionary 1.1.1 preserves the same technology definitions");
    const cols = [
      ["13 / 13", "Original misses recovered. Sixteen contextual research phrases address vocabulary and language gaps."],
      ["Scope controls", "Known genre errors are excluded. Insufficient evidence stays quarantined. GitHub and media aliases remain unchanged."],
    ];
    cols.forEach((col, i) => {
      const x = 0.55 + i * 6.4;
      round(slide, x, 1.7, 6.1, 2.85, { name: col[0] });
      text(slide, col[0], {
        x: x + 0.35, y: 1.95, w: 5.4, h: 0.55,
        fontFace: HEAD, fontSize: 26, color: C.accent1,
      });
      text(slide, col[1], {
        x: x + 0.35, y: 2.65, w: 5.4, h: 1.6,
        fontSize: 18, color: C.text1,
      });
    });
    round(slide, 0.55, 4.8, 12.2, 1.35, { name: "Rule boundary", shadow: false });
    text(slide, "Alias matching stays inside the acquired primary-topic pools. Recovering these 13 records is not an estimate of corpus recall.", {
      x: 0.85, y: 5.05, w: 11.6, h: 0.9,
      fontSize: 18, color: C.text1, valign: "middle",
    });
    cite(slide,
      "Alias matching stays inside acquired primary-topic pools. Recovery of these records is not an estimate of corpus recall. Vector distance still proposes terminology and never sets a count or a score.",
      ["config/dictionary_lock.json", "outputs/tables/remediation/step23-20261201-v1_1/known_findings_checks.csv"]);
  }

  {
    const slide = contentSlide("Method",
      "The frozen equations remain unchanged",
      "Global percentile calibration is refrozen for the corrected inputs");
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
      ["R", "publication_count", "0.000000", "4.604347", "264"],
      ["D", "push_events", "0.000000", "5.472060", "253"],
      ["M", "unique_articles", "0.000000", "3.712337", "242"],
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
      "Each historical version retains its own bounds. Between-version differences combine source corrections and recalibration. Equal weights remain the project convention. A score of 100 can conceal further raw growth. This is retrospective calibration, not leakage-free forecasting.",
      ["outputs/tables/analytics/remediated-final-20261201/normalization_bounds.json"]);
  }

  {
    const slide = contentSlide("Method",
      "Unknown source periods remain missing",
      "Source coverage gaps propagate into composite scores");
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
    text(slide, "June 2025 developer and June–July 2025 media gaps stay NULL.", {
      x: 0.9, y: 5.28, w: 11.5, h: 0.45,
      fontFace: HEAD, fontSize: 22, color: C.background1,
    });
    text(slide, "Zero means a known absence inside complete coverage. Missing counts are never replaced with zero. Optional December fork gaps do not invalidate primary PushEvents.", {
      x: 0.9, y: 5.78, w: 11.5, h: 0.65,
      fontSize: 16, color: C.background2,
    });
    cite(slide,
      "Zero means known absence in complete coverage. Optional December fork gaps do not invalidate primary PushEvents. The 77 undefined three-month changes include startup months and dependencies on the source gaps. Observed lower bounds remain separate.",
      ["docs/steps_15_22.md", "outputs/tables/analytics/remediated-final-20261201/validation.json"]);
  }

  // ---------------------------------------------------------------------------
  pres.addSection({ title: "Results" });

  {
    const slide = contentSlide("Results",
      "Recent change determines the eligible rank order",
      "October 2026. TMI at least 30. Negative changes stay in the list.");
    imageIn(slide, "emerging_ranking", { x: 0.35, y: 1.55, w: 8.7, h: 5.2 },
      "Horizontal bar chart of October 2026 three-month TMI change after corrections. Access control is +11.94 and constraint programming is a small positive. Five other eligible technologies are negative.");
    round(slide, 9.15, 1.7, 3.65, 4.95, { name: "Ranking reading" });
    text(slide, "How to read it", {
      x: 9.4, y: 1.9, w: 3.2, h: 0.35,
      fontFace: HEAD, fontSize: 16, color: C.text1,
    });
    text(slide, "+11.94", {
      x: 9.4, y: 2.35, w: 3.2, h: 0.55,
      fontFace: HEAD, fontSize: 28, color: C.accent1,
    });
    text(slide, "Access control leads. Constraint programming is also positive, at +0.21. Read that small move cautiously.", {
      x: 9.4, y: 2.95, w: 3.2, h: 1.25,
      fontSize: 14, color: C.text2,
    });
    text(slide, "Seven technologies qualify. Four sit below TMI 30 and do not enter.", {
      x: 9.4, y: 4.35, w: 3.2, h: 1.05,
      fontSize: 14, color: C.text2,
    });
    text(slide, "Multi-agent systems is near 99 and falls 1.00.", {
      x: 9.4, y: 5.55, w: 3.2, h: 0.85,
      fontSize: 14, color: C.text1,
    });
    cite(slide,
      "Retain negative changes as specified. Read small changes cautiously rather than call every eligible technology fast-growing. The rank is not a ranking by the current level of TMI.",
      ["outputs/tables/analytics/remediated-final-20261201/emerging_ranking.csv"]);
  }

  {
    const slide = contentSlide("Results",
      "Monthly momentum differs across the cohort",
      "Corrected scores preserve missing observations");
    imageIn(slide, "tmi_overview", { x: 0.4, y: 1.55, w: 12.5, h: 5.25 },
      "Heatmap of monthly TMI for 11 technologies from November 2024 to October 2026 after the dictionary 1.1.1 correction. Gray cells are missing scores.");
    cite(slide,
      "Gray cells are NULL. High TMI can reflect mature activity, while clipped scores compress further raw growth.",
      ["outputs/tables/analytics/remediated-final-20261201/technology_scores.csv"]);
  }

  {
    const slide = contentSlide("Results",
      "Hype Gap compares media with technical activity",
      "October 2026, all 11 technologies");
    imageIn(slide, "hype_gap", { x: 0.3, y: 1.52, w: 6.7, h: 5.3 },
      "Scatter of October 2026 media score against technical activity. SF015 and SF002 sit above the diagonal. Most technologies sit on the axis of zero media.");
    const gaps = [
      ["SF015", "Access control", "+12.91", true],
      ["SF002", "Multi-agent systems", "+0.55", true],
      ["SF018", "Scientific workflows", "−9.27", false],
      ["SF019", "Math retrieval", "−20.19", false],
      ["SF017", "Safety assurance", "−33.90", false],
      ["SF001", "Cellular automata", "−40.84", false],
      ["SF016", "Cognitive computing", "−41.58", false],
      ["SF014", "AI planning", "−46.09", false],
      ["SF013", "Quasicrystals", "−50.00", false],
      ["SF004", "Evolutionary algorithms", "−53.62", false],
      ["SF003", "Constraint programming", "−75.02", false],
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
      "The diagonal is M equal to the mean of R and D. The score balance does not establish irrational hype or undervaluation. Low M can reflect coverage and naming limits.",
      ["outputs/tables/analytics/remediated-final-20261201/technology_scores.csv"]);
  }

  {
    const slide = contentSlide("Results",
      "The lag results do not show one universal sequence",
      "Calendar lags 0–12, at least eight complete pairs");
    imageIn(slide, "lead_lag", { x: 0.25, y: 1.52, w: 7.55, h: 5.3 },
      "Heatmap of exploratory lag maxima for research to developer, research to media, and developer to media. Peaks differ by technology. Some media cells are undefined.");
    const points = [
      ["No single sequence", "The selected peak changes with the technology and the pair. A positive lag compares the first signal now with the second later."],
      ["One clear exception", "Scientific workflows: research to media peaks at 3 months, r = 0.60. Research to developer has no positive association."],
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
      "Maximum signed Pearson correlation is descriptive. Negative maxima mean no positive association. Constant series have undefined peaks. Boundary maxima and trying 13 lags limit inference. Ties favor the smallest lag.",
      ["outputs/tables/analytics/remediated-final-20261201/lead_lag_summary.csv"]);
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
    cite(slide, cue, sources);
  }

  caseChart("Case studies",
    "Multi-agent systems stays near the index ceiling",
    "Saturation makes raw-count evidence essential",
    "SF002_timeseries",
    "Corrected time series for multi-agent systems. Scores stay near the top of the index through 2026.",
    [
      ["October TMI", "99.00"],
      ["3-month change", "−1.00"],
      ["Hype Gap", "+0.55"],
      ["Contributions", "D −0.79, M −0.21"],
    ],
    "Current TMI 99.00; three-month change -1.00; Hype Gap +0.55. Contributions: D -0.79, M -0.21, R +0.00. Fixed public repositories and current source metadata limit interpretation.",
    [
      "outputs/case_studies/step24-remediated-20261201/SF002_monthly_evidence.csv",
      "https://openalex.org/W7166539655",
      "https://github.com/microsoft/autogen",
      "https://www.floydct.com/online_features/press_releases/cognizant-leads-enterprises-into-next-generation-of-ai-adoption-with-neuro-ai-multi-agent-accelerator/article_d5872a87-780b-5461-a426-611cfe5c5a04.html",
    ]);

  caseChart("Case studies",
    "Evolutionary activity diverges across sources",
    "Old-article exclusions change the historical media series",
    "SF004_timeseries",
    "Corrected time series for evolutionary algorithms. Media and developer scores fall while research moves the other way.",
    [
      ["October TMI", "35.75"],
      ["3-month change", "−13.09"],
      ["Developer", "−9.80"],
      ["Media", "−6.22"],
    ],
    "Current TMI 35.75; three-month change -13.09; Hype Gap -53.62. Contributions: D -9.80, M -6.22, R +2.94. Fixed public repositories and current source metadata limit interpretation.",
    [
      "outputs/case_studies/step24-remediated-20261201/SF004_monthly_evidence.csv",
      "https://openalex.org/W4408806422",
      "https://github.com/jenetics/jenetics",
      "https://venturebeat.com/ai/how-sakana-ais-new-evolutionary-algorithm-builds-powerful-ai-models-without-expensive-retraining/",
    ]);

  caseChart("Case studies",
    "Access control has positive recent momentum",
    "Read the source contributions before inferring deployment",
    "SF015_timeseries",
    "Corrected time series for access control systems. The recent rise is mostly media, with a smaller research contribution.",
    [
      ["October TMI", "64.34"],
      ["3-month change", "+11.94"],
      ["Media", "+9.86"],
      ["Research", "+2.08"],
    ],
    "Current TMI 64.34; three-month change +11.94; Hype Gap +12.91. Contributions: D +0.00, M +9.86, R +2.08. Fixed public repositories and current source metadata limit interpretation.",
    [
      "outputs/case_studies/step24-remediated-20261201/SF015_monthly_evidence.csv",
      "https://openalex.org/W7128959189",
      "https://github.com/apache/casbin",
      "https://www.infoworld.com/article/4122386/descope-introduces-agentic-identity-hub-2-0-for-managing-ai-agents.html",
    ]);

  caseChart("Case studies",
    "Workflow scope corrections affect recent change",
    "Both the final month and its earlier comparator matter",
    "SF018_timeseries",
    "Corrected time series for scientific workflow systems. The recent decline is mostly developer activity.",
    [
      ["October TMI", "35.77"],
      ["3-month change", "−16.75"],
      ["Developer", "−15.14"],
      ["Research", "−1.62"],
    ],
    "Current TMI 35.77; three-month change -16.75; Hype Gap -9.27. Contributions: D -15.14, M +0.00, R -1.62. Fixed public repositories and current source metadata limit interpretation.",
    [
      "outputs/case_studies/step24-remediated-20261201/SF018_monthly_evidence.csv",
      "https://openalex.org/W7202024966",
      "https://github.com/broadinstitute/cromwell",
      "https://campustechnology.com/articles/2026/07/01/anthropic-nvidia-move-ai-agents-deeper-into-scientific-workflows.aspx",
    ]);

  caseChart("Case studies",
    "Sparse coverage limits the math retrieval case",
    "Constant-zero matched media gives undefined media lags",
    "SF019_timeseries",
    "Corrected time series for mathematical information retrieval. Media stays at zero, so both media lags are undefined.",
    [
      ["October TMI", "13.46"],
      ["3-month change", "+5.02"],
      ["Research", "+5.02"],
      ["Media lags", "Undefined"],
    ],
    "Current TMI 13.46; three-month change +5.02; Hype Gap -20.19. Contributions: D +0.00, M +0.00, R +5.02. Fixed public repositories and current source metadata limit interpretation. MathSearch also includes Gerrit mirroring, and zero news matches do not establish zero attention.",
    [
      "outputs/case_studies/step24-remediated-20261201/SF019_monthly_evidence.csv",
      "https://openalex.org/W7155056609",
      "https://github.com/wikimedia/mediawiki-extensions-MathSearch",
    ]);

  // ---------------------------------------------------------------------------
  pres.addSection({ title: "Review" });

  {
    const slide = contentSlide("Review",
      "The correction review keeps its original denominators",
      "These samples informed the fixes. They are not a post-correction holdout.");
    const header = ["Additional review", "Correct", "Incorrect", "Unclear", "Reviewed"].map((h) => ({
      text: h,
      options: { fill: { color: "E7F0F2" }, color: "0F766E", bold: true, fontFace: BODY, fontSize: 15, border: hairline("0F766E"), margin: [10, 10, 10, 10], align: "center" },
    }));
    header[0].options.align = "left";
    const data = [
      ["Research", "45", "4", "6", "55"],
      ["Media", "26", "3", "1", "30"],
    ];
    const rows = [header, ...data.map((r) => r.map((cell, idx) => ({
      text: cell,
      options: {
        fill: { color: "FFFFFF" },
        color: idx === 2 ? "B4533A" : "102433",
        bold: idx === 0 || idx === 2,
        fontFace: BODY,
        fontSize: 18,
        align: idx === 0 ? "left" : "center",
        border: hairline(),
        margin: [12, 10, 12, 10],
      },
    })))];
    slide.addTable(rows, {
      x: 0.55, y: 1.65, w: 12.2, h: 2.15,
      colW: [3.4, 2.2, 2.2, 2.2, 2.2],
      objectName: "Additional review",
      fontFace: BODY,
    });
    const notes = [
      ["14 removed", "Every incorrect or unclear record from this review is out of the primary counts."],
      ["Not a holdout", "The original 198-record review is unchanged. These 85 records were labeled before the final correction."],
    ];
    notes.forEach((n, i) => {
      const x = 0.55 + i * 6.4;
      round(slide, x, 4.15, 6.1, 2.35, { name: n[0] });
      text(slide, n[0], {
        x: x + 0.3, y: 4.35, w: 5.5, h: 0.45,
        fontFace: HEAD, fontSize: 22, color: i === 0 ? C.accent3 : C.text1,
      });
      text(slide, n[1], {
        x: x + 0.3, y: 4.95, w: 5.5, h: 1.25,
        fontSize: 16, color: C.text2,
      });
    });
    cite(slide,
      "The original 198-record review remains unchanged. The additional 85 records were reviewed before the final correction. Do not present the retained sample as a 100 percent independent holdout result. All 14 incorrect or unclear records are no longer in primary counts.",
      ["outputs/tables/remediation/step23-20261201-v1_1/fresh_review.csv"]);
  }

  {
    const slide = contentSlide("Review",
      "The benchmark uses actual source records",
      "Identical eight-column projection across the storage layouts");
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
      "No row replication. This is local[2], with warm filesystem caches and four shuffle partitions. The benchmark raw source inputs are unchanged by the source-match corrections. Three raw gzip inputs total 247.45 MiB.",
      ["outputs/tables/benchmark/step25-20261201/run.json"]);
  }

  {
    const slide = contentSlide("Review",
      "Parquet is faster for the larger scan in this run",
      "Partitioning adds overhead at this modest scale");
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
    text(slide, "Task bytes are not physical disk reads.", {
      x: 9.2, y: 5.5, w: 3.4, h: 0.7,
      fontSize: 15, color: C.text2,
    });
    cite(slide,
      "The larger full-scan Parquet speedup is 1.69 times. Partitioned Parquet is slower than unpartitioned here, and one-hour CSV is slightly faster. Task bytes are not physical disk reads.",
      ["outputs/tables/benchmark/step25-20261201/summary.csv"]);
  }

  {
    const slide = contentSlide("Review",
      "Parquet reduces projected storage by about 72%",
      "Same records and columns, CSV versus Snappy Parquet");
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
      "Exact larger-scale reduction is 72.4 percent. All six multiset round trips and query digests pass. This is not a full-JSON versus reduced-projection comparison.",
      ["outputs/tables/benchmark/step25-20261201/storage.csv"]);
  }

  // ---------------------------------------------------------------------------
  pres.addSection({ title: "Close" });

  {
    const slide = contentSlide("Close",
      "Known findings are handled, while limits stay visible",
      "The remaining review tasks belong to Ankush");
    const cols = [
      ["Corrected and rebuilt", "Research and media source tables.\nFrozen bounds, scores and lags.\nFive cases, figures and report.", C.accent1],
      ["Retained limits", "Missing archive and media coverage.\nUnavailable publisher dates.\nRetrospective cohort and calibration.\nIndependent review and print checks.", C.accent3],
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
      "Operationally closed means errors are excluded, supported misses recovered and uncertainty quarantined. It does not mean all records are scientifically true or that early prediction is validated.",
      ["outputs/tables/remediation/step23-20261201-v1_1/REPORT.md"]);
  }

  {
    const slide = pres.addSlide({ masterName: "close", sectionTitle: "Close" });
    slide.addText("The full plan has an auditable evidence trail", { placeholder: "title" });
    slide.addText("Review the 28-step checklist alongside the source limitations.", { placeholder: "subtitle" });
    round(slide, 0.7, 2.1, 11.9, 2.55, { name: "Commands", fill: C.background1, shadow: false });
    text(slide, "python -m signalfusion.evaluation.verify_analytics\npython -m signalfusion.evaluation.case_studies\npython -m signalfusion.evaluation.final_report", {
      x: 1.0, y: 2.3, w: 11.3, h: 2.15,
      fontFace: MONO, fontSize: 18, color: C.text1, valign: "middle",
    });
    const end = [
      ["Pinned", "Use the pinned environment, frozen snapshots, and a new run path."],
      ["Evidence", "Every score traces to source metrics, versioned matches, and saved files."],
      ["Status", "Misses recovered and errors removed. Early prediction is not validated."],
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
      "The report includes exact reproduction commands and the project audit. Publisher re-polling creates a new evidence version. Presentation design and controls remain the approved HTML format.",
      ["README.md", "outputs/tables/remediation/step23-20261201-v1_1/PROJECT_AUDIT.md"]);
  }

  await pres.writeFile({ fileName: OUT });
  await applyTheme(OUT, THEME);
  console.log(OUT);
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
