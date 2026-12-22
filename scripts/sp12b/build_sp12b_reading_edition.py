# -*- coding: utf-8 -*-
"""
SP-12B Deterministic Builder: Strict Bilingual Manuscript (Markdown) and Self-Contained HTML Reading Edition.

Reads frozen `docs/MANUSCRIPT_v2_EN.md` verbatim without altering a single character,
verifies 1-to-1 parity with Chinese translations in `zh_part1_front_to_sec3.py` and
`zh_part2_sec4_to_end.py`, embeds actual SP-11C rendered PNG figures from
`outputs/sp11c/figures/`, separates `[阅读辅助]` blocks cleanly at the end of each
major section, and exports:
  - docs/MANUSCRIPT_v2_BILINGUAL.md
  - outputs/sp12b/MANUSCRIPT_v2_READING_EDITION.html
  - outputs/sp12b/sp12b_qc_metrics.json
"""

from __future__ import annotations

import base64
import hashlib
import html
import json
import re
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent.parent
sys.path.insert(0, str(SCRIPT_DIR))

from zh_part1_front_to_sec3 import READING_AIDS_PART1, ZH_BLOCKS_PART1
from zh_part2_sec4_to_end import READING_AIDS_PART2, ZH_BLOCKS_PART2
from figure_assets_bilingual import FIGURES

EN_MANUSCRIPT = REPO_ROOT / "docs" / "MANUSCRIPT_v2_EN.md"
OUT_MD = REPO_ROOT / "docs" / "MANUSCRIPT_v2_BILINGUAL.md"
OUT_DIR = REPO_ROOT / "outputs" / "sp12b"
OUT_HTML = OUT_DIR / "MANUSCRIPT_v2_READING_EDITION.html"
OUT_QC = OUT_DIR / "sp12b_qc_metrics.json"

ZH_BLOCKS: dict[int, str] = {**ZH_BLOCKS_PART1, **ZH_BLOCKS_PART2}
READING_AIDS: dict[str, dict[str, str]] = {**READING_AIDS_PART1, **READING_AIDS_PART2}

# Exact anchor block IDs after which each major-section Reading Aid appears (strictly before the section divider `---`)
READING_AID_ANCHORS = {
    7: "abstract",
    19: "sec1",
    48: "sec2",
    61: "sec3",
    107: "sec4",
    132: "sec5",
    137: "sec6",
}


def parse_manuscript_blocks(md_text: str) -> tuple[str, list[dict]]:
    """Parse frozen MANUSCRIPT_v2_EN.md deterministically into ordered structural blocks."""
    comment_match = re.match(r"\s*<!--.*?-->\s*", md_text, flags=re.S)
    header_comment = comment_match.group(0).strip() if comment_match else ""
    body = md_text[comment_match.end():] if comment_match else md_text

    lines = body.splitlines()
    blocks: list[dict] = []
    i = 0
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        if line.strip().startswith("|"):
            tbl = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                tbl.append(lines[i])
                i += 1
            blocks.append({"id": len(blocks) + 1, "kind": "table", "en": "\n".join(tbl)})
        elif line.strip().startswith("#"):
            level = len(line.strip()) - len(line.strip().lstrip("#"))
            blocks.append({"id": len(blocks) + 1, "kind": "heading", "level": level, "en": line.strip()})
            i += 1
        elif re.match(r"^(\s*[-*]\s+|\s*\d+\.\s+)", line):
            indent = len(line) - len(line.lstrip(" "))
            blocks.append({"id": len(blocks) + 1, "kind": "list_item", "indent": indent, "en": line.strip()})
            i += 1
        elif line.strip() == "---":
            blocks.append({"id": len(blocks) + 1, "kind": "hr", "en": "---"})
            i += 1
        else:
            para = [line]
            i += 1
            while (
                i < len(lines)
                and lines[i].strip()
                and not lines[i].strip().startswith(("#", "|", "---"))
                and not re.match(r"^(\s*[-*]\s+|\s*\d+\.\s+)", lines[i])
            ):
                para.append(lines[i])
                i += 1
            blocks.append({"id": len(blocks) + 1, "kind": "paragraph", "en": "\n".join(para)})
    return header_comment, blocks


def parse_md_table(md_table: str) -> tuple[list[str], list[list[str]]]:
    """Parse a pipe-delimited Markdown table into (headers, data_rows)."""
    rows = [r.strip() for r in md_table.strip().splitlines() if r.strip()]
    if len(rows) < 3:
        raise ValueError(f"Malformed markdown table:\n{md_table}")
    split_row = lambda r: [c.strip() for c in r.strip().strip("|").split("|")]
    headers = split_row(rows[0])
    data_rows = [split_row(r) for r in rows[2:]]
    return headers, data_rows


def inline_md_to_html(text: str) -> str:
    """Convert inline Markdown formatting (code, links, bold, italic, [VERIFY] tags) safely to HTML."""
    # Escape HTML first
    s = html.escape(text, quote=False)
    # Inline code
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    # Bare URLs (especially DOIs in references)
    s = re.sub(
        r"(https?://[^\s<>\)\]]+)",
        r'<a href="\1" target="_blank" rel="noopener noreferrer">\1</a>',
        s,
    )
    # Highlight [VERIFY: ...] tags gently for author visibility
    s = re.sub(
        r"(\[VERIFY:[^\]]+\])",
        r'<span class="verify-tag">\1</span>',
        s,
    )
    # Bold + italic
    s = re.sub(r"\*\*\*([^*]+)\*\*\*", r"<strong><em>\1</em></strong>", s)
    # Bold
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    # Italic (avoid matching inside URLs or snake_case)
    s = re.sub(r"(?<![A-Za-z0-9_])\*([^*]+)\*(?![A-Za-z0-9_])", r"<em>\1</em>", s)
    return s


def render_table_html(md_table: str, lang_cls: str, badge: str) -> str:
    headers, data_rows = parse_md_table(md_table)
    ths = "".join(f"<th>{inline_md_to_html(h)}</th>" for h in headers)
    trs = []
    for row in data_rows:
        tds = "".join(f"<td>{inline_md_to_html(c)}</td>" for c in row)
        trs.append(f"<tr>{tds}</tr>")
    return (
        f'<div class="table-wrap {lang_cls}">'
        f'<div class="table-lang-badge">{badge}</div>'
        f'<table><thead><tr>{ths}</tr></thead><tbody>{"".join(trs)}</tbody></table>'
        f"</div>"
    )


def extract_key_years(text: str) -> set[str]:
    return set(re.findall(r"(?<![0-9])(?:1[0-9]{3}|20[0-3][0-9])(?![0-9])", text))


def extract_percentages(text: str) -> set[str]:
    # Normalize leading '+' so '+15.48%' and '增加15.48%' compare cleanly on numeric percent value
    return {p.lstrip("+") for p in re.findall(r"[+-]?\d+(?:\.\d+)?%", text)}


def extract_decimal_numbers(text: str) -> set[str]:
    return set(re.findall(r"(?<![0-9.])\d+(?:,\d{3})*\.\d+(?![0-9.])", text))


def run_qc_checks(blocks: list[dict], ref_heading_id: int) -> dict:
    """Validate 1-to-1 parity across blocks, tables, figures, years, percentages, and citations."""
    translatable = [b for b in blocks if b["id"] < ref_heading_id and b["kind"] != "hr"]
    missing_zh = [b["id"] for b in translatable if b["id"] not in ZH_BLOCKS or not ZH_BLOCKS[b["id"]].strip()]
    extra_zh = [bid for bid in ZH_BLOCKS if bid not in {b["id"] for b in translatable}]

    if missing_zh:
        raise AssertionError(f"Missing Chinese translations for blocks: {missing_zh}")
    if extra_zh:
        raise AssertionError(f"Unexpected extra Chinese translation keys: {extra_zh}")

    counts_by_kind: dict[str, int] = {}
    for b in translatable:
        counts_by_kind[b["kind"]] = counts_by_kind.get(b["kind"], 0) + 1

    # Table parity
    table_checks = []
    table_idx = 0
    for b in translatable:
        if b["kind"] == "table":
            table_idx += 1
            en_h, en_r = parse_md_table(b["en"])
            zh_h, zh_r = parse_md_table(ZH_BLOCKS[b["id"]])
            assert len(en_h) == len(zh_h), f"Table {table_idx} col mismatch: EN={len(en_h)} ZH={len(zh_h)}"
            assert len(en_r) == len(zh_r), f"Table {table_idx} row mismatch: EN={len(en_r)} ZH={len(zh_r)}"
            for r_i, (er, zr) in enumerate(zip(en_r, zh_r), 1):
                assert len(er) == len(zr), f"Table {table_idx} row {r_i} col mismatch"
            table_checks.append(
                {
                    "table": f"Table {table_idx}",
                    "block_id": b["id"],
                    "en_cols": len(en_h),
                    "zh_cols": len(zh_h),
                    "en_data_rows": len(en_r),
                    "zh_data_rows": len(zh_r),
                    "parity_ok": True,
                }
            )

    # Year, percentage, & decimal-number parity checks across every translatable block
    year_diffs = []
    pct_diffs = []
    decimal_diffs = []
    # Known exact EN-million / ZH-wan or ZH-yi unit conversions
    known_unit_conversions = {
        "7.446": "744.6",
        "74.70": "7,470",
        "233.56": "2.3356",
        "1.519": "151.9",
        "18.05": "1,805",
        "0.8": "80",
        "111.10": "1.111",
        "13.8187": "1,381.87",
    }
    for b in translatable:
        en_yrs = extract_key_years(b["en"])
        zh_yrs = extract_key_years(ZH_BLOCKS[b["id"]])
        missing_y = sorted(en_yrs - zh_yrs)
        # Allow abbreviated Chinese decade notations (e.g., "50年代", "50—70年代" for 1950s–1970s)
        filtered_missing_y = []
        for y in missing_y:
            short_dec = y[2:] + "年代"
            if short_dec in ZH_BLOCKS[b["id"]] or (y[2:] + "—" in ZH_BLOCKS[b["id"]] and "年代" in ZH_BLOCKS[b["id"]]):
                continue
            filtered_missing_y.append(y)
        if filtered_missing_y:
            year_diffs.append({"block_id": b["id"], "missing_in_zh": filtered_missing_y})

        en_pcts = extract_percentages(b["en"])
        zh_pcts = extract_percentages(ZH_BLOCKS[b["id"]])
        missing_p = sorted(en_pcts - zh_pcts)
        if missing_p:
            pct_diffs.append({"block_id": b["id"], "missing_in_zh": missing_p})

        en_decs = extract_decimal_numbers(b["en"])
        zh_text = ZH_BLOCKS[b["id"]]
        zh_decs = extract_decimal_numbers(zh_text)
        missing_d = []
        for d in sorted(en_decs - zh_decs):
            conv = known_unit_conversions.get(d)
            if conv and conv in zh_text:
                continue
            missing_d.append(d)
        if missing_d:
            decimal_diffs.append({"block_id": b["id"], "missing_in_zh": missing_d})

    # Verify figure files
    figure_checks = []
    total_png_bytes = 0
    for fig in FIGURES:
        p = REPO_ROOT / fig["png_rel_from_repo"]
        assert p.is_file(), f"Missing SP-11C figure PNG: {p}"
        sz = p.stat().st_size
        total_png_bytes += sz
        figure_checks.append(
            {
                "id": fig["id"],
                "label_en": fig["label_en"],
                "label_zh": fig["label_zh"],
                "anchor_after_block": fig["anchor_after_block"],
                "png_path": fig["png_rel_from_repo"],
                "png_bytes": sz,
                "exists": True,
            }
        )

    # Verify [VERIFY] tag preservation between EN and ZH
    en_verify_count = sum(len(re.findall(r"\[VERIFY:[^\]]+\]", b["en"])) for b in translatable)
    zh_verify_count = sum(len(re.findall(r"\[VERIFY:[^\]]+\]", ZH_BLOCKS[b["id"]])) for b in translatable)
    assert en_verify_count == zh_verify_count, f"[VERIFY] tag mismatch in body: EN={en_verify_count} ZH={zh_verify_count}"

    refs = [b for b in blocks if b["id"] > ref_heading_id]
    en_sha256 = hashlib.sha256(EN_MANUSCRIPT.read_bytes()).hexdigest()

    return {
        "source_manuscript": "docs/MANUSCRIPT_v2_EN.md",
        "source_sha256": en_sha256,
        "total_parsed_blocks": len(blocks),
        "translatable_blocks_en": len(translatable),
        "translated_blocks_zh": len(ZH_BLOCKS),
        "block_parity_ok": len(translatable) == len(ZH_BLOCKS) and not missing_zh and not extra_zh,
        "counts_by_kind": counts_by_kind,
        "hr_blocks": sum(1 for b in blocks if b["kind"] == "hr"),
        "reference_heading_block_id": ref_heading_id,
        "references_count": len(refs),
        "table_checks": table_checks,
        "figure_checks": figure_checks,
        "total_embedded_png_bytes": total_png_bytes,
        "reading_aid_sections": len(READING_AID_ANCHORS),
        "body_verify_tags_en": en_verify_count,
        "body_verify_tags_zh": zh_verify_count,
        "year_diffs": year_diffs,
        "pct_diffs": pct_diffs,
        "decimal_diffs": decimal_diffs,
    }


def format_reading_aid_md(aid: dict[str, str]) -> str:
    return "\n".join(
        [
            "",
            f"> **{aid['title']}** *（独立阅读辅助，不属于论文原文或译文）*",
            ">",
            f"> - **章节功能：** {aid['function']}",
            f"> - **核心论断：** {aid['claims']}",
            f"> - **证据基础：** {aid['evidence']}",
            f"> - **与全文研究问题的关系：** {aid['rq_link']}",
            "",
        ]
    )


def format_figure_md(fig: dict) -> str:
    return "\n".join(
        [
            "",
            f"#### {fig['label_en']} / {fig['label_zh']}：{fig['title_zh']}",
            "",
            f"![{fig['label_en']}]({fig['png_rel_from_docs']})",
            "",
            f"**[EN Caption]** {fig['caption_en']}",
            "",
            f"**[ZH 图注]** {fig['caption_zh']}",
            "",
            f"> {fig['terms_zh']}",
            "",
        ]
    )


def build_bilingual_markdown(blocks: list[dict], ref_heading_id: int) -> str:
    figs_by_anchor: dict[int, list[dict]] = {}
    for fig in FIGURES:
        figs_by_anchor.setdefault(fig["anchor_after_block"], []).append(fig)

    out: list[str] = [
        "<!-- SP-12B Strict Bilingual Manuscript & Author Reading Edition -->",
        "<!-- Frozen Baseline: docs/MANUSCRIPT_v2_EN.md @ sp-11c-manuscript-refinement (237e1885246111934c767a6b6cae73a624e46056) -->",
        "",
        "> **作者阅读版说明（SP-12B Strict Bilingual Reading Edition）**  ",
        "> 本文档依据冻结英文稿 [`docs/MANUSCRIPT_v2_EN.md`](MANUSCRIPT_v2_EN.md)（基线提交 `237e1885246111934c767a6b6cae73a624e46056`）逐段严格生成，供作者通读与学术审校使用，**不属于新一轮论文修订**。  ",
        "> 1. **原文零改动**：所有英文标题、正文段落、列表项、表格、数据可得性声明、补充材料条目及全部 61 条参考文献均逐字保留，未作合并、删节或擅自修辞强化。  ",
        "> 2. **严格分离原则**：正文译文严格忠实于英文原文；各主要章节末尾以引用块标示的 **【阅读辅助】** 为独立导读内容，绝不混入译文。  ",
        "> 3. **配套文档**：统一术语表与导读见 [`SP-12B_TERMINOLOGY_AND_READING_GUIDE.md`](SP-12B_TERMINOLOGY_AND_READING_GUIDE.md)；完整性核验与原文疑点/勘误观察清单见 [`SP-12B_TRANSLATION_QC.md`](SP-12B_TRANSLATION_QC.md)；舒适长文离线网页版见 [`../outputs/sp12b/MANUSCRIPT_v2_READING_EDITION.html`](../outputs/sp12b/MANUSCRIPT_v2_READING_EDITION.html)。",
        "",
        "---",
        "",
    ]

    for b in blocks:
        bid = b["id"]
        kind = b["kind"]
        en = b["en"]

        if bid < ref_heading_id:
            if kind == "hr":
                out.append("---")
                out.append("")
                continue

            zh = ZH_BLOCKS[bid]

            if kind == "heading":
                out.append(en)
                out.append("")
                # Render Chinese heading cleanly on the next line in bold/sub-heading style so Markdown TOC stays clean
                zh_clean = zh.lstrip("#").strip()
                if b["level"] == 1:
                    out.append(f"### {zh_clean}")
                else:
                    out.append(f"**{zh_clean}**")
                out.append("")
            elif kind == "table":
                out.append("**[EN Table]**")
                out.append("")
                out.append(en)
                out.append("")
                out.append("**[ZH 中文对照表]**")
                out.append("")
                out.append(zh)
                out.append("")
            elif kind == "list_item":
                prefix_indent = "   " if b.get("indent", 0) >= 2 else ""
                out.append(f"{prefix_indent}{en}")
                out.append(f"{prefix_indent}  > **[ZH]** {re.sub(r'^([-*]|\\d+\\.)\\s+', '', zh)}")
                out.append("")
            else:
                # paragraph
                out.append(en)
                out.append("")
                out.append(f"**[ZH]** {zh}")
                out.append("")

            # Embed figures anchored after this block
            for fig in figs_by_anchor.get(bid, []):
                out.append(format_figure_md(fig))

            # Append strictly separated section-end Reading Aid
            if bid in READING_AID_ANCHORS:
                aid = READING_AIDS[READING_AID_ANCHORS[bid]]
                out.append(format_reading_aid_md(aid))

        elif bid == ref_heading_id:
            out.append(en)
            out.append("")
            out.append("**参考文献（References — 保留英文原文完整学术著录格式，共 61 条）**")
            out.append("")
        else:
            out.append(en)

    out.append("")
    return "\n".join(out)


def build_self_contained_html(blocks: list[dict], ref_heading_id: int) -> str:
    """Build a calm, book-like, 100% self-contained single-file HTML reading edition with Base64 PNGs."""
    figs_by_anchor: dict[int, list[dict]] = {}
    for fig in FIGURES:
        figs_by_anchor.setdefault(fig["anchor_after_block"], []).append(fig)

    # Pre-encode all 8 SP-11C PNGs as Base64
    b64_map: dict[str, str] = {}
    for fig in FIGURES:
        p = REPO_ROOT / fig["png_rel_from_repo"]
        b64_map[fig["id"]] = base64.b64encode(p.read_bytes()).decode("ascii")

    toc_items: list[tuple[str, str, int]] = []
    body_parts: list[str] = []

    def make_slug(bid: int, text: str) -> str:
        clean = re.sub(r"[^a-zA-Z0-9]+", "-", text.lower()).strip("-")
        return f"sec-{bid}-{clean[:40]}"

    def render_reading_aid_html(aid: dict[str, str]) -> str:
        return (
            '<aside class="reading-aid" aria-label="Reading Aid">'
            '<div class="aid-header">'
            f'<span class="aid-title">{html.escape(aid["title"])}</span>'
            '<span class="aid-badge">独立阅读辅助 · 非原文翻译</span>'
            "</div>"
            '<dl class="aid-grid">'
            f'<dt>章节功能</dt><dd>{inline_md_to_html(aid["function"])}</dd>'
            f'<dt>核心论断</dt><dd>{inline_md_to_html(aid["claims"])}</dd>'
            f'<dt>证据基础</dt><dd>{inline_md_to_html(aid["evidence"])}</dd>'
            f'<dt>与研究问题关系</dt><dd>{inline_md_to_html(aid["rq_link"])}</dd>'
            "</dl>"
            "</aside>"
        )

    def render_figure_html(fig: dict) -> str:
        data_uri = f"data:image/png;base64,{b64_map[fig['id']]}"
        return (
            f'<figure class="paper-figure" id="{fig["id"]}">'
            f'<div class="fig-header">{html.escape(fig["label_en"])} / {html.escape(fig["label_zh"])} · {html.escape(fig["title_zh"])}</div>'
            f'<div class="fig-img-wrap">'
            f'<img src="{data_uri}" alt="{html.escape(fig["label_en"])}" loading="lazy" onclick="openLightbox(this)" title="点击放大查看高清原图">'
            f'<div class="fig-zoom-hint">点击图片可全屏放大查看细节（SP-11C 450 DPI 渲染原图）</div>'
            f"</div>"
            f"<figcaption>"
            f'<div class="cap-en lang-en"><span class="cap-tag">EN</span> {inline_md_to_html(fig["caption_en"])}</div>'
            f'<div class="cap-zh lang-zh"><span class="cap-tag">ZH</span> {inline_md_to_html(fig["caption_zh"])}</div>'
            f'<div class="fig-terms">{inline_md_to_html(fig["terms_zh"])}</div>'
            f"</figcaption>"
            f"</figure>"
        )

    in_ref_list = False
    for b in blocks:
        bid = b["id"]
        kind = b["kind"]
        en = b["en"]

        if bid < ref_heading_id:
            if kind == "hr":
                body_parts.append('<hr class="section-rule">')
                continue

            zh = ZH_BLOCKS[bid]

            if kind == "heading":
                lvl = b["level"]
                en_clean = en.lstrip("#").strip()
                zh_clean = zh.lstrip("#").strip()
                slug = make_slug(bid, en_clean)
                if lvl in (2, 3):
                    toc_items.append((slug, zh_clean, lvl))
                if lvl == 1:
                    body_parts.append(
                        f'<header class="paper-title-block" id="{slug}">'
                        f'<div class="edition-kicker">SP-12B · Strict Bilingual Author Reading Edition · Manuscript v2 (Frozen Baseline)</div>'
                        f'<h1 class="title-en lang-en">{inline_md_to_html(en_clean)}</h1>'
                        f'<div class="title-zh lang-zh">{inline_md_to_html(zh_clean)}</div>'
                        f"</header>"
                    )
                else:
                    tag = f"h{min(lvl, 4)}"
                    body_parts.append(
                        f'<div class="heading-pair heading-l{lvl}" id="{slug}">'
                        f'<{tag} class="h-en lang-en">{inline_md_to_html(en_clean)}</{tag}>'
                        f'<div class="h-zh lang-zh">{inline_md_to_html(zh_clean)}</div>'
                        f"</div>"
                    )
            elif kind == "table":
                body_parts.append(
                    '<div class="table-bilingual-block">'
                    f'<div class="lang-en">{render_table_html(en, "tbl-en", "Original English Table")}</div>'
                    f'<div class="lang-zh">{render_table_html(zh, "tbl-zh", "中文对照表")}</div>'
                    "</div>"
                )
            elif kind == "list_item":
                indent_cls = " nested-item" if b.get("indent", 0) >= 2 else ""
                m_en = re.match(r"^([-*]|\d+\.)\s+(.*)$", en)
                marker = m_en.group(1) if m_en else "•"
                en_body = m_en.group(2) if m_en else en
                zh_body = re.sub(r"^([-*]|\d+\.)\s+", "", zh)
                body_parts.append(
                    f'<div class="bilingual-item{indent_cls}" data-block="{bid:03d}">'
                    f'<div class="item-marker">{html.escape(marker)}</div>'
                    f'<div class="item-body">'
                    f'<div class="en-text lang-en">{inline_md_to_html(en_body)}</div>'
                    f'<div class="zh-text lang-zh">{inline_md_to_html(zh_body)}</div>'
                    f"</div>"
                    f"</div>"
                )
            else:
                # paragraph
                extra_cls = " author-placeholder" if bid == 2 else (" keywords-block" if bid == 7 else "")
                if en.startswith("**Table ") and en.endswith("**"):
                    extra_cls = " table-caption-pair"
                body_parts.append(
                    f'<div class="bilingual-para{extra_cls}" data-block="{bid:03d}">'
                    f'<p class="en-text lang-en">{inline_md_to_html(en)}</p>'
                    f'<p class="zh-text lang-zh">{inline_md_to_html(zh)}</p>'
                    f"</div>"
                )

            # Figures anchored after this block
            for fig in figs_by_anchor.get(bid, []):
                body_parts.append(render_figure_html(fig))

            # Reading aid anchored at end of major section
            if bid in READING_AID_ANCHORS:
                body_parts.append(render_reading_aid_html(READING_AIDS[READING_AID_ANCHORS[bid]]))

        elif bid == ref_heading_id:
            slug = "sec-references"
            toc_items.append((slug, "参考文献（References, 61条）", 2))
            body_parts.append(
                f'<div class="heading-pair heading-l2" id="{slug}">'
                f'<h2 class="h-en">References</h2>'
                f'<div class="h-zh">参考文献（保留英文原文完整著录，共 61 条）</div>'
                f"</div>"
                f'<ol class="references-list">'
            )
            in_ref_list = True
        else:
            ref_text = re.sub(r"^[-*]\s+", "", en)
            body_parts.append(f"<li>{inline_md_to_html(ref_text)}</li>")

    if in_ref_list:
        body_parts.append("</ol>")

    toc_html = "\n".join(
        f'<a class="toc-link toc-l{lvl}" href="#{slug}">{html.escape(label)}</a>'
        for slug, label, lvl in toc_items
    )

    fig_jumps = " · ".join(
        f'<a href="#{f["id"]}">{html.escape(f["label_zh"])}</a>' for f in FIGURES
    )

    html_doc = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Manuscript v2 — 中英对照作者阅读版（Taihu Basin Polder WM–WG）</title>
  <style>
    :root {{
      --bg-canvas: #f6f4ef;
      --bg-paper: #ffffff;
      --bg-zh: #f9fafb;
      --bg-aid: #f3f7f4;
      --border-aid: #8fb19b;
      --border-soft: #e3dfd7;
      --ink-main: #1f2933;
      --ink-en: #24303c;
      --ink-zh: #1c242b;
      --ink-muted: #5c6873;
      --accent: #2c5282;
      --accent-soft: #ebf2fa;
      --verify-bg: #fff3cd;
      --verify-ink: #856404;
      --font-en: Georgia, "Times New Roman", "Noto Serif", serif;
      --font-zh: "PingFang SC", "Microsoft YaHei", "Noto Sans SC", "Source Han Sans SC", -apple-system, BlinkMacSystemFont, sans-serif;
      --font-mono: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
    }}
    * {{ box-sizing: border-box; }}
    html {{ scroll-behavior: smooth; }}
    body {{
      margin: 0;
      background: var(--bg-canvas);
      color: var(--ink-main);
      font-family: var(--font-zh);
      font-size: 16px;
      line-height: 1.75;
      -webkit-font-smoothing: antialiased;
    }}
    /* Minimal calm top control bar */
    .top-bar {{
      position: sticky;
      top: 0;
      z-index: 50;
      background: rgba(250, 249, 245, 0.96);
      backdrop-filter: blur(6px);
      border-bottom: 1px solid var(--border-soft);
      padding: 10px 20px;
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
    }}
    .top-brand {{
      font-size: 14px;
      font-weight: 600;
      color: var(--ink-main);
      letter-spacing: 0.01em;
    }}
    .top-brand span {{
      font-weight: 400;
      color: var(--ink-muted);
      margin-left: 8px;
      font-size: 12.5px;
    }}
    .controls {{
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 6px;
    }}
    .ctrl-btn {{
      border: 1px solid var(--border-soft);
      background: #fff;
      color: var(--ink-main);
      padding: 5px 11px;
      border-radius: 6px;
      font-size: 13px;
      cursor: pointer;
      font-family: var(--font-zh);
      transition: background 0.15s, border-color 0.15s;
    }}
    .ctrl-btn:hover {{ background: var(--accent-soft); border-color: #b6cce4; }}
    .ctrl-btn.active {{
      background: var(--accent);
      color: #fff;
      border-color: var(--accent);
    }}
    /* Layout */
    .layout {{
      max-width: 1260px;
      margin: 0 auto;
      display: grid;
      grid-template-columns: 260px minmax(0, 1fr);
      gap: 28px;
      padding: 24px 20px 64px;
      align-items: start;
    }}
    .sidebar {{
      position: sticky;
      top: 66px;
      max-height: calc(100vh - 86px);
      overflow-y: auto;
      background: rgba(255, 255, 255, 0.82);
      border: 1px solid var(--border-soft);
      border-radius: 10px;
      padding: 14px 14px 18px;
    }}
    .sidebar-title {{
      font-size: 12px;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.06em;
      color: var(--ink-muted);
      margin-bottom: 8px;
      padding-bottom: 6px;
      border-bottom: 1px solid var(--border-soft);
    }}
    .toc-link {{
      display: block;
      text-decoration: none;
      color: var(--ink-main);
      font-size: 13px;
      line-height: 1.45;
      padding: 4px 6px;
      border-radius: 5px;
    }}
    .toc-link:hover {{ background: var(--accent-soft); color: var(--accent); }}
    .toc-l2 {{ font-weight: 600; margin-top: 4px; }}
    .toc-l3 {{ padding-left: 16px; color: var(--ink-muted); font-size: 12.5px; }}
    .fig-quick-nav {{
      margin-top: 12px;
      padding-top: 10px;
      border-top: 1px solid var(--border-soft);
      font-size: 12px;
      color: var(--ink-muted);
      line-height: 1.7;
    }}
    .fig-quick-nav a {{ color: var(--accent); text-decoration: none; }}
    .fig-quick-nav a:hover {{ text-decoration: underline; }}

    /* Paper body */
    .paper {{
      background: var(--bg-paper);
      border: 1px solid var(--border-soft);
      border-radius: 12px;
      padding: 44px 52px 60px;
      box-shadow: 0 2px 14px rgba(31, 41, 51, 0.04);
      max-width: 920px;
    }}
    .reader-banner {{
      background: #f8f6f1;
      border: 1px solid #e5dfd2;
      border-left: 4px solid var(--accent);
      border-radius: 6px;
      padding: 12px 16px;
      font-size: 13.5px;
      color: var(--ink-muted);
      margin-bottom: 28px;
    }}
    .reader-banner strong {{ color: var(--ink-main); }}
    .paper-title-block {{ margin-bottom: 22px; }}
    .edition-kicker {{
      font-size: 12px;
      color: var(--accent);
      font-weight: 600;
      letter-spacing: 0.04em;
      text-transform: uppercase;
      margin-bottom: 10px;
    }}
    .title-en {{
      font-family: var(--font-en);
      font-size: 27px;
      line-height: 1.32;
      margin: 0 0 10px;
      color: var(--ink-en);
      font-weight: 700;
    }}
    .title-zh {{
      font-size: 20px;
      line-height: 1.45;
      font-weight: 600;
      color: var(--ink-zh);
      padding-left: 12px;
      border-left: 3px solid var(--accent);
    }}
    .heading-pair {{ margin: 30px 0 14px; scroll-margin-top: 72px; }}
    .heading-l2 .h-en {{
      font-family: var(--font-en);
      font-size: 21px;
      margin: 0 0 4px;
      color: var(--ink-en);
      border-bottom: 1px solid var(--border-soft);
      padding-bottom: 4px;
    }}
    .heading-l2 .h-zh {{ font-size: 16.5px; font-weight: 600; color: var(--accent); margin-top: 4px; }}
    .heading-l3 .h-en {{ font-family: var(--font-en); font-size: 17.5px; margin: 0 0 2px; color: var(--ink-en); }}
    .heading-l3 .h-zh {{ font-size: 15px; font-weight: 600; color: #365373; }}
    .heading-l4 .h-en {{ font-family: var(--font-en); font-size: 16px; margin: 0 0 2px; color: var(--ink-en); }}
    .heading-l4 .h-zh {{ font-size: 14.5px; font-weight: 600; color: #46607a; }}

    .bilingual-para {{
      margin: 0 0 18px;
      padding-bottom: 14px;
      border-bottom: 1px dashed #ece8e0;
    }}
    .bilingual-para:last-child {{ border-bottom: none; }}
    .en-text {{
      font-family: var(--font-en);
      font-size: 16px;
      line-height: 1.68;
      color: var(--ink-en);
      margin: 0 0 8px;
    }}
    .zh-text {{
      font-family: var(--font-zh);
      font-size: 15.5px;
      line-height: 1.82;
      color: var(--ink-zh);
      background: var(--bg-zh);
      border-left: 3px solid #cbd5e1;
      padding: 8px 13px;
      border-radius: 0 6px 6px 0;
      margin: 0;
    }}
    .author-placeholder .en-text, .author-placeholder .zh-text {{
      font-size: 14px;
      color: var(--ink-muted);
    }}
    .keywords-block .en-text, .keywords-block .zh-text {{
      font-size: 14.5px;
    }}
    .table-caption-pair {{
      border-bottom: none;
      margin: 22px 0 8px;
      padding-bottom: 0;
    }}
    .table-caption-pair .zh-text {{
      background: transparent;
      border-left: 3px solid var(--accent);
      padding: 3px 10px;
      font-size: 14.5px;
    }}

    /* List items */
    .bilingual-item {{
      display: flex;
      gap: 10px;
      margin: 0 0 14px;
      padding-bottom: 10px;
      border-bottom: 1px dashed #f0ece4;
    }}
    .bilingual-item.nested-item {{
      margin-left: 26px;
      padding-left: 10px;
      border-left: 2px solid #e2e8f0;
    }}
    .item-marker {{
      flex: 0 0 auto;
      min-width: 20px;
      font-weight: 700;
      color: var(--accent);
      font-family: var(--font-en);
      padding-top: 2px;
    }}
    .item-body {{ flex: 1 1 auto; min-width: 0; }}

    /* Tables */
    .table-bilingual-block {{ margin: 8px 0 26px; }}
    .table-wrap {{
      overflow-x: auto;
      margin-bottom: 14px;
      border: 1px solid var(--border-soft);
      border-radius: 8px;
      background: #fff;
    }}
    .table-lang-badge {{
      font-size: 12px;
      font-weight: 600;
      color: var(--ink-muted);
      background: #f5f3ee;
      padding: 5px 12px;
      border-bottom: 1px solid var(--border-soft);
    }}
    table {{
      width: 100%;
      border-collapse: collapse;
      font-size: 13.5px;
      line-height: 1.55;
    }}
    .tbl-en table {{ font-family: var(--font-en); }}
    .tbl-zh table {{ font-family: var(--font-zh); }}
    th, td {{
      padding: 9px 11px;
      border-bottom: 1px solid #eae6de;
      vertical-align: top;
      text-align: left;
    }}
    thead th {{
      background: #f8f9fb;
      font-weight: 700;
      color: var(--ink-main);
      border-bottom: 2px solid #d7dde5;
    }}
    tbody tr:nth-child(even) {{ background: #fcfcfa; }}

    /* Figures */
    .paper-figure {{
      margin: 26px 0 30px;
      border: 1px solid var(--border-soft);
      border-radius: 10px;
      background: #fdfcf9;
      overflow: hidden;
      scroll-margin-top: 72px;
    }}
    .fig-header {{
      background: #f2efe9;
      padding: 8px 16px;
      font-size: 13.5px;
      font-weight: 600;
      color: var(--ink-main);
      border-bottom: 1px solid var(--border-soft);
    }}
    .fig-img-wrap {{
      background: #ffffff;
      padding: 14px 14px 8px;
      text-align: center;
    }}
    .fig-img-wrap img {{
      max-width: 100%;
      height: auto;
      display: block;
      margin: 0 auto;
      cursor: zoom-in;
      border-radius: 4px;
    }}
    .fig-zoom-hint {{
      font-size: 11.5px;
      color: var(--ink-muted);
      margin-top: 6px;
    }}
    .paper-figure figcaption {{
      padding: 14px 18px 16px;
      border-top: 1px solid var(--border-soft);
    }}
    .cap-en {{
      font-family: var(--font-en);
      font-size: 13.8px;
      line-height: 1.6;
      color: var(--ink-en);
      margin-bottom: 10px;
    }}
    .cap-zh {{
      font-size: 13.8px;
      line-height: 1.72;
      color: var(--ink-zh);
      background: #f6f8fa;
      padding: 8px 11px;
      border-radius: 6px;
      margin-bottom: 8px;
    }}
    .cap-tag {{
      display: inline-block;
      font-family: var(--font-mono);
      font-size: 11px;
      font-weight: 700;
      padding: 1px 5px;
      border-radius: 4px;
      background: #e2e8f0;
      color: #334155;
      margin-right: 4px;
    }}
    .fig-terms {{
      font-size: 12.8px;
      line-height: 1.65;
      color: var(--ink-muted);
      border-top: 1px dashed var(--border-soft);
      padding-top: 8px;
    }}

    /* Strictly separated Reading Aid box */
    .reading-aid {{
      margin: 26px 0 22px;
      background: var(--bg-aid);
      border: 1px solid #c9dcd0;
      border-left: 4px solid var(--border-aid);
      border-radius: 8px;
      padding: 16px 20px;
    }}
    .aid-header {{
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      margin-bottom: 10px;
      padding-bottom: 8px;
      border-bottom: 1px solid #d5e5db;
    }}
    .aid-title {{ font-size: 15px; font-weight: 700; color: #244734; }}
    .aid-badge {{
      font-size: 11.5px;
      background: #dcebe1;
      color: #234935;
      padding: 2px 8px;
      border-radius: 999px;
      font-weight: 600;
    }}
    .aid-grid {{
      margin: 0;
      display: grid;
      grid-template-columns: 110px minmax(0, 1fr);
      gap: 8px 14px;
      font-size: 14px;
      line-height: 1.7;
    }}
    .aid-grid dt {{ font-weight: 700; color: #2a523c; }}
    .aid-grid dd {{ margin: 0; color: #24342b; }}

    .section-rule {{
      border: 0;
      border-top: 1px solid var(--border-soft);
      margin: 30px 0;
    }}
    .verify-tag {{
      background: var(--verify-bg);
      color: var(--verify-ink);
      font-family: var(--font-mono);
      font-size: 0.85em;
      padding: 1px 5px;
      border-radius: 4px;
    }}
    code {{
      font-family: var(--font-mono);
      font-size: 0.88em;
      background: #f1f3f5;
      padding: 1px 4px;
      border-radius: 3px;
    }}
    .references-list {{
      font-family: var(--font-en);
      font-size: 13.8px;
      line-height: 1.62;
      padding-left: 24px;
      color: var(--ink-en);
    }}
    .references-list li {{ margin-bottom: 8px; }}
    .references-list a {{ color: var(--accent); word-break: break-all; }}

    /* View modes */
    body.mode-zh .lang-en {{ display: none !important; }}
    body.mode-en .lang-zh {{ display: none !important; }}
    body.hide-aids .reading-aid {{ display: none !important; }}

    /* Lightbox */
    .lightbox {{
      display: none;
      position: fixed;
      inset: 0;
      z-index: 200;
      background: rgba(15, 23, 42, 0.88);
      padding: 24px;
      align-items: center;
      justify-content: center;
      cursor: zoom-out;
    }}
    .lightbox.open {{ display: flex; }}
    .lightbox img {{
      max-width: 96vw;
      max-height: 92vh;
      background: #fff;
      padding: 8px;
      border-radius: 6px;
      box-shadow: 0 12px 40px rgba(0, 0, 0, 0.45);
    }}

    @media (max-width: 980px) {{
      .layout {{ grid-template-columns: 1fr; padding: 14px; }}
      .sidebar {{ position: static; max-height: none; }}
      .paper {{ padding: 24px 20px 40px; }}
      .aid-grid {{ grid-template-columns: 1fr; gap: 4px; }}
    }}
    @media print {{
      .top-bar, .sidebar, .fig-zoom-hint, .lightbox {{ display: none !important; }}
      body {{ background: #fff; }}
      .layout {{ display: block; padding: 0; }}
      .paper {{ border: none; box-shadow: none; padding: 0; max-width: 100%; }}
      .paper-figure, .reading-aid {{ break-inside: avoid; }}
    }}
  </style>
</head>
<body>
  <div class="top-bar">
    <div class="top-brand">
      Manuscript v2 · 严格中英对照作者阅读版
      <span>基线：sp-11c-manuscript-refinement (237e1885) · 离线自包含</span>
    </div>
    <div class="controls" role="toolbar" aria-label="阅读模式切换">
      <button class="ctrl-btn active" id="btn-bi" onclick="setMode('bi')">中英对照</button>
      <button class="ctrl-btn" id="btn-zh" onclick="setMode('zh')">仅看中文</button>
      <button class="ctrl-btn" id="btn-en" onclick="setMode('en')">仅看英文</button>
      <button class="ctrl-btn active" id="btn-aids" onclick="toggleAids()">阅读辅助：开</button>
    </div>
  </div>

  <div class="layout">
    <nav class="sidebar" aria-label="目录导航">
      <div class="sidebar-title">章节目录 / Contents</div>
      {toc_html}
      <div class="fig-quick-nav">
        <strong>图件直达：</strong><br>
        {fig_jumps}
      </div>
    </nav>

    <main class="paper">
      <div class="reader-banner">
        <strong>阅读说明：</strong>本页面由冻结英文稿 <code>docs/MANUSCRIPT_v2_EN.md</code> 逐段自动装配生成，<strong>未改动任何英文原文、数字、引用或限定条件</strong>；全部 8 张 SP-11C 出版级高清图件已内嵌为离线 Base64 图像（点击可放大）。绿色边框的<strong>【阅读辅助】</strong>块严格独立于译文之外；如欲查阅术语表或原文疑点勘误清单，请参见仓库 <code>docs/SP-12B_TERMINOLOGY_AND_READING_GUIDE.md</code> 与 <code>docs/SP-12B_TRANSLATION_QC.md</code>。
      </div>
      {"".join(body_parts)}
    </main>
  </div>

  <div class="lightbox" id="lightbox" onclick="closeLightbox()" role="dialog" aria-label="高清图件预览">
    <img id="lightbox-img" src="" alt="">
  </div>

  <script>
    function setMode(mode) {{
      document.body.classList.remove('mode-zh', 'mode-en');
      if (mode === 'zh') document.body.classList.add('mode-zh');
      if (mode === 'en') document.body.classList.add('mode-en');
      ['bi', 'zh', 'en'].forEach(function(m) {{
        document.getElementById('btn-' + m).classList.toggle('active', m === mode);
      }});
    }}
    function toggleAids() {{
      var hidden = document.body.classList.toggle('hide-aids');
      var btn = document.getElementById('btn-aids');
      btn.classList.toggle('active', !hidden);
      btn.textContent = hidden ? '阅读辅助：关' : '阅读辅助：开';
    }}
    function openLightbox(img) {{
      var lb = document.getElementById('lightbox');
      var lbImg = document.getElementById('lightbox-img');
      lbImg.src = img.src;
      lbImg.alt = img.alt;
      lb.classList.add('open');
    }}
    function closeLightbox() {{
      document.getElementById('lightbox').classList.remove('open');
    }}
    document.addEventListener('keydown', function(e) {{
      if (e.key === 'Escape') closeLightbox();
    }});
  </script>
</body>
</html>
"""
    return html_doc


def main() -> None:
    md_text = EN_MANUSCRIPT.read_text(encoding="utf-8")
    _, blocks = parse_manuscript_blocks(md_text)

    ref_heading_id = next(
        b["id"] for b in blocks if b["kind"] == "heading" and b["en"] == "## References"
    )
    qc = run_qc_checks(blocks, ref_heading_id)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    bilingual_md = build_bilingual_markdown(blocks, ref_heading_id)
    OUT_MD.write_text(bilingual_md, encoding="utf-8")

    html_out = build_self_contained_html(blocks, ref_heading_id)
    OUT_HTML.write_text(html_out, encoding="utf-8")

    qc["bilingual_md_bytes"] = OUT_MD.stat().st_size
    qc["reading_edition_html_bytes"] = OUT_HTML.stat().st_size
    OUT_QC.write_text(json.dumps(qc, ensure_ascii=False, indent=2), encoding="utf-8")

    print("SP-12B build complete.")
    print(f"  Translatable blocks EN/ZH : {qc['translatable_blocks_en']} / {qc['translated_blocks_zh']} (parity={qc['block_parity_ok']})")
    print(f"  Counts by kind            : {qc['counts_by_kind']}")
    print(f"  Tables verified           : {len(qc['table_checks'])} (all row/col parity OK)")
    print(f"  Figures embedded          : {len(qc['figure_checks'])} ({qc['total_embedded_png_bytes']/1024/1024:.2f} MB raw PNGs)")
    print(f"  Reading Aid blocks        : {qc['reading_aid_sections']}")
    print(f"  References preserved      : {qc['references_count']}")
    print(f"  Body [VERIFY] tags EN/ZH  : {qc['body_verify_tags_en']} / {qc['body_verify_tags_zh']}")
    print(f"  Year diffs                : {qc['year_diffs']}")
    print(f"  Pct diffs                 : {qc['pct_diffs']}")
    print(f"  Decimal diffs             : {qc['decimal_diffs']}")
    print(f"  Bilingual MD size         : {qc['bilingual_md_bytes']/1024:.1f} KB -> {OUT_MD}")
    print(f"  Self-contained HTML size  : {qc['reading_edition_html_bytes']/1024/1024:.2f} MB -> {OUT_HTML}")


if __name__ == "__main__":
    main()
