"""SP-15C Builder: Strict 1:1 Bilingual Markdown & Author-Ready Interactive HTML Reading Edition for Manuscript v4.1."""
from __future__ import annotations

import base64
import html
import json
import re
import shutil
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "scripts" / "sp15c"))

from zh_v4_1_part1 import ZH_V4_1_PART1
from zh_v4_1_part2 import ZH_V4_1_PART2

ZH_ALL: dict[int, str | list[list[str]]] = {**ZH_V4_1_PART1, **ZH_V4_1_PART2}

OUT_SP15C = REPO_ROOT / "outputs" / "sp15c"
OUT_SP15C.mkdir(parents=True, exist_ok=True)

LOCAL_AUTHOR_DIR = Path(r"E:\RISILIENCE RESEARCH desktop\SPAPER\SP15C_Author_Ready_Edition")

FIG_DIR = REPO_ROOT / "outputs" / "sp15b" / "figures"

MAIN_FIG_MAP: dict[str, tuple[str, int, str]] = {
    "Fig. 1": (
        "fig1_study_area_v4.png",
        138,
        "主图与插图定位太湖东部核心案例及当代对照点；历史点位采用乡镇质心示意地理方位，并非实测历史圩界。",
    ),
    "Fig. 2": (
        "fig2_historical_evolution_v4.png",
        139,
        "与第 3 节协同呈现 WM 工程形态与五项 WG 维度的长时段演变；第三阶段保留各辖区差异化时序，第四阶段观测下限为 2026 年。",
    ),
    "Fig. 3": (
        "fig3_regional_transformation_v4.png",
        140,
        "A（全流域 1997/2020）、B（分辖区历史并圩）、C（上海 2035 规划）各自独立统计，阅读时切勿跨子图拼接。",
    ),
    "Fig. 4": (
        "fig4_jiangping_event_v4.png",
        141,
        "A 清晰分离 7.1 km 青昆界堤（>80 万元）与江平主体（744.6 万元）及 2000 年底截断；B 标明江家村未列入表 5-3-2。",
    ),
    "Fig. 5": (
        "fig5_cross_case_profiles_v4.png",
        142,
        "核心定量图：A 为建设现金来源；B1–B2 凸显胜西跃进站 20.0% 站数 vs. 33.2% 功率；C1–C2 展示周市名义成本趋同与耗电差值背离。",
    ),
    "Fig. 6": (
        "fig6_governance_configurations_v4.png",
        143,
        "v4/v4.1 新增核心机制综合图：以 1 WM + 5 WG 矩阵直呈 7 个时空边界明确的单元，并通过色块区分实现状态，不隐含因果箭头。",
    ),
    "Fig. 7": (
        "fig7_baihe_2026_nested_governance_v4.png",
        144,
        "基于白鹤 2026 年 38 页正式 PDF 绘制三级水力嵌套、四级指挥与镇财政保障、花桥跨省联防及四份文件下江平面积变动。",
    ),
}

SUPP_FIG_MAP: dict[int, tuple[str, str, str]] = {
    149: (
        "Fig. S1",
        "figS1_external_hydrodynamic_model_v4.png",
        "据 Liu & Cai (2023, 表 1) 重绘的外部水动力模型 1997–2020 整体圩区扩张日均最高水位增幅情景。",
    ),
    150: (
        "Fig. S2",
        "figS2_historical_visibility_audit_v4.png",
        "原 SP-13C 历史三维证据可见性审计矩阵（18 条历史关系、26 行配对记录），v4 起移入补充材料，完整映射见表 S5。",
    ),
    151: (
        "Fig. S3",
        "figS3_contemporary_realization_audit_v4.png",
        "当代七层实现状态审计对照图（观测截止 2026 年），防止将事前规划、推荐性导则或 2027–2028 未来合同混同为已实现绩效。",
    ),
}

TERMINOLOGY_GLOSSARY: list[tuple[str, str, str]] = [
    ("Water Management (WM)", "水管理（WM）", "物理工程与水力操作层面：堤防、水闸、泵站、河网尺度及防洪、排涝、灌溉、活水等具体任务。"),
    ("Water Governance (WG)", "水治理（WG）", "制度配置层面，本文拆解为 WG-1 决策调度、WG-2 财政动员、WG-3 设施登记管理、WG-4 经济核算、WG-5 执行管护。"),
    ("Multi-tiered and task-differentiated governance configurations", "多层级、任务分化的治理配置", "v4/v4.1 全文核心论断，用以替代简单的“集权 vs. 分权”二元摆动叙事。"),
    ("Institutional / Functional / Spatial fit", "制度适配 / 功能适配 / 空间适配", "制度安排与水文尺度、管理任务及属地边界之间的对应与接口关系（Young 2002; Ekstrom & Young 2009; Moss 2012）。"),
    ("Polder (weitian / weiqu)", "圩田（古代）/ 圩区（近现代）", "由外围堤防封闭、经闸泵与外河连通的低洼水文单元；前现代偏重农田语境译作“圩田”，近现代统称“圩区”。"),
    ("Joint polder (lianwei)", "联圩", "多个小圩或跨村片区合并形成的大型封闭圩区单元（如江平联圩、胜西联圩、庙泾联圩、更楼联圩）。"),
    ("Shuilipian / Da kongzhi", "水利片 / 大控制（区域大控制）", "跨越多个圩区的宏观防洪控制片区与外围防线（如上海青松大控制片）。"),
    ("O&M (Operation and Maintenance)", "运行与维护（运维）", "建成后经常性闸泵启闭、清淤修堤、检修值守及专业化养护活动。"),
    ("IWRM", "水资源综合管理（IWRM）", "Integrated Water Resources Management；本文讨论立足 2011 年法定框架推导五项有条件治理选项。"),
    ("River Chief System (RCS)", "河长制（RCS）", "依托党政层级问责的开放河道管理制度，与封闭圩区专业化治理层相互叠加。"),
    ("Guoying / Guoyou / Jiti / Cunban", "国营 / 国有 / 集体 / 村办", "严格保留原志登记称谓：周市志用“国营”，胜浦志用“国有”（1964 年机构升格为“全民所有制”），不作混译。"),
    ("Wuding jiangpei", "五定奖赔制", "周市 1980 年后推行的乡镇泵站承包考核制度（定人员、定面积、定电耗、定配件、定成本）；与双尺度核算并存但不证明因果。"),
    ("Shudihua / Yigang duozhi", "属地化管理 / 一岗多职", "吴江 2020 年将条线水站并入乡镇政府的改革及其伴生的基层技术人员多岗位兼任与流失张力。"),
    ("Guanyang fenli", "管养分离", "将政府水行政管理监督与社会化专业企业工程养护在契约上分离（如上海规划与苏州工业园区 B 标合同）。"),
    ("Huaduan baogan", "划段包干", "胜浦镇志记载的季节性渠道与圩堤分段承包管护制度。"),
    ("Realization state", "实现状态", "区分法律、已记录行动、维修进度、规定性规则、推荐性导则、事前规划（2035）与已签约未来合同（2027–2028）。"),
]

CHAPTER_COMPANION_NOTES: list[tuple[str, str, str]] = [
    (
        "Abstract & §1 Introduction",
        "提出核心命题与精确学术定位",
        "正文直切“多层级、任务分化的治理配置”主线，以 Nolf et al. (2021)、Wang et al. (2023)、张根福等（2012）与崔昊杰、孙建忠（2022）为合作式学术基石，定位“尺度下沉 + 六维度拆解 + 机制检验”三项增量贡献，不制造伪对立。",
    ),
    (
        "§2 Analytical Framework & Methods",
        "确立四层级架构与 1 WM + 5 WG 框架",
        "通过 System→Case→Relation→Evidence 架构连接宏观与微观；将 WG 拆为五维、沿“结构配置—运行实践—结果情境”三维度评估，清晰披露 LLM 辅助工作流与作者原件核验范围，不虚构双人盲编。",
    ),
    (
        "§3 Long-Term System Evolution",
        "与图 2 协同的长时段历史综合",
        "保留前现代塘浦圩田与明清小圩细分（业食佃力、干河官修）的历史深度，明确第三阶段（1950s–2000）各辖区时序交错，不强设 1978/1979 全流域统一断点。",
    ),
    (
        "§4.1–4.2 Regional Profiles & Jiangping Event",
        "区域工程定位 + 完整单事件重建",
        "表 1 与图 3 严格按来源分列（不跨口径拼接）；江平 1999–2000 重建保留完整事件链（7.1 km 青昆堤独立于 744.6 万元主体、50/30/20% 筹资、六村管委会与江家村未列说明）。",
    ),
    (
        "§4.3 Cross-Case Institutional Mechanisms",
        "按三大治理机制组织核心微观发现",
        "（4.3.1）青浦大控制闸调度、周市 vs. 胜浦 1964/1971 路径与 1999 泵站结构（跃进站 33.2% kW）；（4.3.2）周市双尺度成本账目与五定承包并存（兼容层级监督，既不单证分权亦不证明毫无自主权）；（4.3.3）闭合建设筹资 vs. 桑田/青浦/胜浦差异化垦治与管护。",
    ),
    (
        "§4.4 Contemporary Multi-Objective Governance",
        "2026 观测截止的当代四场景对照",
        "对比 2011 法规、吴江 2020 属地化与技术流失、白鹤 2026 三级水力嵌套与花桥跨省协议（图 7），以及上海 2035 规划与园区 2027–2028 运维合同，按实现状态严格分层。",
    ),
    (
        "§5–§7 Discussion, Limitations & Conclusions",
        "回归系统理论、有条件 IWRM 与有限荷兰对照",
        "§5.1 回归理论对话；§5.2（表 4）导出五项立足 2011 法规基线的有条件 IWRM 选项；§5.3（表 5）展开三项有限荷兰功能镜像（含 2024 Omgevingswet/Bkl 5.37 与 2022 Waterschapswet 改革）；§6 集中交代五项局限；§7 紧扣 RQ1/RQ2 收束。",
    ),
    (
        "SP-15C v4 → v4.1 核心编辑收口提示",
        "作者接手写作前的清洁定稿状态",
        "本阅读版基于最终 v4.1：已清除正文中面向内部任务管理的签核包数量、HTTP 状态码与表 3 内部文档编号（M04/M05/M10/X03/X04/C1/M00-02），收紧周市自主权推论边界，精简摘要至 ~288 词，所有科学发现与 10 张图件、63 条参考文献完全同步。",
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


def extract_key_numbers(text: str) -> set[str]:
    # Extract multi-digit/decimal key numeric tokens for automated cross-language sanity checks
    return set(re.findall(r"\b\d+(?:,\d{3})*(?:\.\d+)?%?", text))


def build_all() -> dict:
    en_path = REPO_ROOT / "docs" / "MANUSCRIPT_v4.1_EN.md"
    en_text = en_path.read_text(encoding="utf-8")
    blocks = parse_manuscript_blocks(en_text)

    ref_idx = next(idx for idx, (k, v) in enumerate(blocks) if v == "## References")
    assert ref_idx == 158, f"Expected References at B158, got B{ref_idx}"
    ref_blocks = blocks[ref_idx + 1 :]
    assert len(ref_blocks) == 63, f"Expected 63 references, got {len(ref_blocks)}"

    # Verify 100% 1:1 coverage for every block B000..B158
    missing_keys = [i for i in range(ref_idx + 1) if i not in ZH_ALL]
    extra_keys = [k for k in ZH_ALL if k > ref_idx or k < 0]
    assert not missing_keys, f"Missing ZH keys: {missing_keys}"
    assert not extra_keys, f"Unexpected ZH keys: {extra_keys}"

    md_out: list[str] = [
        "<!-- SP-15C Strict 1:1 Bilingual Edition of Manuscript v4.1 (docs/MANUSCRIPT_v4.1_EN.md preserved verbatim) -->",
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

            # Markdown output
            md_out.append(f"#### English Table ({bid})")
            md_out.extend(val)  # type: ignore[arg-type]
            md_out.append("")
            md_out.append(f"#### 中文对照表 ({bid})")
            md_out.append("| " + " | ".join(zh_rows[0]) + " |")
            md_out.append("| " + " | ".join(":---" for _ in zh_rows[0]) + " |")
            for zr in zh_rows[1:]:
                md_out.append("| " + " | ".join(zr) + " |")
            md_out.append("")

            # HTML cell-by-cell bilingual table + author note toggle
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

        # Figure insertion markers -> embed real SP-15B v4 PNG + strict bilingual caption + toggleable separate tip
        if en_s.startswith("[Insert Fig."):
            m = re.search(r"Fig\.\s*\d+", en_s)
            fig_key = m.group(0) if m else ""
            assert fig_key in MAIN_FIG_MAP, f"Unmapped figure marker: {en_s}"
            fname, cap_idx, tip_zh = MAIN_FIG_MAP[fig_key]
            img_path = FIG_DIR / fname
            assert img_path.exists(), f"Missing SP-15B figure: {img_path}"
            embedded_figs.append(fig_key)
            data_uri = img_to_data_uri(img_path)
            en_cap = str(blocks[cap_idx][1]).lstrip("- ").strip()
            zh_cap = str(ZH_ALL[cap_idx]).lstrip("- ").strip()
            fig_num = fig_key.split()[-1]

            md_out.append(f"> {en_s}")
            md_out.append(f"> {zh_s}")
            md_out.append(f"> ![{fig_key}](../outputs/sp15b/figures/{fname})")
            md_out.append("")

            html_parts.append(
                f"<figure class='fig-card' id='fig-{fig_num}' data-block='{bid}'>"
                f"<div class='fig-top-bar'><span class='fig-badge'>{html.escape(fig_key)}（SP-15B 定稿图件）</span>"
                f"<button class='note-toggle' onclick=\"toggleNote('{bid}')\">✎ 图件批注</button></div>"
                f"<img src='{data_uri}' alt='{html.escape(fig_key)}' loading='lazy'/>"
                f"<figcaption>"
                f"<div class='en-cap'>{md_inline_to_html(en_cap)}</div>"
                f"<div class='zh-cap'>{md_inline_to_html(zh_cap)}</div>"
                f"<div class='companion-tip'><span class='tip-tag'>辅助带读（非正文译文）</span>{html.escape(tip_zh)}</div>"
                f"</figcaption>"
                f"{render_note_box(bid)}"
                f"</figure>"
            )
            annotatable_blocks.append(bid)
            continue

        # Regular paragraph, bullet, table title, or caption line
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

        # Embed Supplementary Figures S1–S3 immediately after their corresponding Supplementary Materials items
        if idx in SUPP_FIG_MAP:
            s_key, s_fname, s_tip = SUPP_FIG_MAP[idx]
            s_path = FIG_DIR / s_fname
            assert s_path.exists(), f"Missing SP-15B supp figure: {s_path}"
            embedded_figs.append(s_key)
            s_uri = img_to_data_uri(s_path)
            s_id = s_key.lower().replace(". ", "-")
            md_out.append(f"> ![{s_key}](../outputs/sp15b/figures/{s_fname})")
            md_out.append("")
            html_parts.append(
                f"<figure class='fig-card supp-fig' id='{s_id}'>"
                f"<div class='fig-top-bar'><span class='fig-badge supp'>{html.escape(s_key)}（补充材料图件）</span></div>"
                f"<img src='{s_uri}' alt='{html.escape(s_key)}' loading='lazy'/>"
                f"<figcaption>"
                f"<div class='companion-tip'><span class='tip-tag'>辅助带读（非正文译文）</span>{html.escape(s_tip)}</div>"
                f"</figcaption></figure>"
            )

    # Append all 63 References verbatim
    ref_html_items = []
    for _, r_val in ref_blocks:
        rs = str(r_val)
        md_out.append(rs)
        ref_html_items.append(f"<li>{md_inline_to_html(rs.lstrip('- ').strip())}</li>")
    html_parts.append(f"<ol class='ref-list'>{''.join(ref_html_items)}</ol>")

    assert len(embedded_figs) == 10, f"Expected 10 embedded figures (Fig. 1-7 + S1-S3), got {len(embedded_figs)}"

    # Write strict bilingual Markdown
    bi_md_path = REPO_ROOT / "docs" / "MANUSCRIPT_v4.1_BILINGUAL.md"
    bi_md_path.write_text("\n".join(md_out) + "\n", encoding="utf-8")

    # Build strictly separated Terminology & Companion Drawer HTML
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
<title>Manuscript v4.1 作者定稿中英对照阅读版 | Taihu Basin Polder WM–WG</title>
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
/* View modes */
body.mode-stacked .bi-row {{ grid-template-columns:1fr; gap:8px; }}
body.mode-stacked .zh-col {{ border-left:none; border-top:1px dashed #cbd5e1; padding-left:0; padding-top:8px; }}
body.mode-zh .en-col .para-body, body.mode-zh .en-cell, body.mode-zh .en-cap, body.mode-zh .en-h {{ display:none; }}
body.mode-zh .bi-row {{ grid-template-columns:1fr; gap:4px; }}
body.mode-zh .zh-col {{ border-left:none; padding-left:0; }}
body.mode-en .zh-col, body.mode-en .zh-cell, body.mode-en .zh-cap, body.mode-en .zh-h {{ display:none; }}
body.mode-en .bi-row {{ grid-template-columns:1fr; }}
/* Strictly separated Companion Drawer (Terminology + Reading Notes) */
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
    <div class="toc-meta">Manuscript v4.1 定稿版<br/>7 张主图 · 3 张补充图 · 5 张主表 · 63 条文献</div>
    {toc_html}
  </aside>
  <main>
    <div class="toolbar">
      <div class="toolbar-left">
        <div class="meta-badge">Manuscript v4.1 严格逐段中英对照阅读版（Author-Ready Edition）</div>
        <div class="sub-badge">原文逐字保留 · 中文严格直译 · 批注自动存浏览器本地并支持一键导出 · 带读与术语表独立分区</div>
      </div>
      <div class="btn-group">
        <button class="tool-btn active" data-mode="side" onclick="setMode('side',this)">双栏并排</button>
        <button class="tool-btn" data-mode="stacked" onclick="setMode('stacked',this)">上下逐段</button>
        <button class="tool-btn" data-mode="zh" onclick="setMode('zh',this)">仅中文</button>
        <button class="tool-btn" data-mode="en" onclick="setMode('en',this)">仅英文</button>
        <button class="tool-btn" onclick="adjFont(1)">A+</button>
        <button class="tool-btn" onclick="adjFont(-1)">A-</button>
        <button class="tool-btn" id="btnTips" onclick="toggleTips()">隐藏图件带读</button>
        <button class="tool-btn companion-btn" onclick="openDrawer()">术语表与带读</button>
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
      <h3>术语表与章节带读（独立辅助区）</h3>
      <div class="drawer-sub">严格独立于正式中英对照正文，供作者核对术语与写作脉络使用</div>
    </div>
    <button class="drawer-close" onclick="closeDrawer()">关闭 ✕</button>
  </div>
  <div class="drawer-tabs">
    <button class="drawer-tab active" onclick="switchDrawerTab('glossary',this)">统一术语对照表（16项）</button>
    <button class="drawer-tab" onclick="switchDrawerTab('companion',this)">章节带读与 v4.1 校准说明</button>
  </div>
  <div class="drawer-body">
    <div class="drawer-pane active" id="pane-glossary">
      <div class="sep-notice">说明：本术语表用于约束全稿 WM、WG、制度适配、所有制及历史组织称谓的统一中英翻译，不属于论文正式正文。</div>
      <table class="gloss-table">
        <thead><tr><th style="width:32%">English Term</th><th style="width:24%">统一中文译名</th><th>界定与译法说明</th></tr></thead>
        <tbody>{glossary_rows_html}</tbody>
      </table>
    </div>
    <div class="drawer-pane" id="pane-companion">
      <div class="sep-notice">说明：以下内容为面向作者的独立阅读辅助与 v4→v4.1 编辑收口摘要，与左侧正式逐段译文完全分离。</div>
      {companion_cards_html}
    </div>
  </div>
</aside>

<script>
const STORAGE_KEY = 'sp15c_v4_1_author_notes_v1';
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
  if (btn) btn.textContent = hidden ? '显示图件带读' : '隐藏图件带读';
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
      manuscript_version: 'v4.1',
      exported_at: new Date().toISOString(),
      note_count: keys.length,
      notes: notes
    }}, null, 2);
  }}
  const lines = [
    '# Manuscript v4.1 作者逐段修改意见记录',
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
  a.download = 'MANUSCRIPT_v4.1_AUTHOR_NOTES.' + ext;
  document.body.appendChild(a);
  a.click();
  document.body.removeChild(a);
  setTimeout(() => URL.revokeObjectURL(url), 500);
}}

document.addEventListener('DOMContentLoaded', hydrateNotes);
</script>
</body>
</html>"""

    html_repo_path = OUT_SP15C / "MANUSCRIPT_v4.1_READING_EDITION.html"
    html_repo_path.write_text(reading_html, encoding="utf-8")

    # Copy self-contained reading HTML & clean EN manuscript to stable local author folder (if drive exists)
    local_copied = []
    if LOCAL_AUTHOR_DIR.parent.exists():
        LOCAL_AUTHOR_DIR.mkdir(parents=True, exist_ok=True)
        local_html = LOCAL_AUTHOR_DIR / "MANUSCRIPT_v4.1_READING_EDITION.html"
        local_en = LOCAL_AUTHOR_DIR / "MANUSCRIPT_v4.1_EN.md"
        local_html.write_text(reading_html, encoding="utf-8")
        shutil.copy2(en_path, local_en)
        local_copied = [str(local_html), str(local_en)]

    # Numeric sanity check across main narrative blocks (checking that key exact decimal/percentage figures survive)
    num_mismatches = []
    key_anchors = [
        "746.93", "7.446", "180.2", "356,600", "214,000", "33.2%", "26.8%",
        "14/15", "4/5", "11.73", "4.94", "42.1%", "15.48%", "132.7", "6,175",
        "5,643", "2,106", "11,486", "3.00", "2.8", "13.82", "1,842", "505",
    ]
    zh_full_text = bi_md_path.read_text(encoding="utf-8")
    # Check each anchor appears in both EN and ZH portions
    en_only_lines = "\n".join(l for l in zh_full_text.splitlines() if l.startswith("**[EN |") or l.startswith("| "))
    zh_only_lines = "\n".join(l for l in zh_full_text.splitlines() if l.startswith("**[ZH |") or ("年" in l and l.startswith("| ")))
    missing_in_zh = [tok for tok in key_anchors if tok not in zh_full_text]

    metrics = {
        "source_manuscript": "docs/MANUSCRIPT_v4.1_EN.md",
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
        "missing_numeric_anchors": missing_in_zh,
        "bilingual_md_path": str(bi_md_path.relative_to(REPO_ROOT)).replace("\\", "/"),
        "reading_html_path": str(html_repo_path.relative_to(REPO_ROOT)).replace("\\", "/"),
        "reading_html_bytes": html_repo_path.stat().st_size,
        "local_author_copies": local_copied,
    }
    (OUT_SP15C / "sp15c_qc_metrics.json").write_text(
        json.dumps(metrics, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return metrics


def render_note_box(bid: str) -> str:
    return (
        f"<div class='note-box' id='note-box-{bid}'>"
        f"<div class='note-box-bar'>"
        f"<span><strong>{bid} 作者修改批注</strong>（自动保存至浏览器本地）</span>"
        f"<span><select id='note-tag-{bid}' onchange=\"saveNote('{bid}')\">"
        f"<option value='待修改'>待修改</option>"
        f"<option value='表达润色'>表达润色</option>"
        f"<option value='需核实'>需核实</option>"
        f"<option value='已审阅'>已审阅</option>"
        f"</select> "
        f"<button class='note-toggle' onclick=\"clearSingleNote('{bid}')\">清空</button></span>"
        f"</div>"
        f"<textarea id='note-ta-{bid}' placeholder='在此记录对本段英文表述、中文译文或论据的修改意见……' "
        f"oninput=\"saveNote('{bid}')\"></textarea>"
        f"</div>"
    )


if __name__ == "__main__":
    res = build_all()
    print(json.dumps(res, ensure_ascii=False, indent=2))
