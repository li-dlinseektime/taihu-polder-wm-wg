"""SP-17B Builder: Strict 1:1 Bilingual Markdown & Interactive HTML Reading/Annotation Edition for Manuscript v5."""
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
sys.path.insert(0, str(REPO_ROOT / "scripts" / "sp17b"))

from zh_v5_part1 import ZH_V5_PART1
from zh_v5_part2 import ZH_V5_PART2

ZH_ALL: dict[int, str | list[list[str]]] = {**ZH_V5_PART1, **ZH_V5_PART2}

OUT_SP17B = REPO_ROOT / "outputs" / "sp17b"
OUT_SP17B.mkdir(parents=True, exist_ok=True)
FIG_DIR = OUT_SP17B / "figures"

MAIN_FIG_MAP: dict[str, tuple[str, int, str]] = {
    "Fig. 1": (
        "fig1_study_area_v5.png",
        98,
        "主图与插图定位太湖流域范围、东部核心历史联圩案例及当代对照点；历史点位采用乡镇质心标示地理方位（后续可由作者使用 QGIS 替换美化底图）。",
    ),
    "Fig. 2": (
        "fig2_historical_evolution_v5.png",
        99,
        "与第 3 节四阶段叙事一一对应：顶部明确标出各阶段“主导演变方向（Dominant trend）”并与下方多层级 WM–WG 并存轨道协同，第四阶段补入2007年后河长制（RCS）脉络。",
    ),
    "Fig. 3": (
        "fig3_regional_transformation_v5.png",
        100,
        "接管区域工程变迁主视觉职责（原重叠主表已移入表 S2）：A 为全流域 1997/2020 调查，B 为分辖区并圩幅度，C 为上海 2035 年规划目标。",
    ),
    "Fig. 4": (
        "fig4_jiangping_event_v5.png",
        101,
        "清理了 v4.1 内部审计括注后的江平 1999–2000 事件双轨图：A 区分 7.1 km 青昆界堤与江平主体工程及六村管委会；B 准确标注南兴、五巷及江家村未列入表 5-3-2。",
    ),
    "Fig. 5": (
        "fig5_cross_case_profiles_v5.png",
        102,
        "跨案例核心定量证据：A 为建设现金来源对比；B1–B2 呈现 1999 年登记站数与装机功率份额差异（跃进站 20.0% 站数 vs. 33.2% kW）；C1–C2 展示周市双尺度成本与电耗差值。",
    ),
    "Fig. 6": (
        "fig6_baihe_2026_nested_governance_v5.png",
        103,
        "由原 Fig. 7 重编号并裁除底部失效链接/四版本面积考据框（归入注 S1）：清晰呈现一级青松片—二级江平圩（3.00 m）—三级人字圩（2.80 m）嵌套阈值、四级指挥与花桥跨省代管协议。",
    ),
}

SUPP_FIG_MAP: dict[int, tuple[str, str, str]] = {
    108: (
        "Fig. S1",
        "figS1_external_hydrodynamic_model_v5.png",
        "重绘自 Liu & Cai (2023, 第21页表1) 的外部河网水动力模型情景图，横轴已严格校准译为“日均最高水位上涨幅度（Simulated Rise in Peak Daily-Mean Water Level, cm）”。",
    ),
}

TERMINOLOGY_GLOSSARY: list[tuple[str, str, str]] = [
    ("Water Management (WM)", "水管理（WM）", "物理工程与运行操作层面：围圩空间尺度、堤闸泵渠设施以及防洪、排涝、灌溉、生态活水等具体任务。"),
    ("Water Governance (WG)", "水治理（WG）", "制度与组织层面；在 §2.3 中作为五项可交叉的操作分析透镜一次性介绍，不再在摘要、RQ 或结论中机械报数。"),
    ("Dominant directional shifts & multi-tier coexistence", "历史主导演变方向与多层级治理并存", "v5 核心论点（对齐 1225 导师汇报基准）：既保留四阶段真实历史主导方向，又揭示上级水道统筹与基层圩区管理的长期并存。"),
    ("Institutional / Functional / Spatial fit", "制度适配 / 功能适配 / 空间适配", "制度安排与水文单元、管理任务及属地边界之间的匹配与跨界交互关系（Young 2002; Ekstrom & Young 2009; Moss 2012）。"),
    ("Polder / Micro-polder / Joint polder", "圩田（圩区）/ 微圩 / 联圩", "前现代农田语境多称“圩田/微圩”，1954年后跨村合并圈围统称“联圩（joint polder）”，当代城镇化语境称“圩区”。"),
    ("Regional control zone", "区域控制片（大控制片）", "跨越多个圩区的外围防洪控制防线与水利分片（如青松大控制片），取代生硬直译词。"),
    ("River Chief System (RCS)", "河长制（RCS）", "2007年无锡太湖蓝藻危机后首创、2016年全国推广的开放河道党政首长跨部门问责制度（统一缩写 RCS，杜绝 CRS 笔误）。"),
    ("Rise in peak daily-mean water level", "日均最高水位上涨幅度", "严格对应 Liu & Cai (2023, 表1)“日均最高水位上涨幅度/cm”的外部水动力模拟指标。"),
    ("Guoying / Guoyou / Jiti", "国营 / 国有 / 集体", "严格保留1999年原志泵站登记用词（周市志称“国营”，胜浦志称“国有”，1964年水站升格称“全民所有制”），不混同为实际调度权。"),
    ("Wuding jiangpei", "五定奖赔制", "周市1980年后推行的乡镇灌排机站年度承包考核制度（定人员、定面积、定电耗、定配件、定成本），与单站灌溉成本账册并存。"),
    ("Lifecycle maintenance & contracted maintenance", "全生命周期管护与契约化专业养护", "区分一次性基建筹资闭合与常年日常岁修看护、专技人员保障及跨年度打包外包养护合同（如园区 2027–2028 B标合同）。"),
    ("Integrated Water Resources Management (IWRM)", "水资源综合管理（IWRM）", "在 §5.2 中以正向学术散文围绕跨层级调度协同、基建与长效运维挂钩、防洪—蓄水—活水季节性统筹三大主题展开。"),
]

CHAPTER_COMPANION_NOTES: list[tuple[str, str, str]] = [
    (
        "Abstract & §1 Introduction",
        "以读者与领域知识增量为中心的开篇重构",
        "摘要精简至约 230 词，彻底清除双破折号清单、1+5 报数与免责叠甲；引言激活 1120 原稿经导师审阅的概念导入与耦合文献（Daniell & Barreteau 2014; Knieper & Pahl-Wostl 2016; Savenije & Van der Zaag 2008），以自然散文提出双 RQ 并阐明两项实质学术贡献。",
    ),
    (
        "§2 Study Area, Data Sources & Analytical Framework",
        "去列表化的平实方法叙事 + 新 Table 1 选案职责表",
        "彻底清除“四层/六维/三维/四类”连环编号与数据库内部行数（34/89/52/25/55）；新 Table 1 清晰展示跨空间层级选案逻辑；§2.3 一次性平实交代五项 WG 操作属性与 D37(e) 真实核验范围。",
    ),
    (
        "§3 Long-Term Historical Evolution (3.1–3.4)",
        "恢复完整四阶段主导方向与 §3.4 河长制（RCS）脉络",
        "复用 1120 原稿早期围垦、东吴屯田、吴越撩浅军、1430 塘长/粮长分离及 1985 后城镇化水污染有效叙述（严格剔除西北屯田误引与未证实灾害频次因果），完整恢复独立 §3.4（2007 蓝藻危机与 RCS 2007 地方首创 / 2016 全国推广）。",
    ),
    (
        "§4 Empirical Results (4.1–4.4)",
        "高纯度呈现核心科学发现与 D37(a)–(d) 严格校准",
        "主表由 5 张精简为 2 张（原区域底表移入表 S2）；严格校准水动力情景模拟与上海 2035 规划目标表述、1959/1974–85 建站与 1999 登记及 1971 下放的非因果时序对应、周市双尺度账册与五定承包的制度并存，以及白鹤 2026 预案规定阈值（图 6）与园区 2027–2028 签约服务期。",
    ),
    (
        "§5–§6 Discussion, Limitations & Conclusions",
        "散文化正向 IWRM 启示、荷兰对话与前瞻性未来议程",
        "取消原 Table 4（有条件选项）与 Table 5（有限镜像）两张叠甲大表：§5.1 提炼超越单一代理指标、空间/时间适配不对称及 RCS—封闭圩区协同三项理论增量；§5.2–5.3 以流畅学术散文展开 IWRM 启示与荷兰对话；§5.4 转化为未来 SCADA 遥测、跨次区域访谈与历史 GIS 研究起点；§6 直陈中央论点。",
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
        f"<span><strong>{bid} 作者审阅批注</strong>（自动保存至浏览器本地）</span>"
        f"<span><select id='note-tag-{bid}' onchange=\"saveNote('{bid}')\">"
        f"<option value='待修改'>待修改</option>"
        f"<option value='表达润色'>表达润色</option>"
        f"<option value='需核实'>需核实</option>"
        f"<option value='已确认'>已确认</option>"
        f"</select> "
        f"<button class='note-toggle' onclick=\"clearSingleNote('{bid}')\">清空</button></span>"
        f"</div>"
        f"<textarea id='note-ta-{bid}' placeholder='在此记录对本段英文表述、中文译文或图表衔接的修改意见……' "
        f"oninput=\"saveNote('{bid}')\"></textarea>"
        f"</div>"
    )


def build_all() -> dict:
    en_path = REPO_ROOT / "docs" / "MANUSCRIPT_v5_EN.md"
    en_text = en_path.read_text(encoding="utf-8")
    blocks = parse_manuscript_blocks(en_text)

    ref_idx = next(idx for idx, (k, v) in enumerate(blocks) if v == "## References")
    ref_blocks = blocks[ref_idx + 1 :]

    missing_keys = [i for i in range(ref_idx + 1) if i not in ZH_ALL]
    extra_keys = [k for k in ZH_ALL if k > ref_idx or k < 0]
    assert not missing_keys, f"Missing ZH keys: {missing_keys}"
    assert not extra_keys, f"Unexpected ZH keys: {extra_keys}"

    md_out: list[str] = [
        "<!-- SP-17B Strict 1:1 Bilingual Edition of Manuscript v5 (docs/MANUSCRIPT_v5_EN.md preserved verbatim) -->",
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
            assert img_path.exists(), f"Missing SP-17B figure: {img_path}"
            embedded_figs.append(fig_key)
            data_uri = img_to_data_uri(img_path)
            en_cap = str(blocks[cap_idx][1]).lstrip("- ").strip()
            zh_cap = str(ZH_ALL[cap_idx]).lstrip("- ").strip()
            fig_num = fig_key.split()[-1]

            md_out.append(f"> {en_s}")
            md_out.append(f"> {zh_s}")
            md_out.append(f"> ![{fig_key}](../outputs/sp17b/figures/{fname})")
            md_out.append("")

            html_parts.append(
                f"<figure class='fig-card' id='fig-{fig_num}' data-block='{bid}'>"
                f"<div class='fig-top-bar'><span class='fig-badge'>{html.escape(fig_key)}（Manuscript v5 主文图件）</span>"
                f"<button class='note-toggle' onclick=\"toggleNote('{bid}')\">✎ 图件批注</button></div>"
                f"<img src='{data_uri}' alt='{html.escape(fig_key)}' loading='lazy'/>"
                f"<figcaption>"
                f"<div class='en-cap'>{md_inline_to_html(en_cap)}</div>"
                f"<div class='zh-cap'>{md_inline_to_html(zh_cap)}</div>"
                f"<div class='companion-tip'><span class='tip-tag'>v5 图件说明（非正文译文）</span>{html.escape(tip_zh)}</div>"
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
            assert s_path.exists(), f"Missing SP-17B supp figure: {s_path}"
            embedded_figs.append(s_key)
            s_uri = img_to_data_uri(s_path)
            s_id = s_key.lower().replace(". ", "-")
            md_out.append(f"> ![{s_key}](../outputs/sp17b/figures/{s_fname})")
            md_out.append("")
            html_parts.append(
                f"<figure class='fig-card supp-fig' id='{s_id}'>"
                f"<div class='fig-top-bar'><span class='fig-badge supp'>{html.escape(s_key)}（正式投稿补充材料附图）</span></div>"
                f"<img src='{s_uri}' alt='{html.escape(s_key)}' loading='lazy'/>"
                f"<figcaption>"
                f"<div class='companion-tip'><span class='tip-tag'>v5 附图说明（非正文译文）</span>{html.escape(s_tip)}</div>"
                f"</figcaption></figure>"
            )

    ref_html_items = []
    for _, r_val in ref_blocks:
        rs = str(r_val)
        md_out.append(rs)
        ref_html_items.append(f"<li>{md_inline_to_html(rs.lstrip('- ').strip())}</li>")
    html_parts.append(f"<ol class='ref-list'>{''.join(ref_html_items)}</ol>")

    assert len(embedded_figs) == 7, f"Expected 7 embedded figures (Figs. 1-6 + Fig. S1), got {len(embedded_figs)}"

    bi_md_path = REPO_ROOT / "docs" / "MANUSCRIPT_v5_BILINGUAL.md"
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
<title>Manuscript v5 严格中英对照阅读与批注版 | Taihu Basin Polder WM–WG</title>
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
    <div class="toc-meta">Manuscript v5 重构版（SP-17B）<br/>6 张主图 · 1 张补充附图 · 2 张精简主表 · {len(ref_blocks)} 条文献</div>
    {toc_html}
  </aside>
  <main>
    <div class="toolbar">
      <div class="toolbar-left">
        <div class="meta-badge">Manuscript v5 严格逐段中英对照阅读与批注版（SP-17B Reconstruction）</div>
        <div class="sub-badge">英文逐字对齐 · 中文准确流畅 · 支持逐段批注与一键导出（独立存储键） · 术语表与带读严格独立分区</div>
      </div>
      <div class="btn-group">
        <button class="tool-btn active" data-mode="side" onclick="setMode('side',this)">双栏并排</button>
        <button class="tool-btn" data-mode="stacked" onclick="setMode('stacked',this)">上下逐段</button>
        <button class="tool-btn" data-mode="zh" onclick="setMode('zh',this)">仅中文</button>
        <button class="tool-btn" data-mode="en" onclick="setMode('en',this)">仅英文</button>
        <button class="tool-btn" onclick="adjFont(1)">A+</button>
        <button class="tool-btn" onclick="adjFont(-1)">A-</button>
        <button class="tool-btn" id="btnTips" onclick="toggleTips()">隐藏图件说明</button>
        <button class="tool-btn companion-btn" onclick="openDrawer()">术语表与 v5 导读</button>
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
      <h3>术语表与 Manuscript v5 重构导读（独立辅助区）</h3>
      <div class="drawer-sub">严格独立于正式中英对照正文，供作者审阅 v5 科学叙事与修订脉络使用</div>
    </div>
    <button class="drawer-close" onclick="closeDrawer()">关闭 ✕</button>
  </div>
  <div class="drawer-tabs">
    <button class="drawer-tab active" onclick="switchDrawerTab('glossary',this)">统一术语对照表（{len(TERMINOLOGY_GLOSSARY)}项）</button>
    <button class="drawer-tab" onclick="switchDrawerTab('companion',this)">章节重构导读与校准说明</button>
  </div>
  <div class="drawer-body">
    <div class="drawer-pane active" id="pane-glossary">
      <div class="sep-notice">说明：本术语表用于约束全稿 WM、WG、制度适配、河长制、所有制及历史组织称谓的统一中英翻译，不属于论文正式正文。</div>
      <table class="gloss-table">
        <thead><tr><th style="width:32%">English Term</th><th style="width:24%">统一中文译名</th><th>界定与译法说明</th></tr></thead>
        <tbody>{glossary_rows_html}</tbody>
      </table>
    </div>
    <div class="drawer-pane" id="pane-companion">
      <div class="sep-notice">说明：以下内容为面向作者的独立阅读辅助与 v4.1 → v5 重构要点说明，与左侧正式逐段译文完全分离。</div>
      {companion_cards_html}
    </div>
  </div>
</aside>

<script>
const STORAGE_KEY = 'sp17b_v5_author_notes_v1';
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
      manuscript_version: 'v5',
      exported_at: new Date().toISOString(),
      note_count: keys.length,
      notes: notes
    }}, null, 2);
  }}
  const lines = [
    '# Manuscript v5 作者逐段审阅意见记录',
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
  a.download = 'MANUSCRIPT_v5_AUTHOR_NOTES.' + ext;
  document.body.appendChild(a);
  a.click();
  document.body.removeChild(a);
  setTimeout(() => URL.revokeObjectURL(url), 500);
}}

document.addEventListener('DOMContentLoaded', hydrateNotes);
</script>
</body>
</html>"""

    html_repo_path = OUT_SP17B / "MANUSCRIPT_v5_READING_EDITION.html"
    html_repo_path.write_text(reading_html, encoding="utf-8")

    # Optional local author export directory passed via environment variable (never hardcoded in repo)
    local_env = os.environ.get("SP17B_LOCAL_EXPORT_DIR", "").strip()
    if local_env:
        local_dir = Path(local_env)
        if local_dir.parent.exists():
            local_dir.mkdir(parents=True, exist_ok=True)
            (local_dir / "MANUSCRIPT_v5_READING_EDITION.html").write_text(reading_html, encoding="utf-8")
            shutil.copy2(en_path, local_dir / "MANUSCRIPT_v5_EN.md")
            shutil.copy2(bi_md_path, local_dir / "MANUSCRIPT_v5_BILINGUAL.md")

    key_anchors = [
        "36,895", "746.93", "7.446", "180.2", "0.357", "214,000", "33.2%", "26.8%",
        "14/15", "4/5", "11.73", "4.94", "42.1%", "15.48%", "132.7", "6,175",
        "5,643", "2,106", "11,486", "3.00", "2.90", "2.80", "13.82", "1,842", "505",
    ]
    zh_only_lines = "\n".join(
        l for l in bi_md_path.read_text(encoding="utf-8").splitlines()
        if l.startswith("**[ZH |") or ("｜" in l or ("|" in l and any("\u4e00" <= c <= "\u9fff" for c in l)))
    )
    # note: in prose ZH, 14 of 15 was translated as 14/15, 0.357 million CNY is present, etc.
    missing_in_zh = [tok for tok in key_anchors if tok not in zh_only_lines]

    metrics = {
        "source_manuscript": "docs/MANUSCRIPT_v5_EN.md",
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
    (OUT_SP17B / "sp17b_bilingual_qc_metrics.json").write_text(
        json.dumps(metrics, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return metrics


if __name__ == "__main__":
    res = build_all()
    print(json.dumps(res, ensure_ascii=False, indent=2))
