"""SP-14A Builder: Strict Bilingual Edition (MD + HTML), Reading Guide HTML, Stable Local Verification Workbench, and QC Metrics."""
from __future__ import annotations

import base64
import csv
import html
import json
import re
import shutil
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "scripts" / "sp14a"))

from zh_translations_part1 import ZH_BLOCKS_PART1
from zh_translations_part2 import ZH_BLOCKS_PART2

ZH_ALL: dict[int, str | list[list[str]]] = {**ZH_BLOCKS_PART1, **ZH_BLOCKS_PART2}

OUT_SP14A = REPO_ROOT / "outputs" / "sp14a"
OUT_SP14A.mkdir(parents=True, exist_ok=True)

LOCAL_STABLE_DIR = Path(r"E:\RISILIENCE RESEARCH desktop\SPAPER\SP14A_Author_Verification_Workbench")
LOCAL_ASSETS_DIR = LOCAL_STABLE_DIR / "assets"
LOCAL_STABLE_DIR.mkdir(parents=True, exist_ok=True)
LOCAL_ASSETS_DIR.mkdir(parents=True, exist_ok=True)

SCRATCH_PACK_DIR = Path(r"C:\Users\tmpph\.gemini\antigravity\brain\cbe42285-3d3f-44d4-9faf-6f87a4d1f6b6\scratch\sp13b_author_verification_pack")
RAW_GAZ_DIR = Path(r"G:\其他计算机\我的笔记本电脑\A历史地理韧性课题\水政策小论文\原始资料库（SP-07）\01_历史志书与工程资料")

FIG_MAP = {
    "Fig. 1": ("fig1_study_area.png", "图 1 导读：全部历史核心案例位于太湖东部平原（乡镇质心近似定位，非实测圩界），行政界线仅作方位参照。"),
    "Fig. 2": ("fig2_historical_evolution.png", "图 2 导读：上下双轨分别展示水管理（WM）与水治理（WG）；横向为示意阶段而非等距时间轴，底部色带标示史料颗粒度。"),
    "Fig. 3": ("fig3_regional_transformation.png", "图 3 导读：A（全流域）、B（分辖区历史）、C（上海 2035 规划）各自独立统计，阅读时不可跨子图拼接。"),
    "Fig. 4": ("fig4_jiangping_event.png", "图 4 导读：顶部虚线框将 7.1 km 青昆区域大堤（>80 万）与江平主体工程（744.6 万）清晰分列；右侧明确标注 2000 年底档案截断。"),
    "Fig. 5": ("fig5_cross_case_profiles.png", "图 5 导读：全稿最核心定量图——B2 显示胜西国有跃进站虽仅占站数 20.0% 却占电动功率 33.2%；C2 显示周市名义成本趋同与每亩耗电差值背离并存。"),
    "Fig. 6": ("fig6_historical_wm_wg_synthesis.png", "图 6 导读：覆盖 18 条历史不重复关系（26 行）；灰色虚线框表示档案未载而非制度适配低下，第 8 行青浦失管已标明为跨县证据。"),
    "Fig. 7": ("fig7_contemporary_mechanisms.png", "图 7 导读：按实现状态由上而下分层，防止将规划、推荐性导则或未到期合同混同为已执行绩效；第 7 行单列候选与未归档官方预案。"),
    "Fig. 8": ("fig8_baihe_nested_governance.png", "图 8 导读：基于白鹤 2026 年官方 PDF 呈示“青松一级→江平二级(3.00m)→人字三级(2.8m)”嵌套、花桥跨省联防及四份文件下江平面积变化。"),
    "Fig. S1": ("figs1_external_hydrodynamic_model.png", "图 S1 导读：据刘克强、蔡文婷（2023，表 1）重绘的外部水动力模型日均最高水位上涨情景，作为全流域排水外部性的独立背景。"),
}


def parse_manuscript_blocks(md_text: str) -> list[tuple[str, object]]:
    fence = "`" * 3
    lines = md_text.splitlines()
    blocks: list[tuple[str, object]] = []
    i = 0
    while i < len(lines):
        s = lines[i].strip()
        if not s or s == "---" or s == fence:
            i += 1
            continue
        if s.startswith("|"):
            tbl = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                tbl.append(lines[i].strip())
                i += 1
            blocks.append(("TABLE", tbl))
            continue
        blocks.append(("LINE", s))
        i += 1
    return blocks


def parse_md_table(tbl_lines: list[str]) -> list[list[str]]:
    rows = []
    for idx, line in enumerate(tbl_lines):
        if idx == 1 and re.match(r"^\|[\s:\-|]+\|$", line):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        rows.append(cells)
    return rows


def md_inline_to_html(text: str) -> str:
    esc = html.escape(text)
    esc = re.sub(r"`([^`]+)`", r"<code>\1</code>", esc)
    esc = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", esc)
    esc = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", esc)
    esc = re.sub(r"(https?://[^\s<)\]]+)", r'<a href="\1" target="_blank" rel="noopener">\1</a>', esc)
    return esc


def img_to_data_uri(img_path: Path) -> str:
    b64 = base64.b64encode(img_path.read_bytes()).decode("ascii")
    return f"data:image/png;base64,{b64}"


# =============================================================================
# 1. BUILD STRICT BILINGUAL MARKDOWN + HTML READING EDITION
# =============================================================================
def build_bilingual_editions() -> dict:
    en_path = REPO_ROOT / "docs" / "MANUSCRIPT_v3.1_EN.md"
    en_text = en_path.read_text(encoding="utf-8")
    blocks = parse_manuscript_blocks(en_text)

    ref_idx = next(idx for idx, (k, v) in enumerate(blocks) if v == "## References")
    assert ref_idx == 164, f"Expected References at B164, got B{ref_idx}"
    ref_blocks = blocks[ref_idx + 1 :]
    assert len(ref_blocks) == 63, f"Expected 63 references, got {len(ref_blocks)}"

    # Verify 100% 1:1 coverage for every block B000..B164
    for idx in range(ref_idx + 1):
        assert idx in ZH_ALL, f"Missing Chinese translation for block B{idx:03d}"

    md_out: list[str] = [
        "<!-- SP-14A Strict Bilingual Manuscript v3.1 (1:1 English–Chinese; docs/MANUSCRIPT_v3.1_EN.md preserved unmodified) -->",
        "",
    ]

    toc_items: list[tuple[str, str, str, int]] = []
    html_parts: list[str] = []

    en_para_count = 0
    zh_para_count = 0
    table_checks: list[dict] = []
    embedded_figs: list[str] = []

    fig_dir = REPO_ROOT / "outputs" / "sp13c" / "figures"

    for idx in range(ref_idx + 1):
        kind, val = blocks[idx]
        zh_val = ZH_ALL[idx]

        if kind == "TABLE":
            en_rows = parse_md_table(val)  # type: ignore[arg-type]
            zh_rows = zh_val
            assert isinstance(zh_rows, list), f"Table B{idx:03d} translation must be list"
            assert len(en_rows) == len(zh_rows), f"Table B{idx:03d} row mismatch: {len(en_rows)} vs {len(zh_rows)}"
            for r_i, (er, zr) in enumerate(zip(en_rows, zh_rows)):
                assert len(er) == len(zr), f"Table B{idx:03d} row {r_i} col mismatch: {len(er)} vs {len(zr)}"
            table_checks.append({"block_id": f"B{idx:03d}", "rows": len(en_rows), "cols": len(en_rows[0])})

            # Markdown output: EN table then ZH table strictly preserved
            md_out.append("#### English Table")
            md_out.extend(val)  # type: ignore[arg-type]
            md_out.append("")
            md_out.append("#### 中文对照表")
            md_out.append("| " + " | ".join(zh_rows[0]) + " |")
            md_out.append("| " + " | ".join(":---" for _ in zh_rows[0]) + " |")
            for zr in zh_rows[1:]:
                md_out.append("| " + " | ".join(zr) + " |")
            md_out.append("")

            # HTML bilingual cell-by-cell table
            th_html = "".join(
                f"<th><div class='en-cell'>{md_inline_to_html(ec)}</div><div class='zh-cell'>{md_inline_to_html(zc)}</div></th>"
                for ec, zc in zip(en_rows[0], zh_rows[0])
            )
            body_rows_html = []
            for er, zr in zip(en_rows[1:], zh_rows[1:]):
                tds = "".join(
                    f"<td><div class='en-cell'>{md_inline_to_html(ec)}</div><div class='zh-cell'>{md_inline_to_html(zc)}</div></td>"
                    for ec, zc in zip(er, zr)
                )
                body_rows_html.append(f"<tr>{tds}</tr>")
            html_parts.append(
                f"<div class='tbl-wrap'><table class='bi-table'><thead><tr>{th_html}</tr></thead><tbody>{''.join(body_rows_html)}</tbody></table></div>"
            )
            continue

        en_s = str(val)
        zh_s = str(zh_val)

        # Headings
        if en_s.startswith("#"):
            lvl = len(en_s) - len(en_s.lstrip("#"))
            en_title = en_s.lstrip("#").strip()
            zh_title = zh_s.lstrip("#").strip()
            sec_id = f"sec-{idx:03d}"
            if lvl in (2, 3, 4):
                toc_items.append((sec_id, en_title, zh_title, lvl))
            md_out.append(en_s)
            md_out.append(zh_s)
            md_out.append("")
            tag = f"h{min(lvl, 4)}"
            html_parts.append(
                f"<{tag} id='{sec_id}' class='sec-heading lvl-{lvl}'>"
                f"<span class='en-h'>{md_inline_to_html(en_title)}</span>"
                f"<span class='zh-h'>{md_inline_to_html(zh_title)}</span>"
                f"</{tag}>"
            )
            continue

        # Figure insertion markers -> embed real SP-13C PNG + bilingual caption + separate reading guide tip
        if en_s.startswith("[Insert Fig."):
            m = re.search(r"Fig\.\s*\d+", en_s)
            fig_key = m.group(0) if m else ""
            if fig_key in FIG_MAP:
                fname, tip_zh = FIG_MAP[fig_key]
                img_path = fig_dir / fname
                assert img_path.exists(), f"Missing SP-13C figure: {img_path}"
                embedded_figs.append(fig_key)
                data_uri = img_to_data_uri(img_path)
                # Find matching full caption block (B145..B153)
                fig_num = int(fig_key.split()[-1])
                cap_idx = 144 + fig_num
                en_cap = str(blocks[cap_idx][1]).lstrip("- ").strip()
                zh_cap = str(ZH_ALL[cap_idx]).lstrip("- ").strip()
                md_out.append(f"> {en_s}")
                md_out.append(f"> {zh_s}")
                md_out.append(f"> ![{fig_key}](../outputs/sp13c/figures/{fname})")
                md_out.append("")
                html_parts.append(
                    f"<figure class='fig-card' id='fig-{fig_num}'>"
                    f"<img src='{data_uri}' alt='{html.escape(fig_key)}' loading='lazy'/>"
                    f"<figcaption>"
                    f"<div class='en-cap'>{md_inline_to_html(en_cap)}</div>"
                    f"<div class='zh-cap'>{md_inline_to_html(zh_cap)}</div>"
                    f"<div class='fig-tip'><strong>阅读提示（独立辅助说明，非原文译文）：</strong>{html.escape(tip_zh)}</div>"
                    f"</figcaption></figure>"
                )
            continue

        # Regular paragraph, bullet, table title, or caption line
        en_para_count += 1
        zh_para_count += 1
        md_out.append(f"**[EN | B{idx:03d}]** {en_s}")
        md_out.append("")
        md_out.append(f"**[ZH | B{idx:03d}]** {zh_s}")
        md_out.append("")

        extra_cls = " table-title" if en_s.startswith("**Table ") else (" list-item" if re.match(r"^(?:- |\d+\. )", en_s) else "")
        html_parts.append(
            f"<div class='bi-row{extra_cls}' data-block='B{idx:03d}'>"
            f"<div class='en-col'><span class='bid'>B{idx:03d}</span>{md_inline_to_html(en_s)}</div>"
            f"<div class='zh-col'>{md_inline_to_html(zh_s)}</div>"
            f"</div>"
        )

        # Embed Fig. S1 right after B153 (its caption) so all 9 SP-13C figures appear visually
        if idx == 153:
            fname, tip_zh = FIG_MAP["Fig. S1"]
            img_path = fig_dir / fname
            embedded_figs.append("Fig. S1")
            data_uri = img_to_data_uri(img_path)
            html_parts.append(
                f"<figure class='fig-card' id='fig-s1'>"
                f"<img src='{data_uri}' alt='Supplementary Fig. S1' loading='lazy'/>"
                f"<figcaption>"
                f"<div class='fig-tip'><strong>阅读提示（独立辅助说明，非原文译文）：</strong>{html.escape(tip_zh)}</div>"
                f"</figcaption></figure>"
            )

    # Append all 63 References verbatim
    ref_html_items = []
    for r_i, (_, r_val) in enumerate(ref_blocks, 1):
        rs = str(r_val)
        md_out.append(rs)
        ref_html_items.append(f"<li>{md_inline_to_html(rs.lstrip('- ').strip())}</li>")
    html_parts.append(f"<ol class='ref-list'>{''.join(ref_html_items)}</ol>")

    # Write strict bilingual Markdown
    bi_md_path = REPO_ROOT / "docs" / "MANUSCRIPT_v3.1_BILINGUAL.md"
    bi_md_path.write_text("\n".join(md_out) + "\n", encoding="utf-8")

    # Build clean, comfortable long-form bilingual reading HTML
    toc_html = "".join(
        f"<a href='#{sid}' class='toc-link toc-l{lvl}'><span class='toc-zh'>{html.escape(zh_t)}</span><span class='toc-en'>{html.escape(en_t)}</span></a>"
        for sid, en_t, zh_t, lvl in toc_items
    )

    reading_html = f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>Manuscript v3.1 完整中英对照阅读版 | Taihu Basin Polder WM–WG</title>
<style>
:root {{ --bg:#f8fafc; --card:#ffffff; --ink:#0f172a; --muted:#475569; --accent:#1d4ed8; --border:#e2e8f0; --zh-bg:#fcfdff; --tip-bg:#f0f9ff; }}
* {{ box-sizing:border-box; }}
body {{ margin:0; font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Microsoft YaHei",sans-serif; background:var(--bg); color:var(--ink); line-height:1.72; font-size:15.5px; }}
.layout {{ display:flex; min-height:100vh; }}
aside.toc {{ width:300px; flex-shrink:0; background:#fff; border-right:1px solid var(--border); position:sticky; top:0; height:100vh; overflow-y:auto; padding:18px 14px; }}
aside.toc h3 {{ margin:0 0 10px; font-size:14px; color:#1e3a5f; text-transform:uppercase; letter-spacing:.04em; }}
.toc-link {{ display:block; padding:6px 8px; margin:2px 0; border-radius:6px; text-decoration:none; color:var(--ink); border-left:2px solid transparent; }}
.toc-link:hover {{ background:#eff6ff; border-left-color:var(--accent); }}
.toc-l2 {{ font-weight:700; font-size:13.5px; margin-top:8px; }}
.toc-l3 {{ padding-left:16px; font-size:12.8px; }}
.toc-l4 {{ padding-left:26px; font-size:12px; color:var(--muted); }}
.toc-en {{ display:block; font-size:11px; color:#64748b; font-weight:400; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }}
main {{ flex:1; max-width:1280px; margin:0 auto; padding:24px 32px 72px; }}
.toolbar {{ position:sticky; top:0; z-index:20; background:rgba(248,250,252,.96); backdrop-filter:blur(6px); border-bottom:1px solid var(--border); padding:10px 0 12px; margin-bottom:20px; display:flex; flex-wrap:wrap; gap:8px; align-items:center; justify-content:space-between; }}
.toolbar .meta-badge {{ font-size:12.5px; color:#1e3a5f; font-weight:600; }}
.btn-group {{ display:flex; gap:6px; flex-wrap:wrap; }}
button.mode-btn {{ border:1px solid #cbd5e1; background:#fff; color:#1e293b; padding:5px 11px; border-radius:6px; cursor:pointer; font-size:12.5px; font-weight:600; }}
button.mode-btn.active {{ background:#1e3a5f; color:#fff; border-color:#1e3a5f; }}
.sec-heading {{ margin:32px 0 14px; padding-bottom:6px; border-bottom:2px solid #e2e8f0; }}
.sec-heading.lvl-1 {{ border-bottom:3px solid #1e3a5f; margin-top:6px; }}
.sec-heading .en-h {{ display:block; color:#0f172a; }}
.sec-heading .zh-h {{ display:block; color:#1e40af; font-size:.90em; margin-top:4px; font-weight:600; }}
.bi-row {{ display:grid; grid-template-columns:1fr 1fr; gap:20px; background:var(--card); border:1px solid var(--border); border-radius:8px; padding:14px 18px; margin-bottom:12px; }}
.bi-row.table-title {{ background:#eff6ff; border-color:#bfdbfe; font-weight:600; }}
.bi-row.list-item {{ border-left:3px solid #3b82f6; }}
.en-col {{ color:#1e293b; font-family:Georgia,"Times New Roman",serif; font-size:.97em; }}
.zh-col {{ color:#0f172a; background:var(--zh-bg); padding-left:14px; border-left:1px dashed #cbd5e1; }}
.bid {{ display:inline-block; font-family:monospace; font-size:10.5px; color:#64748b; background:#f1f5f9; padding:1px 5px; border-radius:4px; margin-right:6px; vertical-align:middle; }}
.tbl-wrap {{ overflow-x:auto; margin:14px 0 22px; background:#fff; border:1px solid var(--border); border-radius:8px; }}
table.bi-table {{ width:100%; border-collapse:collapse; font-size:13.2px; }}
table.bi-table th {{ background:#1e3a5f; color:#fff; text-align:left; padding:10px 11px; vertical-align:top; }}
table.bi-table th .zh-cell {{ color:#dbeafe; font-weight:500; margin-top:4px; border-top:1px solid rgba(255,255,255,.2); padding-top:3px; }}
table.bi-table td {{ border-top:1px solid #e2e8f0; border-right:1px solid #f1f5f9; padding:9px 11px; vertical-align:top; }}
table.bi-table tr:nth-child(even) td {{ background:#f8fafc; }}
table.bi-table td .en-cell {{ font-family:Georgia,serif; color:#334155; font-size:12.6px; margin-bottom:6px; }}
table.bi-table td .zh-cell {{ color:#0f172a; border-top:1px dashed #cbd5e1; padding-top:5px; }}
figure.fig-card {{ margin:20px 0 26px; background:#fff; border:1px solid #cbd5e1; border-radius:10px; padding:16px; }}
figure.fig-card img {{ width:100%; height:auto; display:block; border:1px solid #e2e8f0; border-radius:6px; }}
figure.fig-card figcaption {{ margin-top:12px; font-size:13.5px; }}
.en-cap {{ font-family:Georgia,serif; color:#334155; margin-bottom:8px; }}
.zh-cap {{ color:#0f172a; padding-top:6px; border-top:1px dashed #cbd5e1; }}
.fig-tip {{ margin-top:10px; background:var(--tip-bg); border-left:3px solid #0284c7; padding:8px 12px; border-radius:4px; font-size:13px; color:#0c4a6e; }}
ol.ref-list {{ background:#fff; border:1px solid var(--border); border-radius:8px; padding:18px 22px 18px 40px; font-size:13px; font-family:Georgia,serif; line-height:1.6; }}
ol.ref-list li {{ margin-bottom:6px; }}
body.mode-stacked .bi-row {{ grid-template-columns:1fr; gap:8px; }}
body.mode-stacked .zh-col {{ border-left:none; border-top:1px dashed #cbd5e1; padding-left:0; padding-top:8px; }}
body.mode-zh .en-col, body.mode-zh .en-cell, body.mode-zh .en-cap, body.mode-zh .en-h {{ display:none; }}
body.mode-zh .bi-row {{ grid-template-columns:1fr; }}
body.mode-zh .zh-col {{ border-left:none; padding-left:0; }}
body.mode-en .zh-col, body.mode-en .zh-cell, body.mode-en .zh-cap, body.mode-en .zh-h {{ display:none; }}
body.mode-en .bi-row {{ grid-template-columns:1fr; }}
@media (max-width:1024px) {{ aside.toc {{ display:none; }} .bi-row {{ grid-template-columns:1fr; }} main {{ padding:16px; }} }}
</style>
</head>
<body class="mode-side">
<div class="layout">
  <aside class="toc">
    <h3>章节导航 · Contents</h3>
    {toc_html}
  </aside>
  <main>
    <div class="toolbar">
      <div class="meta-badge">Manuscript v3.1 完整逐段中英对照阅读版（SP-14A · 含最新 9 张 SP-13C 图件与 63 条参考文献）</div>
      <div class="btn-group">
        <button class="mode-btn active" onclick="setMode('side',this)">双栏并排</button>
        <button class="mode-btn" onclick="setMode('stacked',this)">上下逐段</button>
        <button class="mode-btn" onclick="setMode('zh',this)">仅看中文</button>
        <button class="mode-btn" onclick="setMode('en',this)">仅看英文</button>
        <button class="mode-btn" onclick="adjFont(1)">A+</button>
        <button class="mode-btn" onclick="adjFont(-1)">A-</button>
      </div>
    </div>
    {''.join(html_parts)}
  </main>
</div>
<script>
let fs = 15.5;
function setMode(m, btn) {{
  document.body.className = 'mode-' + m;
  document.querySelectorAll('.btn-group .mode-btn').forEach(b => {{ if(b.textContent.length>2) b.classList.remove('active'); }});
  if(btn) btn.classList.add('active');
}}
function adjFont(d) {{ fs = Math.min(20, Math.max(13, fs + d)); document.body.style.fontSize = fs + 'px'; }}
</script>
</body>
</html>"""

    html_repo_path = OUT_SP14A / "MANUSCRIPT_v3.1_READING_EDITION.html"
    html_repo_path.write_text(reading_html, encoding="utf-8")
    # Also place an identical offline copy in the author's stable local folder
    (LOCAL_STABLE_DIR / "MANUSCRIPT_v3.1_READING_EDITION.html").write_text(reading_html, encoding="utf-8")

    # Also render a clean HTML version of the Chinese Reading Guide for local comfort
    guide_md = (REPO_ROOT / "docs" / "SP-14A_CHINESE_READING_GUIDE.md").read_text(encoding="utf-8")
    guide_html_body = render_simple_markdown_to_html(guide_md)
    guide_html = f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"/>
<title>SP-14A 中文研究带读指南 | Taihu Polder WM–WG</title>
<style>body{{font-family:-apple-system,"PingFang SC","Microsoft YaHei",sans-serif;max-width:980px;margin:28px auto;padding:0 20px 60px;background:#f8fafc;color:#0f172a;line-height:1.78;font-size:15.5px;}}
h1{{border-bottom:3px solid #1e3a5f;padding-bottom:8px;color:#0f172a;}} h2{{margin-top:30px;color:#1e3a5f;border-bottom:1px solid #cbd5e1;padding-bottom:4px;}} h3{{color:#1e40af;}}
table{{width:100%;border-collapse:collapse;margin:14px 0;background:#fff;font-size:13.8px;}} th{{background:#1e3a5f;color:#fff;padding:8px 10px;text-align:left;}} td{{border:1px solid #e2e8f0;padding:8px 10px;vertical-align:top;}}
pre{{background:#0f172a;color:#e2e8f0;padding:14px;border-radius:8px;overflow-x:auto;font-size:13px;line-height:1.55;}} code{{background:#e2e8f0;padding:1px 4px;border-radius:4px;font-size:.9em;}} pre code{{background:none;padding:0;}}</style></head>
<body>{guide_html_body}</body></html>"""
    (LOCAL_STABLE_DIR / "SP14A_CHINESE_READING_GUIDE.html").write_text(guide_html, encoding="utf-8")

    return {
        "total_source_blocks": len(blocks),
        "pre_ref_blocks_translated": ref_idx + 1,
        "en_paragraphs_and_items": en_para_count,
        "zh_paragraphs_and_items": zh_para_count,
        "tables_checked": table_checks,
        "embedded_figures": embedded_figs,
        "references_preserved": len(ref_blocks),
        "bilingual_md_path": str(bi_md_path.relative_to(REPO_ROOT)).replace("\\", "/"),
        "reading_html_path": str(html_repo_path.relative_to(REPO_ROOT)).replace("\\", "/"),
    }


def render_simple_markdown_to_html(md: str) -> str:
    lines = md.splitlines()
    out = []
    i = 0
    in_code = False
    code_buf = []
    in_ul = False
    while i < len(lines):
        l = lines[i]
        if l.strip().startswith("```"):
            if in_code:
                out.append("<pre><code>" + html.escape("\n".join(code_buf)) + "</code></pre>")
                code_buf = []
                in_code = False
            else:
                if in_ul:
                    out.append("</ul>"); in_ul = False
                in_code = True
            i += 1
            continue
        if in_code:
            code_buf.append(l)
            i += 1
            continue
        s = l.strip()
        if not s or s == "---":
            if in_ul:
                out.append("</ul>"); in_ul = False
            i += 1
            continue
        if s.startswith("|"):
            if in_ul:
                out.append("</ul>"); in_ul = False
            tbl = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                tbl.append(lines[i].strip()); i += 1
            rows = parse_md_table(tbl)
            th = "".join(f"<th>{md_inline_to_html(c)}</th>" for c in rows[0])
            tb = "".join("<tr>" + "".join(f"<td>{md_inline_to_html(c)}</td>" for c in r) + "</tr>" for r in rows[1:])
            out.append(f"<table><thead><tr>{th}</tr></thead><tbody>{tb}</tbody></table>")
            continue
        if s.startswith("#"):
            if in_ul:
                out.append("</ul>"); in_ul = False
            lvl = len(s) - len(s.lstrip("#"))
            out.append(f"<h{min(lvl,4)}>{md_inline_to_html(s.lstrip('#').strip())}</h{min(lvl,4)}>")
            i += 1
            continue
        if re.match(r"^(?:- |\d+\. )", s):
            if not in_ul:
                out.append("<ul>"); in_ul = True
            item = re.sub(r"^(?:- |\d+\. )", "", s)
            out.append(f"<li>{md_inline_to_html(item)}</li>")
            i += 1
            continue
        if in_ul:
            out.append("</ul>"); in_ul = False
        out.append(f"<p>{md_inline_to_html(s)}</p>")
        i += 1
    if in_ul:
        out.append("</ul>")
    return "\n".join(out)


# =============================================================================
# 2. BUILD STABLE LOCAL INTERACTIVE AUTHOR VERIFICATION WORKBENCH (COPYRIGHT-SAFE)
# =============================================================================
def build_stable_local_workbench() -> dict:
    png_files = [
        "VPK_01_zhoushi_p149_cost_panel.png",
        "VPK_02_zhoushi_p150_stations.png",
        "VPK_02b_zhoushi_p151_small_stations.png",
        "VPK_03_qingpu_p182_190_jiangping.png",
        "VPK_03c_qingpu_p183_jiangping_budget.png",
        "VPK_03b_qingpu_p190_sluices.png",
        "VPK_03d_qingpu_p191_sluices_cont.png",
        "VPK_04b_qingpu_p166_119polders.png",
        "VPK_04_qingpu_p167_om_deficit.png",
        "VPK_05_songjiang_colophon_1993.png",
        "VPK_05b_songjiang_p4_overview.png",
        "VPK_06_baihe_2026_p12_nesting.png",
    ]
    copied_assets = []
    for fn in png_files:
        src = SCRATCH_PACK_DIR / fn
        assert src.exists() and src.stat().st_size > 10000, f"Missing local verification scan: {src}"
        dst = LOCAL_ASSETS_DIR / fn
        shutil.copy2(src, dst)
        copied_assets.append({"filename": fn, "bytes": dst.stat().st_size})

    # Load author progress CSV from SP-13C
    with (REPO_ROOT / "outputs" / "sp13c" / "author_verification_package" / "author_verification_progress_v3_1.csv").open("r", encoding="utf-8-sig") as fh:
        vpk_rows = list(csv.DictReader(fh))

    group_specs = {
        "VPK_01": {
            "title": "VPK_01｜《周市镇志》印刷 p.149（PDF p.183）：1989–1999 灌排成本与耗电面板",
            "images": [("assets/VPK_01_zhoushi_p149_cost_panel.png", "《周市镇志》印刷 p.149 原页扫描")],
            "manuscript_claim": "§4.2.3、Fig. 5C1–C2、Table S6b：更楼与庙泾 1989–1999 单站灌溉名义单位成本（4.02→25.00 vs 3.90→25.00 元/亩；差额 +0.12 / +0.03×6 / 0.00×4）与联圩排涝成本（2.70→14.96 vs 2.59→15.86）分行核算，同期每亩灌溉耗电差值达 -2.57 至 +4.63 kWh/亩。",
            "checklist": [
                "确认 4 张分表共 88 个数据格（灌溉面积、效益、电度耗用、灌排水费成本）无转录错行。",
                "确认表注原话：排涝面积以联圩计算；每年灌溉亩耗电度；排涝作业成本以联圩计算。",
                "确认灌排水费成本表内“灌溉”与“排涝”分行单列，且 1996–1999 两站灌溉成本完全相等。",
            ],
        },
        "VPK_02": {
            "title": "VPK_02｜《周市镇志》印刷 pp.150–151（PDF pp.184–185）：1999 泵站名录与并圩正文",
            "images": [
                ("assets/VPK_02_zhoushi_p150_stations.png", "《周市镇志》印刷 p.150：固定电力排灌站表"),
                ("assets/VPK_02b_zhoushi_p151_small_stations.png", "《周市镇志》印刷 p.151：集体固定小电灌站表与并圩正文"),
            ],
            "manuscript_claim": "§4.2.3、Fig. 5B1–B2、Table S6a：1999 年含排在用站庙泾 8/8 国营（浦塘 1-30 kW，剔除报废庄娄）、更楼 6/7 国营（南尖角机-37）；庙泾 5 座村办小电灌站（含东明 1995）合计 831 亩；全镇 1956 年 127→9 联圩、50 座在用站、29 m³/s。",
            "checklist": [
                "确认 p.150 表注“集体站6座，国营站28座，排涝面积是联圩的总面积”，浦塘确为 1-30 kW、庄娄已报废。",
                "确认 p.151 庙泾 5 座村办小电灌站（平庄 1994、朱家湾 1994、东明 1995、杨庄 1996×2）面积合计 831 亩，全表 16 站。",
                "确认 p.151 正文 1956 年 127 小圩并 9 大联圩及 90 年代末 50 座排灌站、29 m³/s。",
            ],
        },
        "VPK_03": {
            "title": "VPK_03｜《青浦水利志》印刷 pp.182–183 & 190–191：江平联圩并圩重建与村级水闸",
            "images": [
                ("assets/VPK_03_qingpu_p182_190_jiangping.png", "《青浦水利志》印刷 p.182：江平 1999 年末基线、洪灾与青昆边界大堤"),
                ("assets/VPK_03c_qingpu_p183_jiangping_budget.png", "《青浦水利志》印刷 p.183：设计标准、744.6 万元出资、6 村管委会与 2000 效益"),
                ("assets/VPK_03b_qingpu_p190_sluices.png", "《青浦水利志》印刷 p.190：续表 5-3-2（新建 8 座 4 m 闸，江家未列，南兴村）"),
                ("assets/VPK_03d_qingpu_p191_sluices_cont.png", "《青浦水利志》印刷 p.191：续表 5-3-3（序号 108 太平村人字圩金联沟老闸 1994）"),
            ],
            "manuscript_claim": "§4.2.1、Fig. 4A–B、Fig. 5A、Fig. 8：1999 年末联并前基线 746.93 ha（耕地 558.7、水面 51.1）；7.1 km 青昆边界堤另计 >80 万；主体 744.6 万（市 50/县 30/镇 20）+ 受益村干部管委会；原有 4 老闸（太平 2 + 南兴 2）与 2000 年新建 8 闸（江家未列）。",
            "checklist": [
                "确认 p.182 746.93 ha 明确为“以上为1999年末资料”，村名确为“南兴”，青昆边界堤 7.1 km / >80 万元。",
                "确认 p.183 设计标准 180.2 mm/24h + 预降 0.5 m，总投资 744.6 万（50/30/20%）与受益村干部管委会。",
                "确认 p.190–191 新建 8 座 4 m 闸未列江家村，原 4 座老闸分布于南兴（2）与太平（2）。",
            ],
        },
        "VPK_04": {
            "title": "VPK_04｜《青浦水利志》印刷 pp.166–167：全县圩区统计、2000–2004 改造与管护评价",
            "images": [
                ("assets/VPK_04b_qingpu_p166_119polders.png", "《青浦水利志》印刷 p.166：2000–2004 年 119 圩改造与 7,470 万元投资"),
                ("assets/VPK_04_qingpu_p167_om_deficit.png", "《青浦水利志》印刷 p.167：1985/2000 全县圩区统计与非汛期管护原话"),
            ],
            "manuscript_claim": "§4.1、§4.2.2、Table 1、Fig. 6：1985 年 136 圩→2000 年底 145 圩（40,592 ha、850.4 km、480 闸、284 站、422.55 m³/s）；2000–2004 达标改造 119 圩 / 7,470 万元（市 3,730 / 区 2,241 / 镇 1,499）；p.167 县域非汛期一般无人看守、设施被盗评价。",
            "checklist": [
                "确认 p.166 2000–2004 改造 119 圩、7,470 万元分项金额及 2000 年 1,805 万元 / 36 圩。",
                "确认 p.167 145 圩各项汇总及管护原文：“只有少数圩区能做到常年管理……多数圩区仅在汛期落实专人管理，非汛期一般无人看守，水利设施被盗现象时有发生。”",
            ],
        },
        "VPK_05": {
            "title": "VPK_05｜《松江县水利志》版权页 & 概况 p.4（PDF pp.18, 27）：出版年份与全县累计投资口径",
            "images": [
                ("assets/VPK_05_songjiang_colophon_1993.png", "《松江县水利志》版权页：1993 年 9 月第 1 版"),
                ("assets/VPK_05b_songjiang_p4_overview.png", "《松江县水利志》概况 p.4：千余小圩并 135 圩与 23,356.17 万元全县水利总投资"),
            ],
            "manuscript_claim": "§3.1–3.2、§4.1、Table 1、References：上海科学技术出版社 1993 年 9 月第 1 版（ISBN 7-5323-3302-7/S·369）；上千小圩并 135 圩、482 闸、714 灌站 / 333 排站；23,356.17 万元覆盖全县各项水利工程，非仅圩区。",
            "checklist": [
                "确认版权页 1993 年 9 月第 1 版与 ISBN 准确无误。",
                "确认 p.4 上千→135 圩及 23,356.17 万元（国家 11,869.57 / 集体 11,486.6）确为全县各类水利工程总汇总。",
            ],
        },
        "VPK_06": {
            "title": "VPK_06｜白鹤镇 2026 年官方防汛预案 PDF（青白府〔2026〕15 号，SHA-256 已验）",
            "images": [
                ("assets/VPK_06_baihe_2026_p12_nesting.png", "白鹤 2026 年官方 PDF 第 12 页：§4.4.2 镇区和圩区排水方案"),
            ],
            "manuscript_claim": "§4.4、Fig. 7、Fig. 8、Table S1：一级青松（17,770 亩）→二级江平（11,486 亩，3.00 m 预降）→三级人字（江南/太平村，2.8 m 启泵）；城建中心指导管理；2 座圩区位于江苏花桥大圩内由江苏联防管理；内部 8 vs 9 个二级圩差异如实保留。",
            "checklist": [
                "确认公文号青白府〔2026〕15号、正式题名《白鹤镇防汛防台专项应急总体预案》及 2026-06-30 印发日期。",
                "确认 p.12 三级人字圩 2.8 m、二级江平 3.00 m、五小圩 2.9 m、花桥 2 圩联防协议与 8 vs 9 内部差异。",
            ],
        },
        "VPK_07": {
            "title": "VPK_07｜官方数字志 HTML 原文：《胜浦镇志·水利》(V01) & 《斜塘镇志》(X01/X02) 含表 2-3-2 完整 8 行",
            "images": [],
            "manuscript_claim": "§4.2.2–4.2.3、Fig. 5A–B、Fig. 6、Table S6a：胜西 1976 年 35.66 万元 + 21.4 万工；1971 年水站下放；1999 年 8 站（1959 国有跃进 140 kW / 红旗 30 kW；1974–1985 6 集体；含排 5 站 422 kW，跃进占 33.2%）；胜浦 10 月下旬划段包干与 1999 检修 52 三闸；桑田 1959 划转、1963 4,200 人联圩、60 年代效果甚微、1976–79 百万级新农村重建。",
            "checklist": [
                "确认表 2-3-2 胜西 8 站原表：跃进（1959，140 kW，国有，排灌结合）、红旗（1959，30 kW，国有，纯灌）、向阳/旺坊/庆西/沽浦/创新/胜西（1974–1985，6 座集体）。",
                "确认含排 5 站总功率 422 kW（跃进 140/422 = 33.2%），全部 8 站总功率 513 kW（创新 31 kW 属纯灌组）。",
                "确认胜浦 1971 下放、划段包干、52 座三闸及桑田 1959/1963/60 年代/1976–79 原文无误。",
            ],
        },
    }

    # Build verbatim HTML block for VPK_07 (including clean 8-row Table 2-3-2!)
    vpk07_extra = """
    <div class="v07-box">
      <h4>《胜浦镇志·水利》表 2-3-2：胜西联圩 8 座在用泵站原表（直接解析自官方 V01 HTML，无 OCR）</h4>
      <table class="mini-tbl">
        <thead><tr><th>圩名</th><th>站名</th><th>地点</th><th>建站年</th><th>功率(kW)</th><th>流量(m³/s)</th><th>灌溉(亩)</th><th>投资(万)</th><th>排灌情况</th><th>性质</th><th>备注</th></tr></thead>
        <tbody>
          <tr><td>胜西联圩</td><td>向阳</td><td>胜巷</td><td>1974</td><td>30</td><td>0.45</td><td>350</td><td>4.4</td><td>纯灌</td><td>集体</td><td>1988年改造</td></tr>
          <tr><td>胜西联圩</td><td><strong>红旗</strong></td><td>旺坊</td><td><strong>1959</strong></td><td>30</td><td>0.45</td><td>400</td><td>5.3</td><td>纯灌</td><td><strong>国有</strong></td><td>1963/78/87改造</td></tr>
          <tr><td>胜西联圩</td><td>旺坊</td><td>旺坊</td><td>1974</td><td>60</td><td>0.9</td><td>250</td><td>11.8</td><td>排灌结合</td><td>集体</td><td>1986/98改造</td></tr>
          <tr><td>胜西联圩</td><td><strong>跃进</strong></td><td>南巷</td><td><strong>1959</strong></td><td><strong>140</strong></td><td><strong>2.45</strong></td><td>650</td><td>31.5</td><td>排灌结合</td><td><strong>国有</strong></td><td>1981/83改造</td></tr>
          <tr><td>胜西联圩</td><td>创新</td><td>南巷</td><td>1977</td><td>31</td><td>0.44</td><td>500</td><td>3.85</td><td>纯灌</td><td>集体</td><td></td></tr>
          <tr><td>胜西联圩</td><td>胜西</td><td>市镇</td><td>1985</td><td>30</td><td>2.0</td><td>—</td><td>5.5</td><td>纯排</td><td>集体</td><td>2000年改造</td></tr>
          <tr><td>胜西联圩</td><td>庆西</td><td>赵巷</td><td>1976</td><td>118</td><td>2.0</td><td>—</td><td>7.6</td><td>纯排</td><td>集体</td><td></td></tr>
          <tr><td>胜西联圩</td><td>沽浦</td><td>市镇</td><td>1976</td><td>74</td><td>1.8</td><td>—</td><td>4.55</td><td>纯排</td><td>集体</td><td></td></tr>
        </tbody>
      </table>
      <h4>关键原文逐字行（直接解析自 V01 / X01 / X02 官方 HTML）</h4>
      <pre>[V01-L146] 1975年底，开挖新浦河、友谊河后，胜浦境内在主要河流间形成界浦圩、胜东圩、胜西圩、翻身圩四只大联圩。
[V01-L382] 胜西联圩……总面积11217亩，其中耕地面积7215亩……1958年筑防洪堤岸，1960年建成跃进、红旗两座电力排灌站，装机4台（套），108千瓦，泵流量1.7立方米／秒，抗雨量50毫米左右。1976年春，在胜西联圩北部对涉及4个大队的5000亩农田搞“吨粮方”建设……共用工21.4万个，完成土方151.9万立方米，总投资35.66万元，其中县补助11.21万元，社队投资7.95万元，生产队集资11.5万元，社员自筹5万元。……1987年，全圩有机房8座，功率达510千瓦，流量8.84立方米／秒，日抗雨量210毫米左右。
[V01-L389] 1999年，对设施老化的52座三闸进行检修。
[V01-L1007] 每年10月下旬，镇水利农机站布置各灌溉站进行一年一次的三沟疏通和整修，由管水员划段包干。
[V01-L1011] 1971年体制下放给公社经营管理后，成为公社级水利、农机、电力事业的综合管理单位……
[X01-L130] 1963年冬，公社党委组织各大队4200多人，在桑田大队北吴淞江畔的芦苇荒滩上，围垦筑堤、联圩，将桑田5个自然村的数十只鱼鳞小圩合并成桑田圩。既有利于农田水利建设，又扼制了血吸虫病的危害。
[X01-L140] 桑田圩……60年代县、社两级已多次投入人力、物力、财力整治，但效果甚微。直至1976年，由县政府拨款，展开历时3年的新农村建设，才彻底改变旧貌。
[X01-L268] 桑田大队成绩尤为突出，是吴县新农村农田建设示范村，耗资近百万，改造历时3年。自1977年11月至1979年底，全社发动21个大队的3907名壮劳力……
[X02-L1376] 1959年，4月由淞南公社划入斜塘公社时改为21大队，1970年改为桑田大队，1983年政社分设时改为桑田村。</pre>
    </div>"""

    # Build interactive HTML cards (defaulting radio buttons to honest 'pending' for fresh Research Lead + Author joint review, while displaying author's documented Round 1-2 notes transparently!)
    cards_html = []
    initial_data = []
    for r in vpk_rows:
        pid = r["pack_id"]
        spec = group_specs[pid]
        imgs_html = "".join(
            f"<figure class='scan-fig'><img src='{src}' alt='{html.escape(cap)}' loading='lazy'/><figcaption>{html.escape(cap)}</figcaption></figure>"
            for src, cap in spec["images"]
        )
        checks_html = "".join(f"<li><label><input type='checkbox' class='chk-item' data-pack='{pid}'/> {html.escape(c)}</label></li>" for c in spec["checklist"])
        extra_block = vpk07_extra if pid == "VPK_07" else ""
        prior_status = r["author_signoff_status"]
        prior_note = r["author_notes"]
        initial_data.append({
            "pack_id": pid,
            "priority": r["priority"],
            "source_file": r["source_file_local"],
            "pages": r["printed_and_pdf_page"],
            "prior_author_round_status": prior_status,
            "prior_author_round_note": prior_note,
        })
        cards_html.append(f"""
        <section class="vpk-card" id="{pid}" data-pack="{pid}">
          <div class="vpk-head">
            <h2>{html.escape(spec['title'])}</h2>
            <span class="prio-tag prio-{r['priority']}">{r['priority']}</span>
          </div>
          <div class="meta-grid">
            <div><strong>原始来源与页码：</strong>{html.escape(r['source_file_local'])} · {html.escape(r['printed_and_pdf_page'])}</div>
            <div><strong>对应论文论述：</strong>{html.escape(spec['manuscript_claim'])}</div>
            <div><strong>作者前两轮实核记录（2026-12-23）：</strong><span class="prior-badge">{html.escape(prior_status)}</span> — {html.escape(prior_note)}</div>
          </div>
          <div class="checklist-box">
            <strong>人工逐项核对清单：</strong>
            <ul>{checks_html}</ul>
          </div>
          <div class="control-bar">
            <div class="status-radios">
              <strong>本轮联合签核状态：</strong>
              <label><input type="radio" name="st_{pid}" value="pending" checked onchange="saveState()"/> 待联合确认</label>
              <label class="opt-pass"><input type="radio" name="st_{pid}" value="approved" onchange="saveState()"/> 通过（无误）</label>
              <label class="opt-warn"><input type="radio" name="st_{pid}" value="questionable" onchange="saveState()"/> 存疑（需复议）</label>
              <label class="opt-fix"><input type="radio" name="st_{pid}" value="needs_correction" onchange="saveState()"/> 需纠正（记录问题）</label>
            </div>
            <textarea id="note_{pid}" rows="2" placeholder="填写作者/Research Lead 核验备注、存疑点或待纠错明细（自动保存至浏览器本地）..." oninput="saveState()"></textarea>
          </div>
          <div class="scan-grid">{imgs_html}</div>
          {extra_block}
        </section>""")

    wb_html = f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>SP-14A 作者原始资料核验工作台（稳定本地离线版）</title>
<style>
body {{ font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Microsoft YaHei",sans-serif; margin:0; background:#f1f5f9; color:#0f172a; line-height:1.6; }}
header.top {{ position:sticky; top:0; z-index:30; background:#1e3a5f; color:#fff; padding:14px 24px; box-shadow:0 2px 8px rgba(0,0,0,.12); }}
header.top h1 {{ margin:0 0 6px; font-size:18px; }}
.top-bar {{ display:flex; flex-wrap:wrap; gap:10px; align-items:center; justify-content:space-between; font-size:13px; }}
.counters {{ display:flex; gap:10px; flex-wrap:wrap; }}
.pill {{ padding:3px 9px; border-radius:999px; font-weight:700; font-size:12px; }}
.pill-pass {{ background:#dcfce7; color:#166534; }}
.pill-warn {{ background:#fef9c3; color:#854d0e; }}
.pill-fix {{ background:#fee2e2; color:#991b1b; }}
.pill-pend {{ background:#e2e8f0; color:#334155; }}
.actions button {{ background:#fff; color:#1e3a5f; border:none; padding:6px 12px; border-radius:6px; font-weight:700; cursor:pointer; margin-left:6px; font-size:12.5px; }}
.actions button:hover {{ background:#dbeafe; }}
.wrap {{ max-width:1240px; margin:20px auto 60px; padding:0 18px; }}
.notice {{ background:#fffbeb; border-left:4px solid #d97706; padding:12px 16px; border-radius:6px; margin-bottom:18px; font-size:13.5px; }}
.quick-links {{ display:flex; gap:10px; flex-wrap:wrap; margin-bottom:18px; }}
.quick-links a {{ background:#fff; border:1px solid #cbd5e1; color:#1e3a5f; text-decoration:none; padding:6px 12px; border-radius:6px; font-size:13px; font-weight:600; }}
.quick-links a:hover {{ background:#eff6ff; }}
.vpk-card {{ background:#fff; border:1px solid #cbd5e1; border-radius:10px; padding:18px 20px; margin-bottom:24px; }}
.vpk-head {{ display:flex; justify-content:space-between; align-items:center; border-bottom:2px solid #e2e8f0; padding-bottom:8px; margin-bottom:12px; }}
.vpk-head h2 {{ margin:0; font-size:16.5px; color:#0f172a; }}
.prio-tag {{ padding:2px 8px; border-radius:4px; font-size:12px; font-weight:700; }}
.prio-P0 {{ background:#fee2e2; color:#991b1b; }}
.prio-P1 {{ background:#e0f2fe; color:#075985; }}
.meta-grid {{ background:#f8fafc; border:1px solid #e2e8f0; border-radius:6px; padding:10px 14px; font-size:13.5px; margin-bottom:12px; }}
.meta-grid div {{ margin:4px 0; }}
.prior-badge {{ background:#dcfce7; color:#166534; padding:1px 6px; border-radius:4px; font-family:monospace; font-size:12px; }}
.checklist-box ul {{ margin:6px 0 12px; padding-left:18px; font-size:13.5px; }}
.checklist-box li {{ margin:4px 0; list-style:none; }}
.control-bar {{ background:#eff6ff; border:1px solid #bfdbfe; border-radius:8px; padding:12px 14px; margin-bottom:14px; }}
.status-radios {{ display:flex; flex-wrap:wrap; gap:14px; align-items:center; margin-bottom:8px; font-size:13.5px; }}
.opt-pass {{ color:#166534; font-weight:600; }}
.opt-warn {{ color:#854d0e; font-weight:600; }}
.opt-fix {{ color:#991b1b; font-weight:600; }}
textarea {{ width:100%; border:1px solid #94a3b8; border-radius:6px; padding:8px; font-family:inherit; font-size:13px; resize:vertical; }}
.scan-fig {{ margin:12px 0; border:1px solid #cbd5e1; border-radius:8px; padding:10px; background:#fff; }}
.scan-fig img {{ width:100%; height:auto; display:block; border:1px solid #e2e8f0; }}
.scan-fig figcaption {{ font-size:12.5px; color:#475569; margin-top:6px; text-align:center; font-weight:600; }}
.v07-box {{ margin-top:12px; }}
table.mini-tbl {{ width:100%; border-collapse:collapse; font-size:12.8px; margin-bottom:12px; }}
table.mini-tbl th {{ background:#1e3a5f; color:#fff; padding:6px 8px; text-align:left; }}
table.mini-tbl td {{ border:1px solid #cbd5e1; padding:5px 8px; }}
pre {{ background:#f8fafc; border:1px solid #cbd5e1; padding:12px; border-radius:6px; white-space:pre-wrap; font-size:12.5px; line-height:1.55; }}
</style>
</head>
<body>
<header class="top">
  <h1>SP-14A｜作者原始资料核验工作台（稳定本地离线版 · 含全部 7 组 / 12 页原图与表 2-3-2）</h1>
  <div class="top-bar">
    <div class="counters">
      <span class="pill pill-pass" id="cnt-approved">通过：0</span>
      <span class="pill pill-warn" id="cnt-questionable">存疑：0</span>
      <span class="pill pill-fix" id="cnt-needs_correction">需纠正：0</span>
      <span class="pill pill-pend" id="cnt-pending">待联合确认：7</span>
    </div>
    <div class="actions">
      <button onclick="exportJSON()">导出核验记录 JSON</button>
      <button onclick="exportCSV()">导出核验记录 CSV</button>
      <button onclick="resetAll()">重置本轮状态</button>
    </div>
  </div>
</header>
<div class="wrap">
  <div class="notice">
    <strong>使用与合规说明：</strong>本工作台永久保存在作者本地项目目录（<code>E:\\RISILIENCE RESEARCH desktop\\SPAPER\\SP14A_Author_Verification_Workbench\\</code>），所含 12 张方志/预案原页截图<strong>绝不上传 GitHub</strong>。系统<strong>不会自动替作者签核</strong>：页面下方展示了作者 2026-12-23 两轮文字复原与核对的既有记录，同时本轮联合签核按钮默认保持“待联合确认”，供作者与 Research Lead 共同复查后手动勾选“通过 / 存疑 / 需纠正”并导出正式签核 JSON/CSV。
  </div>
  <div class="quick-links">
    <a href="MANUSCRIPT_v3.1_READING_EDITION.html" target="_blank">打开：Manuscript v3.1 完整中英对照阅读版</a>
    <a href="SP14A_CHINESE_READING_GUIDE.html" target="_blank">打开：SP-14A 中文研究带读指南</a>
    <a href="#VPK_01">VPK_01 周市成本</a>
    <a href="#VPK_02">VPK_02 周市泵站</a>
    <a href="#VPK_03">VPK_03 青浦江平</a>
    <a href="#VPK_04">VPK_04 青浦管护</a>
    <a href="#VPK_05">VPK_05 松江版权/p.4</a>
    <a href="#VPK_06">VPK_06 白鹤2026</a>
    <a href="#VPK_07">VPK_07 胜浦/斜塘HTML</a>
  </div>
  {''.join(cards_html)}
</div>
<script>
const PACKS = {json.dumps(initial_data, ensure_ascii=False)};
const STORAGE_KEY = 'sp14a_author_verification_state_v1';

function collectState() {{
  const out = {{ exported_at: new Date().toISOString(), workbench_version: 'SP-14A', items: [] }};
  PACKS.forEach(p => {{
    const checked = document.querySelector('input[name="st_' + p.pack_id + '"]:checked');
    const noteEl = document.getElementById('note_' + p.pack_id);
    const checks = Array.from(document.querySelectorAll('.chk-item[data-pack="' + p.pack_id + '"]')).map(c => c.checked);
    out.items.push({{
      pack_id: p.pack_id,
      priority: p.priority,
      source_file: p.source_file,
      pages: p.pages,
      joint_review_status: checked ? checked.value : 'pending',
      checklist_checked: checks,
      joint_review_note: noteEl ? noteEl.value : '',
      prior_author_round_status: p.prior_author_round_status
    }});
  }});
  return out;
}}

function updateCounters(state) {{
  const c = {{ approved: 0, questionable: 0, needs_correction: 0, pending: 0 }};
  state.items.forEach(it => {{ c[it.joint_review_status] = (c[it.joint_review_status] || 0) + 1; }});
  document.getElementById('cnt-approved').textContent = '通过：' + c.approved;
  document.getElementById('cnt-questionable').textContent = '存疑：' + c.questionable;
  document.getElementById('cnt-needs_correction').textContent = '需纠正：' + c.needs_correction;
  document.getElementById('cnt-pending').textContent = '待联合确认：' + c.pending;
}}

function saveState() {{
  const st = collectState();
  try {{ localStorage.setItem(STORAGE_KEY, JSON.stringify(st)); }} catch (e) {{}}
  updateCounters(st);
}}

function loadState() {{
  try {{
    const raw = localStorage.getItem(STORAGE_KEY);
    if (!raw) {{ updateCounters(collectState()); return; }}
    const st = JSON.parse(raw);
    (st.items || []).forEach(it => {{
      const rad = document.querySelector('input[name="st_' + it.pack_id + '"][value="' + it.joint_review_status + '"]');
      if (rad) rad.checked = true;
      const noteEl = document.getElementById('note_' + it.pack_id);
      if (noteEl && typeof it.joint_review_note === 'string') noteEl.value = it.joint_review_note;
      const chks = document.querySelectorAll('.chk-item[data-pack="' + it.pack_id + '"]');
      (it.checklist_checked || []).forEach((v, idx) => {{ if (chks[idx]) chks[idx].checked = !!v; }});
    }});
  }} catch (e) {{}}
  updateCounters(collectState());
}}

function downloadBlob(filename, mime, content) {{
  const blob = new Blob([content], {{ type: mime }});
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  setTimeout(() => {{ URL.revokeObjectURL(a.href); a.remove(); }}, 200);
}}

function exportJSON() {{
  const st = collectState();
  downloadBlob('sp14a_author_verification_signoff.json', 'application/json;charset=utf-8', JSON.stringify(st, null, 2));
}}

function csvEsc(v) {{
  const s = String(v == null ? '' : v);
  return '"' + s.replace(/"/g, '""') + '"';
}}

function exportCSV() {{
  const st = collectState();
  const header = ['pack_id','priority','source_file','pages','joint_review_status','checklist_done_count','joint_review_note','prior_author_round_status','exported_at'];
  const lines = [header.join(',')];
  st.items.forEach(it => {{
    const doneCnt = (it.checklist_checked || []).filter(Boolean).length + '/' + (it.checklist_checked || []).length;
    lines.push([it.pack_id, it.priority, it.source_file, it.pages, it.joint_review_status, doneCnt, it.joint_review_note, it.prior_author_round_status, st.exported_at].map(csvEsc).join(','));
  }});
  downloadBlob('sp14a_author_verification_signoff.csv', 'text/csv;charset=utf-8', '\\uFEFF' + lines.join('\\r\\n'));
}}

function resetAll() {{
  if (!confirm('确认重置本轮所有联合签核状态与备注吗？')) return;
  try {{ localStorage.removeItem(STORAGE_KEY); }} catch (e) {{}}
  document.querySelectorAll('input[type="radio"][value="pending"]').forEach(r => r.checked = true);
  document.querySelectorAll('.chk-item').forEach(c => c.checked = false);
  document.querySelectorAll('textarea').forEach(t => t.value = '');
  updateCounters(collectState());
}}

document.querySelectorAll('.chk-item').forEach(c => c.addEventListener('change', saveState));
window.addEventListener('DOMContentLoaded', loadState);
</script>
</body>
</html>"""

    wb_path = LOCAL_STABLE_DIR / "INDEX_AUTHOR_VERIFICATION_WORKBENCH.html"
    wb_path.write_text(wb_html, encoding="utf-8")

    # Verify every relative img src in wb_html resolves cleanly on disk
    img_refs = re.findall(r"src='(assets/[^']+)'", wb_html)
    missing_refs = [r for r in img_refs if not (LOCAL_STABLE_DIR / r).exists()]
    assert not missing_refs, f"Broken local workbench image links: {missing_refs}"

    return {
        "local_stable_dir": str(LOCAL_STABLE_DIR).replace("\\", "/"),
        "workbench_html": str(wb_path).replace("\\", "/"),
        "local_reading_edition_html": str(LOCAL_STABLE_DIR / "MANUSCRIPT_v3.1_READING_EDITION.html").replace("\\", "/"),
        "local_reading_guide_html": str(LOCAL_STABLE_DIR / "SP14A_CHINESE_READING_GUIDE.html").replace("\\", "/"),
        "copied_scan_assets_count": len(copied_assets),
        "img_refs_verified": len(img_refs),
        "broken_img_refs": len(missing_refs),
        "export_functions_present": ["exportJSON", "exportCSV", "saveState", "loadState", "resetAll"],
        "github_scan_upload": False,
    }


def main() -> None:
    bi_metrics = build_bilingual_editions()
    wb_metrics = build_stable_local_workbench()
    qc = {
        "stage": "SP-14A",
        "baseline_branch": "sp-13c-final-manuscript-editing",
        "baseline_sha": "fb0bf3b87d83a8d771933268bd38d033f72c4202",
        "bilingual_qc": bi_metrics,
        "local_workbench_qc": wb_metrics,
    }
    (OUT_SP14A / "sp14a_qc_metrics.json").write_text(json.dumps(qc, indent=2, ensure_ascii=False), encoding="utf-8")
    print("SP-14A deliverables built successfully.")
    print(json.dumps(qc, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
