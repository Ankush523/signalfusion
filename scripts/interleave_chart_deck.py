"""Append/interleave chart slides while preserving original 19 slides byte-identical."""

from __future__ import annotations

import hashlib
import io
import re
import shutil
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
ORIG = ROOT / "SignalFusion_Hype_Gap_Presentation.pptx"
OUT = ROOT / "SignalFusion_Hype_Gap_Presentation_with_charts.pptx"
CHART = ROOT / "outputs/charts/final/step26-remediated-20261201"
LAG = ROOT / "outputs/charts/lead_lag/momentum-20261201-v2"
TEMP = ROOT / ".tmp_chart_slides_build.pptx"

TEAL = RGBColor(0x17, 0x6C, 0x64)
INK = RGBColor(0x1A, 0x1A, 0x1A)
MUTED = RGBColor(0x44, 0x44, 0x44)

TECH_ORDER = [
    ("SF001", "Cellular automata"),
    ("SF002", "Multi-agent systems"),
    ("SF003", "Constraint programming"),
    ("SF004", "Evolutionary algorithms"),
    ("SF013", "Quasicrystalline materials"),
    ("SF014", "AI planning"),
    ("SF015", "Access control systems"),
    ("SF016", "Cognitive computing"),
    ("SF017", "Safety assurance tooling"),
    ("SF018", "Scientific workflow systems"),
    ("SF019", "Mathematical information retrieval"),
]

# Chart slides in narrative order (each tuple: insert after original slide number 1..19)
CHART_QUEUE: list[tuple[int, str, Path, str, str, list[str]]] = [
    (
        4,
        "02 / METHOD",
        LAG / "monthly_scores.png",
        "Integrated monthly signal grid",
        "chart_monthly_scores",
        [
            "Gold-table view of normalized monthly scores across the cohort.",
            "One row per technology-month; missing coverage stays empty.",
            "Bridges per-source tables to TMI and Hype Gap analytics.",
        ],
    ),
    (
        9,
        "02 / METHOD",
        CHART / "tmi_overview.png",
        "Cohort TMI momentum overview",
        "chart_tmi_overview",
        [
            "Monthly Technology Momentum Index for all eleven technologies.",
            "Shows level and slope before ranking by three-month change.",
            "Same 24-month corrected window (Nov 2024–Oct 2026).",
        ],
    ),
    (
        11,
        "02 / METHOD",
        CHART / "hype_gap.png",
        "Hype Gap — media vs technical activity",
        "chart_hype_gap",
        [
            "Latest month: normalized media vs average research and developer scores.",
            "Points below the diagonal are under-covered relative to technical activity.",
            "Nine of eleven technologies show negative gap in October 2026.",
        ],
    ),
    (
        12,
        "03 / FINDINGS",
        CHART / "emerging_ranking.png",
        "Emerging ranking — level vs recent change",
        "chart_emerging_ranking",
        [
            "Eligible rows: TMI ≥ 30, ordered by three-month change.",
            "Separates high level (multi-agent) from positive momentum (access control).",
            "Constraint programming is eligible with only +0.21 change.",
        ],
    ),
]

for sf_id, name in TECH_ORDER:
    CHART_QUEUE.append(
        (
            15,
            "03 / FINDINGS",
            CHART / f"{sf_id}_timeseries.png",
            f"Monthly signals — {name}",
            f"chart_{sf_id.lower()}",
            [
                f"{name} ({sf_id}): normalized R, D, and M with TMI each month.",
                "Dictionary v1.1.1; zeros are covered absence, gaps are unknown months.",
                "Use with Hype Gap and ranking slides—one metric is never sufficient.",
            ],
        )
    )

CHART_QUEUE.extend(
    [
        (
            16,
            "03 / FINDINGS",
            CHART / "lead_lag.png",
            "Lead-lag correlation summary",
            "chart_lead_lag",
            [
                "Peak signed Pearson r at lags 0–12 months per signal pair.",
                "Patterns vary by technology; no universal research→developer→media chain.",
                "Descriptive only—not causal prediction.",
            ],
        ),
        (
            16,
            "03 / FINDINGS",
            LAG / "lag_profiles.png",
            "Lag profile curves",
            "chart_lag_profiles",
            [
                "Supplementary timing curves from the momentum evaluation run.",
                "Compare how correlations shift with offset for selected pairs.",
                "Hypothesis-generating; short series limit strength of inference.",
            ],
        ),
        (
            17,
            "04 / ENGINEERING",
            CHART / "benchmark_storage.png",
            "Parquet benchmark — storage",
            "chart_benchmark_storage",
            [
                "Real GH Archive extracts (1h and 3h) with identical eight-column projection.",
                "Snappy Parquet uses ~72% less disk than CSV at the larger scale.",
                "Supports Parquet as the Silver/Gold default.",
            ],
        ),
        (
            17,
            "04 / ENGINEERING",
            CHART / "benchmark_runtime.png",
            "Parquet benchmark — query time",
            "chart_benchmark_runtime",
            [
                "Median full-scan and selective month query times (local Spark 3.5).",
                "Larger full scan ~1.69× faster with Parquet in this run.",
                "Partitioning overhead is documented—not claimed as universally faster.",
            ],
        ),
    ]
)


def add_styled_chart_slide(prs: Presentation, section: str, title: str, chart: Path, lines: list[str]):
    slide = prs.slides.add_slide(prs.slide_layouts[6])  # Blank — matches original content slides
    # background
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = RGBColor(0xFC, 0xFB, 0xF8)

    mx = Inches(0.62)
    w = Inches(12.1)

    lab = slide.shapes.add_textbox(mx, Inches(0.35), w, Inches(0.28))
    p = lab.text_frame.paragraphs[0]
    p.text = section
    p.font.size = Pt(11)
    p.font.bold = True
    p.font.color.rgb = TEAL

    ttl = slide.shapes.add_textbox(mx, Inches(0.68), w, Inches(0.75))
    p = ttl.text_frame.paragraphs[0]
    p.text = title
    p.font.size = Pt(28)
    p.font.bold = True
    p.font.color.rgb = INK
    ttl.text_frame.word_wrap = True

    body = slide.shapes.add_textbox(mx, Inches(1.38), w, Inches(1.35))
    tf = body.text_frame
    tf.word_wrap = True
    for i, line in enumerate(lines):
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        para.text = line
        para.font.size = Pt(14)
        para.font.color.rgb = MUTED
        para.space_after = Pt(5)

    # Footer rule (matches original deck)
    line = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, mx, Inches(6.98), mx + w, Inches(6.98))
    line.line.color.rgb = RGBColor(0xDD, 0xDD, 0xDD)

    with Image.open(chart) as im:
        ar = im.size[1] / im.size[0]
    pic_w = w * 0.92
    pic_h = Inches(4.35)
    h_calc = pic_w * ar
    if h_calc > pic_h:
        h_calc = pic_h
        pic_w = h_calc / ar
    left = mx + (w - pic_w) / 2
    top = Inches(2.72)
    slide.shapes.add_picture(str(chart), left, top, width=pic_w, height=h_calc)


def build_temp_chart_deck():
    shutil.copyfile(ORIG, TEMP)
    prs = Presentation(str(TEMP))
    assert len(prs.slides) == 19
    for _after, section, path, title, _key, lines in CHART_QUEUE:
        add_styled_chart_slide(prs, section, title, path, lines)
    prs.save(str(TEMP))


def md5_bytes(data: bytes) -> str:
    return hashlib.md5(data).hexdigest()


def build_interleaved_order() -> list[tuple[str, str]]:
    """Return list of (kind, key) where kind is 'orig' or 'chart'."""
    charts_by_after: dict[int, list[str]] = {}
    for after, *_rest, key, _lines in CHART_QUEUE:
        charts_by_after.setdefault(after, []).append(key)

    order: list[tuple[str, str]] = []
    for i in range(1, 20):
        order.append(("orig", f"slide{i}"))
        for key in charts_by_after.get(i, []):
            order.append(("chart", key))
    return order


def merge_preserving_original():
    build_temp_chart_deck()

    chart_keys = [item[4] for item in CHART_QUEUE]
    order = build_interleaved_order()

    with zipfile.ZipFile(ORIG, "r") as z_orig, zipfile.ZipFile(TEMP, "r") as z_temp:
        orig_slides = {f"ppt/slides/slide{n}.xml": z_orig.read(f"ppt/slides/slide{n}.xml") for n in range(1, 20)}
        orig_slide_rels = {
            f"ppt/slides/_rels/slide{n}.xml.rels": z_orig.read(f"ppt/slides/_rels/slide{n}.xml.rels")
            for n in range(1, 20)
        }
        orig_hashes = {k: md5_bytes(v) for k, v in orig_slides.items()}

        # Chart slides are 20..(19+len(CHART_QUEUE)) in temp
        chart_parts: dict[str, bytes] = {}
        chart_rels: dict[str, bytes] = {}
        base = 20
        key_to_temp_idx = {CHART_QUEUE[i][4]: base + i for i in range(len(CHART_QUEUE))}
        for key in chart_keys:
            idx = key_to_temp_idx[key]
            chart_parts[f"ppt/slides/slide{idx}.xml"] = z_temp.read(f"ppt/slides/slide{idx}.xml")
            chart_rels[f"ppt/slides/_rels/slide{idx}.xml.rels"] = z_temp.read(
                f"ppt/slides/_rels/slide{idx}.xml.rels"
            )

        # Media added by temp deck (not in orig)
        orig_names = set(z_orig.namelist())
        temp_media = {n: z_temp.read(n) for n in z_temp.namelist() if n.startswith("ppt/media/") and n not in orig_names}

        # Other files from orig (except presentation and slides we'll replace)
        passthrough = [
            n
            for n in z_orig.namelist()
            if not n.startswith("ppt/slides/")
            and n not in ("ppt/presentation.xml", "ppt/_rels/presentation.xml.rels", "[Content_Types].xml")
        ]

        # Assign new slide filenames 1..38 in final order
        final_slide_xml: list[tuple[str, bytes]] = []
        final_slide_rels: list[tuple[str, bytes]] = []
        slide_num = 1
        for kind, key in order:
            if kind == "orig":
                n = int(key.replace("slide", ""))
                final_slide_xml.append((f"ppt/slides/slide{slide_num}.xml", orig_slides[f"ppt/slides/slide{n}.xml"]))
                final_slide_rels.append(
                    (f"ppt/slides/_rels/slide{slide_num}.xml.rels", orig_slide_rels[f"ppt/slides/_rels/slide{n}.xml.rels"])
                )
            else:
                tidx = key_to_temp_idx[key]
                final_slide_xml.append((f"ppt/slides/slide{slide_num}.xml", chart_parts[f"ppt/slides/slide{tidx}.xml"]))
                final_slide_rels.append(
                    (
                        f"ppt/slides/_rels/slide{slide_num}.xml.rels",
                        chart_rels[f"ppt/slides/_rels/slide{tidx}.xml.rels"],
                    )
                )
            slide_num += 1

        total = slide_num - 1

        # presentation relationships
        ns = "http://schemas.openxmlformats.org/package/2006/relationships"
        rel_root = ET.Element(f"{{{ns}}}Relationships")
        ET.SubElement(
            rel_root,
            f"{{{ns}}}Relationship",
            {
                "Id": "rId1",
                "Type": "http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideMaster",
                "Target": "slideMasters/slideMaster1.xml",
            },
        )
        for i in range(1, total + 1):
            ET.SubElement(
                rel_root,
                f"{{{ns}}}Relationship",
                {
                    "Id": f"rId{i + 1}",
                    "Type": "http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide",
                    "Target": f"slides/slide{i}.xml",
                },
            )
        tail_rels = [
            (total + 2, "notesMaster", "notesMasters/notesMaster1.xml"),
            (total + 3, "presProps", "presProps.xml"),
            (total + 4, "viewProps", "viewProps.xml"),
            (total + 5, "theme", "theme/theme1.xml"),
            (total + 6, "tableStyles", "tableStyles.xml"),
            (total + 7, "authors", "authors.xml"),
        ]
        for rid, kind, target in tail_rels:
            if kind == "notesMaster":
                typ = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/notesMaster"
            elif kind == "authors":
                typ = "http://schemas.microsoft.com/office/2018/10/relationships/authors"
            else:
                typ = f"http://schemas.openxmlformats.org/officeDocument/2006/relationships/{kind}"
            ET.SubElement(
                rel_root,
                f"{{{ns}}}Relationship",
                {"Id": f"rId{rid}", "Type": typ, "Target": target},
            )
        pres_rels_buf = io.BytesIO()
        ET.ElementTree(rel_root).write(pres_rels_buf, encoding="UTF-8", xml_declaration=True)

        # presentation.xml — patch sldIdLst + notesMasterId only (keep p:/r: prefixes for Keynote)
        pres_text = z_orig.read("ppt/presentation.xml").decode("utf-8")
        sld_lines = "\n".join(
            f'<p:sldId id="{256 + i - 1}" r:id="rId{i + 1}"/>' for i in range(1, total + 1)
        )
        new_sld_lst = f"<p:sldIdLst>\n{sld_lines}\n</p:sldIdLst>"
        pres_text, n = re.subn(
            r"<p:sldIdLst>.*?</p:sldIdLst>", new_sld_lst, pres_text, count=1, flags=re.S
        )
        if n != 1:
            raise RuntimeError("Could not patch ppt/presentation.xml sldIdLst")
        notes_rid = total + 2
        pres_text, n = re.subn(
            r'(<p:notesMasterId\s+r:id=")rId\d+(")',
            rf"\g<1>rId{notes_rid}\g<2>",
            pres_text,
            count=1,
        )
        if n != 1:
            raise RuntimeError("Could not patch ppt/presentation.xml notesMasterId")
        pres_buf = io.BytesIO(pres_text.encode("utf-8"))

        # [Content_Types].xml — copy orig and add overrides for new slides + media
        ct = z_orig.read("[Content_Types].xml").decode("utf-8")
        for n in range(20, total + 1):
            override = (
                f'<Override PartName="/ppt/slides/slide{n}.xml" '
                'ContentType="application/vnd.openxmlformats-officedocument.presentationml.slide+xml"/>'
            )
            if f"/ppt/slides/slide{n}.xml" not in ct:
                ct = ct.replace("</Types>", f"  {override}\n</Types>")
        for media_name in temp_media:
            if media_name not in ct and media_name.endswith(".png"):
                ext = f'<Default Extension="png" ContentType="image/png"/>'
                if 'Extension="png"' not in ct:
                    ct = ct.replace("</Types>", f"  {ext}\n</Types>")
                override = (
                    f'<Override PartName="/{media_name}" ContentType="image/png"/>'
                )
                if media_name not in ct:
                    ct = ct.replace("</Types>", f"  {override}\n</Types>")

        with zipfile.ZipFile(OUT, "w", compression=zipfile.ZIP_DEFLATED) as z_out:
            for name in passthrough:
                z_out.writestr(name, z_orig.read(name))
            for name, data in final_slide_xml:
                z_out.writestr(name, data)
            for name, data in final_slide_rels:
                z_out.writestr(name, data)
            for name, data in temp_media.items():
                z_out.writestr(name, data)
            z_out.writestr("ppt/_rels/presentation.xml.rels", pres_rels_buf.getvalue())
            z_out.writestr("ppt/presentation.xml", pres_buf.getvalue())
            z_out.writestr("[Content_Types].xml", ct.encode("utf-8"))

    return order, total, orig_hashes


def final_order_report(order: list[tuple[str, str]]) -> list[str]:
    lines = []
    slide_no = 1
    for kind, key in order:
        if kind == "orig":
            lines.append(f"{slide_no:3d}  ORIGINAL slide {int(key.replace('slide',''))} (unchanged)")
        else:
            item = next(c for c in CHART_QUEUE if c[4] == key)
            lines.append(f"{slide_no:3d}  CHART: {item[3]}  [{item[2].name}]")
        slide_no += 1
    return lines


def verify_original_bytes():
    with zipfile.ZipFile(ORIG, "r") as zo, zipfile.ZipFile(OUT, "r") as zf:
        for n in range(1, 20):
            orig_data = zo.read(f"ppt/slides/slide{n}.xml")
            # locate in final deck: walk order
            order = build_interleaved_order()
            pos = 1
            found = None
            for kind, key in order:
                if kind == "orig" and int(key.replace("slide", "")) == n:
                    found = pos
                    break
                pos += 1
            assert found is not None
            out_data = zf.read(f"ppt/slides/slide{found}.xml")
            if md5_bytes(orig_data) != md5_bytes(out_data):
                raise SystemExit(f"slide{n}.xml content changed at final position {found}")


def main():
    order, total, _ = merge_preserving_original()
    verify_original_bytes()
    report = final_order_report(order)
    print(f"Wrote {OUT} ({OUT.stat().st_size} bytes), {total} slides")
    for line in report:
        print(line)
    TEMP.unlink(missing_ok=True)


if __name__ == "__main__":
    main()