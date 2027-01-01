"""SP-17D Builder: Strict 1:1 Bilingual Markdown & Interactive HTML Reading/Annotation Edition for Manuscript v5.1."""
from __future__ import annotations

import base64
import html
import json
import os
import re
import shutil
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "scripts" / "sp17d"))

from zh_v5_1_part1 import ZH_V5_1_PART1
from zh_v5_1_part2 import ZH_V5_1_PART2

ZH_ALL: dict[int, str | list[list[str]]] = {**ZH_V5_1_PART1, **ZH_V5_1_PART2}

OUT_SP17D = REPO_ROOT / "outputs" / "sp17d"
OUT_SP17D.mkdir(parents=True, exist_ok=True)
FIG_DIR = OUT_SP17D / "figures"

MAIN_FIG_MAP: dict[str, tuple[str, int, str]] = {
    "Fig. 1": (
        "fig1_study_area_v5_1.png",
        97,
        "主图与插图定位太湖流域范围、东部选定历史联圩案例及当代对照点；历史点位采用乡镇质心标示地理方位（后续由作者使用 QGIS 完善底图）。",
    ),
    "Fig. 2": (
        "fig2_historical_evolution_v5_1.png",
        98,
        "v5.1 校准（M01/M02/M11）：第一阶段保留1069年北宋《农田水利约束》，南宋1175年平江庸田司移入第二阶段；第四阶段明确区分城镇圩区排涝流量占比（17,420 / 20,664 m³/s = 84%）。",
    ),
    "Fig. 3": (
        "fig3_regional_transformation_v5_1.png",
        99,
        "分来源口径展示区域工程转型：A 为全流域 1997/2020 调查，B 为同一辖区历史并圩幅度，C 为上海市域全部11个水利控制片现状与 2035 年规划目标。",
    ),
    "Fig. 4": (
        "fig4_jiangping_event_v5_1.png",
        100,
        "v5.1 校准（M05/M06/R05/B101）：明确1999年底面积统计基线与2000年底主体工程（+2001年2.7 km护岸），右侧标注条目记载范围（第182–183页），江家村标明“表5-3-2未载”，中文译名统一校准为“吴巷”“溇滩圩”。",
    ),
    "Fig. 5": (
        "fig5_cross_case_profiles_v5_1.png",
        101,
        "v5.1 校准（R14）：A 补全“社队 22.29%”完整标签；B2 增补更楼机驾站分母脚注；C2 严格对齐左右双轴零线（y = 0），直观呈现1996–1999年名义灌溉成本零差值与电耗差值并存。",
    ),
    "Fig. 6": (
        "fig6_baihe_2026_nested_governance_v5_1.png",
        102,
        "v5.1 重点优化（M10 + 作者 B072）：将5座青松二级小圩（2.90 m）移出江平圩框外，与二级江平圩（3.00 m）呈并列二级关系，三级人字圩（2.80 m）内嵌于江平圩中；全图文字量精简约45%，提升视觉层次与易读性。",
    ),
}

SUPP_FIG_MAP: dict[int, tuple[str, str, str]] = {
    107: (
        "Fig. S1",
        "figS1_external_hydrodynamic_model_v5_1.png",
        "重绘自 Liu & Cai (2023, 第21页表1) 的流域河网水动力模型情景模拟图，横轴为“日均最高水位上涨幅度（Simulated Rise in Peak Daily-Mean Water Level, cm）”。",
    ),
}

TERMINOLOGY_GLOSSARY: list[tuple[str, str, str]] = [
    ("Water Management (WM)", "水管理（WM）", "物理工程与运行操作层面：圩区空间范围、堤闸泵渠设施以及防洪、排涝、灌溉与水体循环等任务。"),
    ("Water Governance (WG)", "水治理（WG）", "制度与组织层面；在 §2.3 中从调度权威、财政劳力动员、设施登记与技术监管、成本核算尺度及日常管护五项操作维度加以观测。"),
    ("Dominant directional shifts & multi-tier coexistence", "历史主导演变方向与多层级职责并存", "核心论点：四阶段明确的历史主导转型方向屡次同上级水道管理与基层圩区岁修的多层级分工并行运作（按证据密度分阶段表述）。"),
    ("Institutional / Functional / Spatial fit", "制度适配 / 功能适配 / 空间适配", "制度安排与水文单元、管理任务及行政边界之间的匹配与跨层级协调关系（Young 2002; Ekstrom & Young 2009; Moss 2012）。"),
    ("Polder / Micro-polder / Joint polder", "圩田（圩区）/ 微圩 / 联圩", "前现代农田语境多称“圩田/微圩”，1954年后跨村合并圈围称“联圩（joint polder）”，当代城镇化语境称“圩区”。"),
    ("Loutan Polder & Wuxiang Village", "溇滩圩、吴巷村", "v5.1 依据《青浦水利志》（2006，第182、190页）原件核准江平联圩历史地名，纠正此前中文译稿中的“浪滩圩”“五巷”讹误。"),
    ("Regional control zone", "区域控制片（大控制片）", "跨越多个联圩的外围防洪控制防线与水利分片（如一级青松区域控制片）。"),
    ("River Chief System (RCS)", "河长制（RCS）", "2007年无锡太湖蓝藻危机后首创、2016年全国推广的河湖党政首长跨部门问责制度；§5.1 具体阐明其与封闭圩区闸泵调度的运行接口。"),
    ("Guoying / Guoyou / Jiti", "国营 / 国有 / 集体", "严格保留1999年原志泵站登记用词（周市志称“国营”，胜浦志称“国有”，1964年水站升格称“全民所有制”）。"),
    ("Five-fixed reward-and-penalty contracting", "“五定奖赔”机站承包制", "周市1980年后推行的乡镇灌排机站年度承包考核制度（定人员、定面积、定电耗、定配件、定成本），与单站灌溉成本台账兼容并存。"),
    ("High Water Protection Programme (HWBP)", "荷兰高水防护计划", "荷兰国家三角洲基金（Deltafonds）与区域水务局（waterschappen）联合分担主干堤防加固工程投资的政府间联合筹资机制（M15校准）。"),
    ("Integrated Water Resources Management (IWRM)", "水资源综合管理（IWRM）", "在 §5.2 中围绕跨层级/跨界调度规则、基建与多年期管护及专技保障挂钩、季节性防洪—蓄水—活水协同三大实践方向展开。"),
]

CHAPTER_COMPANION_NOTES: list[tuple[str, str, str]] = [
    (
        "Abstract & §1 Introduction",
        "保护 v5 叙事成果 + 补充实证锚点 + 择优复用 1120 原稿成熟英文句段（D46）",
        "摘要增补江平、胜西（1/5站数 vs. 1/3功率）与周市（1996–99一致名义成本+承包考核）三处具体发现锚点；引言直接继承 1120 原稿关于气候变化与城镇化、WM/WG 定义及 IWRM 概念的成熟句段，明确区分水动力模型模拟结果。",
    ),
    (
        "§2 Study Area, Data Sources & Analytical Framework",
        "统一地形水位基准（B013/M04）+ 精准披露12组人工核验范围（M16）+ 消除表文重复",
        "统一中英文“中部平原地势低洼、大片区域低于汛期河道洪水位”表述并注明上海市域规划边界；精简 Table 1 与 §2.2 重复罗列；在 §2.3 一次性准确披露 LLM 辅助流程与12组人工核验资料包范围（中文规范表述为“未开展独立双人编码”）。",
    ),
    (
        "§3 Long-Term Historical Evolution (3.1–3.4)",
        "修正朝代归期（M01）+ 校准早期史料颗粒度（B025/D59）+ 复用 1120 历史句段",
        "将南宋淳熙二年（1175）平江设庸田司移归 §3.2 第二阶段（保留北宋1069年水利约束于 §3.1）；以“屡次并存……早期史籍简略、宋明至近现代方志日趋详实”替代绝对化全称判断；直接继承 1120 原稿早期围垦、人口耕地驱动及1985年后城镇化水污染的流畅英文表达。",
    ),
    (
        "§4 Empirical Results (4.1–4.4)",
        "全面落实方志/法规原件勘误（M05–M13）+ 强化两处核心制度机制阐释（D62①②）",
        "校准青浦除涝标准、2000–04实际分担比例、吴巷/溇滩圩地名与“尚未形成完整防线”（B048）；阐明周市一致名义成本系行政核算惯例而非违规做账（B062）；提炼建设动员与长期垦治/日常看护的制度分离（D62①）；准确呈现2011条例第45条“事先征得同意”、白鹤2026并列二级圩区 vs. 内嵌三级人字圩几何层级及与2000年六村管委会的对比（D62②）、园区B标33处三类设施明细。",
    ),
    (
        "§5–§6 Discussion, Limitations & Conclusions",
        "具体化河长制与封闭圩区闸泵运行协同（B080/D62③）+ 校准荷兰联合筹资（M15）+ 精简结论（B096/D63）",
        "§5.1 以“同一批外围闸泵同时调控暴雨防洪与日常河圩水体循环、而河长水质考核与防汛优先开闸分属不同主体”具体阐明协同机制，并分开标注城镇圩区84%排涝流量占比；§5.3 补入荷兰 Deltafonds 与水务局联合资助主干堤防加固；§5.4 删去重复 AI 披露；§6 删去重复单指标警告，收束有力，正文总词数较 v5 净减 47 词。",
    ),
]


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
    esc = re.sub(r"\*\*\*([^*]+)\*\*\*", r"<strong><em>\1</em></strong>", esc)
    esc = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", esc)
    esc = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", esc)
    esc = re.sub(r"(https?://[^\s<)\]]+)", r'<a href="\1" target="_blank" rel="noopener">\1</a>', esc)
    return esc


def img_to_data_uri(img_path: Path) -> str:
    b64 = base64.b64encode(img_path.read_bytes()).decode("ascii")
    return f"data:image/png;base64,{b64}"


def render_note_box(bid: str) -> str:
    return (
        f"<div class='note-box' id='note-box-{bid}'>"
        f"<div class='note-box-bar'>"
        f"<span><strong>{bid} 作者与导师审阅批注</strong>（自动保存至浏览器本地）</span>"
        f"<span><select id='note-tag-{bid}' onchange=\"saveNote('{bid}')\">"
        f"<option value='待修改'>待修改</option>"
        f"<option value='表达润色'>表达润色</option>"
        f"<option value='需核实'>需核实</option>"
        f"<option value='已确认'>已确认</option>"
        f"</select> "
        f"<button class='note-toggle' onclick=\"clearSingleNote('{bid}')\">清空</button></span>"
        f"</div>"
        f"<textarea id='note-ta-{bid}' placeholder='在此记录对本段英文表述、中文译文或图表衔接的审阅意见……' "
        f"oninput=\"saveNote('{bid}')\"></textarea>"
        f"</div>"
    )


def build_all() -> dict:
    en_path = REPO_ROOT / "docs" / "MANUSCRIPT_v5.1_EN.md"
    en_text = en_path.read_text(encoding="utf-8")
    blocks = parse_manuscript_blocks(en_text)

    ref_idx = next(idx for idx, (k, v) in enumerate(blocks) if v == "## References")
    ref_blocks = blocks[ref_idx + 1 :]

    missing_keys = [i for i in range(ref_idx + 1) if i not in ZH_ALL]
    extra_keys = [k for k in ZH_ALL if k > ref_idx or k < 0]
    assert not missing_keys, f"Missing ZH keys: {missing_keys}"
    assert not extra_keys, f"Unexpected ZH keys: {extra_keys}"

    md_out: list[str] = [
        "<!-- SP-17D Strict 1:1 Bilingual Edition of Manuscript v5.1 (docs/MANUSCRIPT_v5.1_EN.md preserved verbatim) -->",
        "",
    ]

    toc_items: list[tuple[str, str, str, int]] = []
    html_parts: list[str] = []

    en_para_count = 0
    zh_para_count = 0
    table_checks: list[dict] = []
    embedded_figs: list[str] = []
    annotatable_blocks: list[str] = []

    for idx in range(ref_idx + 1):
        kind, val = blocks[idx]
        zh_val = ZH_ALL[idx]
        bid = f"B{idx:03d}"

        if kind == "TABLE":
            en_rows = parse_md_table(val)  # type: ignore[arg-type]
            zh_rows = zh_val
            assert isinstance(zh_rows, list), f"Table {bid} ZH must be list"
            assert len(en_rows) == len(zh_rows), f"Table {bid} row mismatch: {len(en_rows)} vs {len(zh_rows)}"
            for r_i, (er, zr) in enumerate(zip(en_rows, zh_rows)):
                assert len(er) == len(zr), f"Table {bid} row {r_i} col mismatch: {len(er)} vs {len(zr)}"
            table_checks.append({
                "block_id": bid,
                "rows": len(en_rows),
                "cols": len(en_rows[0]),
                "cells": sum(len(r) for r in en_rows),
            })
            annotatable_blocks.append(bid)

            md_out.append(f"#### English Table ({bid})")
            md_out.extend(val)  # type: ignore[arg-type]
            md_out.append("")
            md_out.append(f"#### 中文对照表 ({bid})")
            md_out.append("| " + " | ".join(zh_rows[0]) + " |")
            md_out.append("| " + " | ".join(":---" for _ in zh_rows[0]) + " |")
            for zr in zh_rows[1:]:
                md_out.append("| " + " | ".join(zr) + " |")
            md_out.append("")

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
                f"<div class='block-unit tbl-unit' data-block='{bid}'>"
                f"<div class='tbl-head-bar'><span class='bid'>{bid} · Table</span>"
                f"<button class='note-toggle' onclick=\"toggleNote('{bid}')\">✎ 批注</button></div>"
                f"<div class='tbl-wrap'><table class='bi-table'><thead><tr>{th_html}</tr></thead>"
                f"<tbody>{''.join(body_rows_html)}</tbody></table></div>"
                f"{render_note_box(bid)}"
                f"</div>"
            )
            continue

        en_s = str(val)
        zh_s = str(zh_val)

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

        if en_s.startswith("[Insert Fig."):
            m = re.search(r"Fig\.\s*\d+", en_s)
            fig_key = m.group(0) if m else ""
            assert fig_key in MAIN_FIG_MAP, f"Unmapped figure marker: {en_s}"
            fname, cap_idx, tip_zh = MAIN_FIG_MAP[fig_key]
            img_path = FIG_DIR / fname
            assert img_path.exists(), f"Missing SP-17D figure: {img_path}"
            embedded_figs.append(fig_key)
            data_uri = img_to_data_uri(img_path)
            en_cap = str(blocks[cap_idx][1]).lstrip("- ").strip()
            zh_cap = str(ZH_ALL[cap_idx]).lstrip("- ").strip()
            fig_num = fig_key.split()[-1]

            md_out.append(f"> {en_s}")
            md_out.append(f"> {zh_s}")
            md_out.append(f"> ![{fig_key}](../outputs/sp17d/figures/{fname})")
            md_out.append("")

            html_parts.append(
                f"<figure class='fig-card' id='fig-{fig_num}' data-block='{bid}'>"
                f"<div class='fig-top-bar'><span class='fig-badge'>{html.escape(fig_key)}（Manuscript v5.1 主文图件）</span>"
                f"<button class='note-toggle' onclick=\"toggleNote('{bid}')\">✎ 图件批注</button></div>"
                f"<img src='{data_uri}' alt='{html.escape(fig_key)}' loading='lazy'/>"
                f"<figcaption>"
                f"<div class='en-cap'>{md_inline_to_html(en_cap)}</div>"
                f"<div class='zh-cap'>{md_inline_to_html(zh_cap)}</div>"
                f"<div class='companion-tip'><span class='tip-tag'>v5.1 图件说明（非正文译文）</span>{html.escape(tip_zh)}</div>"
                f"</figcaption>"
                f"{render_note_box(bid)}"
                f"</figure>"
            )
            annotatable_blocks.append(bid)
            continue

        en_para_count += 1
        zh_para_count += 1
        annotatable_blocks.append(bid)

        md_out.append(f"**[EN | {bid}]** {en_s}")
        md_out.append("")
        md_out.append(f"**[ZH | {bid}]** {zh_s}")
        md_out.append("")

        extra_cls = (
            " table-title"
            if en_s.startswith("**Table ")
            else (" list-item" if re.match(r"^(?:- |\d+\. )", en_s) else "")
        )
        html_parts.append(
            f"<div class='block-unit' data-block='{bid}'>"
            f"<div class='bi-row{extra_cls}'>"
            f"<div class='en-col'><div class='row-meta'><span class='bid'>{bid}</span>"
            f"<button class='note-toggle' onclick=\"toggleNote('{bid}')\">✎ 批注</button></div>"
            f"<div class='para-body'>{md_inline_to_html(en_s)}</div></div>"
            f"<div class='zh-col'><div class='para-body'>{md_inline_to_html(zh_s)}</div></div>"
            f"</div>"
            f"{render_note_box(bid)}"
            f"</div>"
        )

        if idx in SUPP_FIG_MAP:
            s_key, s_fname, s_tip = SUPP_FIG_MAP[idx]
            s_path = FIG_DIR / s_fname
            assert s_path.exists(), f"Missing SP-17D supp figure: {s_path}"
            embedded_figs.append(s_key)
            s_uri = img_to_data_uri(s_path)
            s_id = s_key.lower().replace(". ", "-")
            md_out.append(f"> ![{s_key}](../outputs/sp17d/figures/{s_fname})")
            md_out.append("")
            html_parts.append(
                f"<figure class='fig-card supp-fig' id='{s_id}'>"
                f"<div class='fig-top-bar'><span class='fig-badge supp'>{html.escape(s_key)}（正式投稿补充材料附图）</span></div>"
                f"<img src='{s_uri}' alt='{html.escape(s_key)}' loading='lazy'/>"
                f"<figcaption>"
                f"<div class='companion-tip'><span class='tip-tag'>v5.1 附图说明（非正文译文）</span>{html.escape(s_tip)}</div>"
                f"</figcaption></figure>"
            )

    ref_html_items = []
    for _, r_val in ref_blocks:
        rs = str(r_val)
        md_out.append(rs)
        ref_html_items.append(f"<li>{md_inline_to_html(rs.lstrip('- ').strip())}</li>")
    html_parts.append(f"<ol class='ref-list'>{''.join(ref_html_items)}</ol>")

    assert len(embedded_figs) == 7, f"Expected 7 embedded figures (Figs. 1-6 + Fig. S1), got {len(embedded_figs)}"

    bi_md_path = REPO_ROOT / "docs" / "MANUSCRIPT_v5.1_BILINGUAL.md"
    bi_md_path.write_text("\n".join(md_out) + "\n", encoding="utf-8")

    glossary_rows_html = "".join(
        f"<tr><td><strong>{html.escape(en_t)}</strong></td><td>{html.escape(zh_t)}</td><td>{html.escape(note)}</td></tr>"
        for en_t, zh_t, note in TERMINOLOGY_GLOSSARY
    )
    companion_cards_html = "".join(
        f"<div class='comp-card'><h4>{html.escape(sec)}</h4><div class='comp-role'>{html.escape(role)}</div><p>{html.escape(desc)}</p></div>"
        for sec, role, desc in CHAPTER_COMPANION_NOTES
    )
    toc_html = "".join(
        f"<a href='#{sid}' class='toc-link toc-l{lvl}'><span class='toc-zh'>{html.escape(zh_t)}</span>"
        f"<span class='toc-en'>{html.escape(en_t)}</span></a>"
        for sid, en_t, zh_t, lvl in toc_items
    )

    reading_html = f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>Manuscript v5.1 严格中英对照阅读与批注版 | Taihu Basin Polder WM–WG</title>
<style>
:root {{
  --bg:#f8fafc; --card:#ffffff; --ink:#0f172a; --muted:#475569; --accent:#1d4ed8;
  --navy:#1e3a5f; --border:#e2e8f0; --zh-bg:#fcfdff; --tip-bg:#f0f9ff; --note-bg:#fffbeb;
}}
* {{ box-sizing:border-box; }}
body {{ margin:0; font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Microsoft YaHei",sans-serif; background:var(--bg); color:var(--ink); line-height:1.74; font-size:15.5px; }}
.layout {{ display:flex; min-height:100vh; }}
aside.toc {{ width:292px; flex-shrink:0; background:#fff; border-right:1px solid var(--border); position:sticky; top:0; height:100vh; overflow-y:auto; padding:16px 12px 36px; }}
aside.toc h3 {{ margin:0 0 8px; font-size:13px; color:var(--navy); letter-spacing:.04em; text-transform:uppercase; padding-bottom:6px; border-bottom:1px solid var(--border); }}
.toc-meta {{ font-size:11.5px; color:var(--muted); margin-bottom:10px; line-height:1.45; }}
.toc-link {{ display:block; padding:5px 8px; margin:2px 0; border-radius:6px; text-decoration:none; color:var(--ink); border-left:2px solid transparent; }}
.toc-link:hover {{ background:#eff6ff; border-left-color:var(--accent); }}
.toc-l2 {{ font-weight:700; font-size:13px; margin-top:7px; }}
.toc-l3 {{ padding-left:15px; font-size:12.4px; }}
.toc-l4 {{ padding-left:24px; font-size:11.8px; color:var(--muted); }}
.toc-en {{ display:block; font-size:10.8px; color:#64748b; font-weight:400; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }}
main {{ flex:1; max-width:1320px; margin:0 auto; padding:20px 30px 80px; }}
.toolbar {{ position:sticky; top:0; z-index:30; background:rgba(248,250,252,.97); backdrop-filter:blur(6px); border-bottom:1px solid var(--border); padding:10px 0 12px; margin-bottom:18px; display:flex; flex-wrap:wrap; gap:8px; align-items:center; justify-content:space-between; }}
.toolbar-left {{ display:flex; flex-direction:column; gap:2px; }}
.meta-badge {{ font-size:13px; color:var(--navy); font-weight:700; }}
.sub-badge {{ font-size:11.5px; color:var(--muted); }}
.btn-group {{ display:flex; gap:5px; flex-wrap:wrap; align-items:center; }}
button.tool-btn {{ border:1px solid #cbd5e1; background:#fff; color:#1e293b; padding:5px 10px; border-radius:6px; cursor:pointer; font-size:12.2px; font-weight:600; transition:all .12s; }}
button.tool-btn:hover {{ background:#f1f5f9; }}
button.tool-btn.active {{ background:var(--navy); color:#fff; border-color:var(--navy); }}
button.tool-btn.companion-btn {{ background:#eff6ff; color:#1d4ed8; border-color:#93c5fd; }}
button.tool-btn.export-btn {{ background:#fefce8; color:#854d0e; border-color:#fde047; }}
.note-count-pill {{ font-size:11.5px; font-weight:700; color:#92400e; background:#fef3c7; border:1px solid #fcd34d; padding:3px 8px; border-radius:999px; }}
.sec-heading {{ margin:30px 0 12px; padding-bottom:6px; border-bottom:2px solid #e2e8f0; }}
.sec-heading.lvl-1 {{ border-bottom:3px solid var(--navy); margin-top:4px; }}
.sec-heading .en-h {{ display:block; color:#0f172a; }}
.sec-heading .zh-h {{ display:block; color:#1e40af; font-size:.90em; margin-top:4px; font-weight:600; }}
.block-unit {{ margin-bottom:12px; }}
.block-unit.has-note .bi-row, .block-unit.has-note .tbl-wrap {{ border-color:#f59e0b; box-shadow:0 0 0 1px rgba(245,158,11,.25); }}
.bi-row {{ display:grid; grid-template-columns:1fr 1fr; gap:20px; background:var(--card); border:1px solid var(--border); border-radius:8px; padding:13px 16px; }}
.bi-row.table-title {{ background:#eff6ff; border-color:#bfdbfe; font-weight:600; }}
.bi-row.list-item {{ border-left:3px solid #3b82f6; }}
.en-col {{ color:#1e293b; font-family:Georgia,"Times New Roman",serif; font-size:.97em; }}
.zh-col {{ color:#0f172a; background:var(--zh-bg); padding-left:14px; border-left:1px dashed #cbd5e1; }}
.row-meta {{ display:flex; align-items:center; justify-content:space-between; margin-bottom:5px; }}
.bid {{ display:inline-block; font-family:monospace; font-size:10.5px; color:#64748b; background:#f1f5f9; padding:1px 5px; border-radius:4px; }}
button.note-toggle {{ border:1px solid #e2e8f0; background:#f8fafc; color:#475569; font-size:11px; padding:2px 7px; border-radius:4px; cursor:pointer; font-family:-apple-system,"PingFang SC",sans-serif; }}
button.note-toggle:hover {{ background:#fef3c7; border-color:#f59e0b; color:#92400e; }}
.block-unit.has-note button.note-toggle {{ background:#fef3c7; border-color:#f59e0b; color:#92400e; font-weight:700; }}
.note-box {{ display:none; background:var(--note-bg); border:1px solid #fcd34d; border-top:none; border-radius:0 0 8px 8px; padding:10px 14px; margin-top:-4px; }}
.note-box.open {{ display:block; }}
.note-box-bar {{ display:flex; align-items:center; justify-content:space-between; gap:8px; margin-bottom:6px; font-size:12px; color:#92400e; }}
.note-box select {{ font-size:12px; padding:2px 6px; border:1px solid #fcd34d; border-radius:4px; background:#fff; color:#78350f; }}
.note-box textarea {{ width:100%; min-height:60px; padding:7px 9px; border:1px solid #fbbf24; border-radius:6px; font-family:inherit; font-size:13px; line-height:1.5; resize:vertical; background:#fff; }}
.tbl-head-bar {{ display:flex; align-items:center; justify-content:space-between; padding:6px 10px; background:#f1f5f9; border:1px solid var(--border); border-bottom:none; border-radius:8px 8px 0 0; }}
.tbl-wrap {{ overflow-x:auto; background:#fff; border:1px solid var(--border); border-radius:0 0 8px 8px; }}
table.bi-table {{ width:100%; border-collapse:collapse; font-size:13px; }}
table.bi-table th {{ background:var(--navy); color:#fff; text-align:left; padding:9px 10px; vertical-align:top; }}
table.bi-table th .zh-cell {{ color:#dbeafe; font-weight:500; margin-top:4px; border-top:1px solid rgba(255,255,255,.22); padding-top:3px; }}
table.bi-table td {{ border-top:1px solid #e2e8f0; border-right:1px solid #f1f5f9; padding:8px 10px; vertical-align:top; }}
table.bi-table tr:nth-child(even) td {{ background:#f8fafc; }}
table.bi-table td .en-cell {{ font-family:Georgia,serif; color:#334155; font-size:12.4px; margin-bottom:5px; }}
table.bi-table td .zh-cell {{ color:#0f172a; border-top:1px dashed #cbd5e1; padding-top:5px; }}
figure.fig-card {{ margin:18px 0 24px; background:#fff; border:1px solid #cbd5e1; border-radius:10px; padding:14px 16px; }}
figure.fig-card.supp-fig {{ border-style:dashed; border-color:#94a3b8; background:#fcfcfd; }}
.fig-top-bar {{ display:flex; align-items:center; justify-content:space-between; margin-bottom:10px; }}
.fig-badge {{ font-size:12px; font-weight:700; color:#fff; background:var(--navy); padding:2px 9px; border-radius:4px; }}
.fig-badge.supp {{ background:#475569; }}
figure.fig-card img {{ width:100%; height:auto; display:block; border:1px solid #e2e8f0; border-radius:6px; }}
figure.fig-card figcaption {{ margin-top:11px; font-size:13.4px; }}
.en-cap {{ font-family:Georgia,serif; color:#334155; margin-bottom:7px; }}
.zh-cap {{ color:#0f172a; padding-top:6px; border-top:1px dashed #cbd5e1; }}
.companion-tip {{ margin-top:9px; background:var(--tip-bg); border-left:3px solid #0284c7; padding:7px 11px; border-radius:4px; font-size:12.6px; color:#0c4a6e; }}
.tip-tag {{ display:inline-block; font-weight:700; font-size:11px; background:#0284c7; color:#fff; padding:1px 6px; border-radius:3px; margin-right:7px; }}
body.hide-tips .companion-tip {{ display:none; }}
body.filter-noted .block-unit:not(.has-note), body.filter-noted figure.fig-card:not(.has-note) {{ display:none; }}
ol.ref-list {{ background:#fff; border:1px solid var(--border); border-radius:8px; padding:18px 22px 18px 40px; font-size:12.8px; font-family:Georgia,serif; line-height:1.6; }}
ol.ref-list li {{ margin-bottom:5px; }}
body.mode-stacked .bi-row {{ grid-template-columns:1fr; gap:8px; }}
body.mode-stacked .zh-col {{ border-left:none; border-top:1px dashed #cbd5e1; padding-left:0; padding-top:8px; }}
body.mode-zh .en-col .para-body, body.mode-zh .en-cell, body.mode-zh .en-cap, body.mode-zh .en-h {{ display:none; }}
body.mode-zh .bi-row {{ grid-template-columns:1fr; gap:4px; }}
body.mode-zh .zh-col {{ border-left:none; padding-left:0; }}
body.mode-en .zh-col, body.mode-en .zh-cell, body.mode-en .zh-cap, body.mode-en .zh-h {{ display:none; }}
body.mode-en .bi-row {{ grid-template-columns:1fr; }}
.drawer-backdrop {{ display:none; position:fixed; inset:0; background:rgba(15,23,42,.38); z-index:45; }}
.drawer-backdrop.open {{ display:block; }}
aside.companion-drawer {{ display:none; position:fixed; top:0; right:0; width:540px; max-width:94vw; height:100vh; background:#fff; z-index:50; box-shadow:-6px 0 28px rgba(15,23,42,.18); flex-direction:column; }}
aside.companion-drawer.open {{ display:flex; }}
.drawer-header {{ padding:14px 18px; background:var(--navy); color:#fff; display:flex; align-items:center; justify-content:space-between; }}
.drawer-header h3 {{ margin:0; font-size:15px; }}
.drawer-sub {{ font-size:11.5px; color:#bfdbfe; margin-top:2px; }}
.drawer-close {{ background:transparent; border:1px solid rgba(255,255,255,.35); color:#fff; padding:4px 10px; border-radius:5px; cursor:pointer; font-size:12.5px; }}
.drawer-tabs {{ display:flex; border-bottom:1px solid var(--border); background:#f8fafc; }}
.drawer-tab {{ flex:1; padding:10px; border:none; background:transparent; cursor:pointer; font-size:13px; font-weight:600; color:var(--muted); border-bottom:2px solid transparent; }}
.drawer-tab.active {{ color:var(--navy); border-bottom-color:var(--accent); background:#fff; }}
.drawer-body {{ flex:1; overflow-y:auto; padding:16px 18px 36px; font-size:13.2px; }}
.drawer-pane {{ display:none; }}
.drawer-pane.active {{ display:block; }}
.sep-notice {{ background:#eff6ff; border:1px solid #bfdbfe; color:#1e40af; border-radius:6px; padding:8px 11px; font-size:12.2px; margin-bottom:12px; }}
table.gloss-table {{ width:100%; border-collapse:collapse; font-size:12.4px; }}
table.gloss-table th {{ background:#f1f5f9; color:var(--navy); text-align:left; padding:7px 8px; border-bottom:2px solid #cbd5e1; }}
table.gloss-table td {{ padding:7px 8px; border-bottom:1px solid #e2e8f0; vertical-align:top; }}
.comp-card {{ background:#f8fafc; border:1px solid var(--border); border-radius:7px; padding:11px 13px; margin-bottom:10px; }}
.comp-card h4 {{ margin:0 0 3px; font-size:13.5px; color:var(--navy); }}
.comp-role {{ font-size:12px; font-weight:700; color:#1d4ed8; margin-bottom:5px; }}
.comp-card p {{ margin:0; font-size:12.6px; color:#334155; }}
@media (max-width:1040px) {{ aside.toc {{ display:none; }} .bi-row {{ grid-template-columns:1fr; }} main {{ padding:14px; }} }}
@media print {{ aside.toc, .toolbar, .note-toggle, .note-box, aside.companion-drawer, .drawer-backdrop {{ display:none !important; }} main {{ max-width:none; padding:0; }} }}
</style>
</head>
<body class="mode-side">
<div class="layout">
  <aside class="toc">
    <h3>章节导航 · Contents</h3>
    <div class="toc-meta">Manuscript v5.1 定点修订版（SP-17D）<br/>6 张主图 · 1 张补充附图 · 2 张精简主表 · {len(ref_blocks)} 条文献</div>
    {toc_html}
  </aside>
  <main>
    <div class="toolbar">
      <div class="toolbar-left">
        <div class="meta-badge">Manuscript v5.1 严格逐段中英对照阅读与批注版（SP-17D Author-Led Targeted Revision）</div>
        <div class="sub-badge">保护 v5 叙事成果 · 落实作者31条意见与SP-17C科学勘误 · 支持逐段批注导出（独立存储键） · 导读严格独立分区</div>
      </div>
      <div class="btn-group">
        <button class="tool-btn active" data-mode="side" onclick="setMode('side',this)">双栏并排</button>
        <button class="tool-btn" data-mode="stacked" onclick="setMode('stacked',this)">上下逐段</button>
        <button class="tool-btn" data-mode="zh" onclick="setMode('zh',this)">仅中文</button>
        <button class="tool-btn" data-mode="en" onclick="setMode('en',this)">仅英文</button>
        <button class="tool-btn" onclick="adjFont(1)">A+</button>
        <button class="tool-btn" onclick="adjFont(-1)">A-</button>
        <button class="tool-btn" id="btnTips" onclick="toggleTips()">隐藏图件说明</button>
        <button class="tool-btn companion-btn" onclick="openDrawer()">术语表与 v5.1 导读</button>
        <span class="note-count-pill" id="noteCountPill">批注 0</span>
        <button class="tool-btn" id="btnFilterNoted" onclick="toggleFilterNoted()">仅看已批注</button>
        <button class="tool-btn export-btn" onclick="exportNotes('md')">导出批注 .md</button>
        <button class="tool-btn export-btn" onclick="exportNotes('json')">导出 .json</button>
      </div>
    </div>
    {''.join(html_parts)}
  </main>
</div>

<div class="drawer-backdrop" id="drawerBackdrop" onclick="closeDrawer()"></div>
<aside class="companion-drawer" id="companionDrawer" aria-label="术语表与带读面板">
  <div class="drawer-header">
    <div>
      <h3>术语表与 Manuscript v5.1 定点修订导读（独立辅助区）</h3>
      <div class="drawer-sub">严格独立于正式中英对照正文，供作者与导师协作审阅 v5.1 使用</div>
    </div>
    <button class="drawer-close" onclick="closeDrawer()">关闭 ✕</button>
  </div>
  <div class="drawer-tabs">
    <button class="drawer-tab active" onclick="switchDrawerTab('glossary',this)">统一术语对照表（{len(TERMINOLOGY_GLOSSARY)}项）</button>
    <button class="drawer-tab" onclick="switchDrawerTab('companion',this)">章节定点修订要点说明</button>
  </div>
  <div class="drawer-body">
    <div class="drawer-pane active" id="pane-glossary">
      <div class="sep-notice">说明：本术语表用于约束全稿 WM、WG、制度适配、河长制、所有制及历史地名的统一中英翻译，不属于论文正式正文。</div>
      <table class="gloss-table">
        <thead><tr><th style="width:32%">English Term</th><th style="width:24%">统一中文译名</th><th>界定与译法说明</th></tr></thead>
        <tbody>{glossary_rows_html}</tbody>
      </table>
    </div>
    <div class="drawer-pane" id="pane-companion">
      <div class="sep-notice">说明：以下内容为面向作者与导师的独立阅读辅助与 v5 → v5.1 修订说明，与左侧正式逐段译文完全分离。</div>
      {companion_cards_html}
    </div>
  </div>
</aside>

<script>
const STORAGE_KEY = 'sp17d_v5_1_author_notes_v1';
let fs = 15.5;
let notes = {{}};
try {{
  notes = JSON.parse(localStorage.getItem(STORAGE_KEY) || '{{}}');
}} catch (e) {{
  notes = {{}};
}}

function setMode(m, btn) {{
  const preserve = ['hide-tips', 'filter-noted'].filter(c => document.body.classList.contains(c));
  document.body.className = ['mode-' + m].concat(preserve).join(' ');
  document.querySelectorAll('.btn-group button[data-mode]').forEach(b => b.classList.remove('active'));
  if (btn) btn.classList.add('active');
}}

function adjFont(d) {{
  fs = Math.min(20, Math.max(13, fs + d));
  document.body.style.fontSize = fs + 'px';
}}

function toggleTips() {{
  const hidden = document.body.classList.toggle('hide-tips');
  const btn = document.getElementById('btnTips');
  if (btn) btn.textContent = hidden ? '显示图件说明' : '隐藏图件说明';
}}

function toggleFilterNoted() {{
  const active = document.body.classList.toggle('filter-noted');
  const btn = document.getElementById('btnFilterNoted');
  if (btn) btn.classList.toggle('active', active);
}}

function openDrawer() {{
  document.getElementById('drawerBackdrop').classList.add('open');
  document.getElementById('companionDrawer').classList.add('open');
}}

function closeDrawer() {{
  document.getElementById('drawerBackdrop').classList.remove('open');
  document.getElementById('companionDrawer').classList.remove('open');
}}

function switchDrawerTab(tab, btn) {{
  document.querySelectorAll('.drawer-tab').forEach(b => b.classList.remove('active'));
  document.querySelectorAll('.drawer-pane').forEach(p => p.classList.remove('active'));
  if (btn) btn.classList.add('active');
  const pane = document.getElementById('pane-' + tab);
  if (pane) pane.classList.add('active');
}}

function toggleNote(bid) {{
  const box = document.getElementById('note-box-' + bid);
  if (!box) return;
  box.classList.toggle('open');
  if (box.classList.contains('open')) {{
    const ta = box.querySelector('textarea');
    if (ta) ta.focus();
  }}
}}

function saveNote(bid) {{
  const ta = document.getElementById('note-ta-' + bid);
  const sel = document.getElementById('note-tag-' + bid);
  if (!ta || !sel) return;
  const text = ta.value.trim();
  const tag = sel.value;
  if (!text) {{
    delete notes[bid];
  }} else {{
    notes[bid] = {{ tag: tag, text: text, updated: new Date().toISOString() }};
  }}
  try {{ localStorage.setItem(STORAGE_KEY, JSON.stringify(notes)); }} catch (e) {{}}
  refreshNoteStates();
}}

function clearSingleNote(bid) {{
  const ta = document.getElementById('note-ta-' + bid);
  if (ta) ta.value = '';
  delete notes[bid];
  try {{ localStorage.setItem(STORAGE_KEY, JSON.stringify(notes)); }} catch (e) {{}}
  refreshNoteStates();
}}

function refreshNoteStates() {{
  let count = 0;
  document.querySelectorAll('[data-block]').forEach(el => {{
    const bid = el.getAttribute('data-block');
    const item = notes[bid];
    const has = Boolean(item && item.text && item.text.trim());
    el.classList.toggle('has-note', has);
    if (has) count += 1;
  }});
  const pill = document.getElementById('noteCountPill');
  if (pill) pill.textContent = '批注 ' + count;
}}

function hydrateNotes() {{
  Object.keys(notes).forEach(bid => {{
    const item = notes[bid];
    const ta = document.getElementById('note-ta-' + bid);
    const sel = document.getElementById('note-tag-' + bid);
    if (ta && item && item.text) ta.value = item.text;
    if (sel && item && item.tag) sel.value = item.tag;
  }});
  refreshNoteStates();
}}

function buildExportPayload(fmt) {{
  const keys = Object.keys(notes).sort();
  if (fmt === 'json') {{
    return JSON.stringify({{
      manuscript_version: 'v5.1',
      exported_at: new Date().toISOString(),
      note_count: keys.length,
      notes: notes
    }}, null, 2);
  }}
  const lines = [
    '# Manuscript v5.1 作者与导师逐段审阅意见记录',
    '',
    '- 导出时间：' + new Date().toISOString(),
    '- 批注总数：' + keys.length,
    ''
  ];
  keys.forEach(bid => {{
    const item = notes[bid];
    lines.push('## ' + bid + ' [' + (item.tag || '待修改') + ']');
    lines.push(item.text);
    lines.push('');
  }});
  return lines.join('\\n');
}}

function exportNotes(fmt) {{
  const keys = Object.keys(notes);
  if (keys.length === 0) {{
    alert('当前尚未记录任何段落批注。请点击任意段落右上角的“✎ 批注”开始记录。');
    return;
  }}
  const content = buildExportPayload(fmt);
  const mime = fmt === 'json' ? 'application/json;charset=utf-8' : 'text/markdown;charset=utf-8';
  const ext = fmt === 'json' ? 'json' : 'md';
  const blob = new Blob([content], {{ type: mime }});
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = 'MANUSCRIPT_v5.1_AUTHOR_NOTES.' + ext;
  document.body.appendChild(a);
  a.click();
  document.body.removeChild(a);
  setTimeout(() => URL.revokeObjectURL(url), 500);
}}

document.addEventListener('DOMContentLoaded', hydrateNotes);
</script>
</body>
</html>"""

    html_repo_path = OUT_SP17D / "MANUSCRIPT_v5.1_READING_EDITION.html"
    html_repo_path.write_text(reading_html, encoding="utf-8")

    # Optional local author export directory passed via environment variable (never hardcoded in repo)
    local_env = os.environ.get("SP17D_LOCAL_EXPORT_DIR", "").strip()
    if local_env:
        local_dir = Path(local_env)
        if local_dir.parent.exists():
            local_dir.mkdir(parents=True, exist_ok=True)
            (local_dir / "MANUSCRIPT_v5.1_READING_EDITION.html").write_text(reading_html, encoding="utf-8")
            shutil.copy2(en_path, local_dir / "MANUSCRIPT_v5.1_EN.md")
            shutil.copy2(bi_md_path, local_dir / "MANUSCRIPT_v5.1_BILINGUAL.md")

    key_anchors = [
        "36,895", "746.93", "7.446", "180.2", "0.357", "214,000", "33.2%", "26.8%",
        "14/15", "4/5", "11.73", "4.94", "42.1%", "15.48%", "132.7", "6,175",
        "5,643", "2,106", "11,486", "3.00", "2.90", "2.80", "13.82", "1,842", "505",
        "17,420", "20,664", "49.93%", "1175", "1069",
    ]
    zh_only_lines = "\n".join(
        l for l in bi_md_path.read_text(encoding="utf-8").splitlines()
        if l.startswith("**[ZH |") or ("|" in l and any("\u4e00" <= c <= "\u9fff" for c in l))
    )
    missing_in_zh = [tok for tok in key_anchors if tok not in zh_only_lines]
    assert not missing_in_zh, f"Missing numeric anchors in ZH: {missing_in_zh}"

    # Verify proper place names and banned terms in ZH
    assert "吴巷" in zh_only_lines and "五巷" not in zh_only_lines, "Wuxiang ZH calibration failed"
    assert "溇滩圩" in zh_only_lines and "浪滩圩" not in zh_only_lines, "Loutan ZH calibration failed"
    assert "合龙" not in zh_only_lines, "B048 '合龙' must not appear in ZH"
    assert "盲编" not in zh_only_lines, "M16 '盲编' must not appear in ZH"

    metrics = {
        "source_manuscript": "docs/MANUSCRIPT_v5.1_EN.md",
        "total_source_blocks": len(blocks),
        "pre_ref_blocks_translated": ref_idx + 1,
        "en_paragraphs_and_items": en_para_count,
        "zh_paragraphs_and_items": zh_para_count,
        "tables_checked": table_checks,
        "total_table_cells_bilingual": sum(t["cells"] for t in table_checks),
        "embedded_figures_count": len(embedded_figs),
        "embedded_figures": embedded_figs,
        "references_preserved": len(ref_blocks),
        "annotatable_blocks": len(annotatable_blocks),
        "terminology_entries": len(TERMINOLOGY_GLOSSARY),
        "companion_notes_entries": len(CHAPTER_COMPANION_NOTES),
        "key_numeric_anchors_checked": len(key_anchors),
        "missing_numeric_anchors_in_zh": missing_in_zh,
        "bilingual_md_path": str(bi_md_path.relative_to(REPO_ROOT)).replace("\\", "/"),
        "reading_html_path": str(html_repo_path.relative_to(REPO_ROOT)).replace("\\", "/"),
        "reading_html_bytes": html_repo_path.stat().st_size,
    }
    (OUT_SP17D / "sp17d_bilingual_qc_metrics.json").write_text(
        json.dumps(metrics, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return metrics


if __name__ == "__main__":
    res = build_all()
    print(json.dumps(res, ensure_ascii=False, indent=2))
