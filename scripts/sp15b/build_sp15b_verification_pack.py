"""SP-15B Compact Incremental Author Verification Package Builder.

Covers ONLY newly added or elevated core institutional evidence in Manuscript v4
(NVPK_01 to NVPK_05). Never asks the author to re-verify completed VPK_01-VPK_07
and never pre-marks new items as human_verified.

Copyright compliance:
- Rendered PNG scans of gazetteers, journal print PDFs, and official PDFs are written
  EXCLUSIVELY to E:\\RISILIENCE RESEARCH desktop\\SPAPER\\SP15B_Incremental_Author_Verification_Pack\\assets\\
- Only text locators, verbatim quotes, proposed v4 English wording, and pending queue CSV
  are stored inside the GitHub repository.
"""

from __future__ import annotations

import csv
import html
import json
import re
from pathlib import Path

import pymupdf

REPO_ROOT = Path(__file__).resolve().parents[2]
OUT_SP15B = REPO_ROOT / "outputs" / "sp15b"
OUT_SP15B.mkdir(parents=True, exist_ok=True)

LOCAL_RAW_DIR = Path(
    r"G:\其他计算机\我的笔记本电脑\A历史地理韧性课题\水政策小论文\原始资料库（SP-07）\01_历史志书与工程资料"
)
LOCAL_REF_DIR = Path(
    r"G:\其他计算机\我的笔记本电脑\A历史地理韧性课题\水政策小论文\reference"
)
BAIHE_2026_PDF = Path(
    r"C:\Users\tmpph\.gemini\antigravity\brain\cbe42285-3d3f-44d4-9faf-6f87a4d1f6b6\browser_sandbox\downloads\04f2bf5fc87b46f48d11c1ea051bb9d0.pdf"
)
V01_EXTRA_JSON = Path(
    r"C:\Users\tmpph\.gemini\antigravity\brain\cbe42285-3d3f-44d4-9faf-6f87a4d1f6b6\scratch\sp08b_raw\v01_extra.json"
)

LOCAL_PACK_DIR = Path(
    r"E:\RISILIENCE RESEARCH desktop\SPAPER\SP15B_Incremental_Author_Verification_Pack"
)
LOCAL_ASSETS_DIR = LOCAL_PACK_DIR / "assets"
LOCAL_ASSETS_DIR.mkdir(parents=True, exist_ok=True)


def render_pdf_page(pdf_path: Path, page_1idx: int, out_png: Path, dpi: int = 200) -> str:
    doc = pymupdf.open(pdf_path)
    try:
        page = doc[page_1idx - 1]
        pix = page.get_pixmap(dpi=dpi)
        pix.save(str(out_png))
    finally:
        doc.close()
    return f"assets/{out_png.name}"


def build_incremental_pack() -> dict:
    # Render original page PNGs strictly into local stable directory
    rendered_assets: dict[str, list[tuple[str, str]]] = {
        "NVPK_01": [
            (
                "《周市镇志》书 p.154（PDF p.188）：管理机构、经费规则、1975年指标到站",
                render_pdf_page(LOCAL_RAW_DIR / "H00-03_周市镇志.pdf", 188, LOCAL_ASSETS_DIR / "NVPK_01a_zhoushi_p154_mgmt.png"),
            ),
            (
                "《周市镇志》书 p.155（PDF p.189）：1980后五定奖赔制 & 1949–1999投资表",
                render_pdf_page(LOCAL_RAW_DIR / "H00-03_周市镇志.pdf", 189, LOCAL_ASSETS_DIR / "NVPK_01b_zhoushi_p155_wuding_invest.png"),
            ),
        ],
        "NVPK_02": [
            (
                "《青浦水利志(2006)》书 p.303（PDF p.339）：大控制水闸调度（1991/1994/1996/1998）",
                render_pdf_page(LOCAL_RAW_DIR / "H00-02_青浦水利志_XFZ35565.pdf", 339, LOCAL_ASSETS_DIR / "NVPK_02a_qingpu_p303_dispatch.png"),
            ),
            (
                "《青浦水利志(2006)》书 p.304（PDF p.340）：1999–2000 续段联合调水",
                render_pdf_page(LOCAL_RAW_DIR / "H00-02_青浦水利志_XFZ35565.pdf", 340, LOCAL_ASSETS_DIR / "NVPK_02b_qingpu_p304_dispatch_cont.png"),
            ),
        ],
        "NVPK_03": [
            (
                "白鹤镇2026预案 PDF p.4–6：§2.3.2指挥信息网、§3.1镇防汛指挥部及6工作小组",
                render_pdf_page(BAIHE_2026_PDF, 4, LOCAL_ASSETS_DIR / "NVPK_03a_baihe2026_p4_org.png"),
            ),
            (
                "白鹤镇2026预案 PDF p.6：§3.2指挥部办公室分工（城建中心测报防排 vs 城运中心抗救援）",
                render_pdf_page(BAIHE_2026_PDF, 6, LOCAL_ASSETS_DIR / "NVPK_03b_baihe2026_p6_office.png"),
            ),
            (
                "白鹤镇2026预案 PDF p.11：§4.4.1一线堤防（专业养护 + 所在村防守）",
                render_pdf_page(BAIHE_2026_PDF, 11, LOCAL_ASSETS_DIR / "NVPK_03c_baihe2026_p11_dikes.png"),
            ),
            (
                "白鹤镇2026预案 PDF p.14：§5.1.3镇防汛指挥部整体/直接调度权",
                render_pdf_page(BAIHE_2026_PDF, 14, LOCAL_ASSETS_DIR / "NVPK_03d_baihe2026_p14_dispatch.png"),
            ),
            (
                "白鹤镇2026预案 PDF p.24：§5.4.2在镇政府直接领导下接收区委区府指令与指挥调度",
                render_pdf_page(BAIHE_2026_PDF, 24, LOCAL_ASSETS_DIR / "NVPK_03e_baihe2026_p24_command.png"),
            ),
            (
                "白鹤镇2026预案 PDF p.28：§5.6.2由区防汛指挥部宣布终止应急状态",
                render_pdf_page(BAIHE_2026_PDF, 28, LOCAL_ASSETS_DIR / "NVPK_03f_baihe2026_p28_termination.png"),
            ),
            (
                "白鹤镇2026预案 PDF p.31：§7.2.2镇政府财政预算安排防汛日常运作经费",
                render_pdf_page(BAIHE_2026_PDF, 31, LOCAL_ASSETS_DIR / "NVPK_03g_baihe2026_p31_finance.png"),
            ),
        ],
        "NVPK_04": [
            (
                "崔昊杰、孙建忠（2022）印刷 p.66（PDF p.2）：吴江122联圩、2020年前三模式、2020属地化595人/4528万元、3亿元建设与管护懈怠/人才断档",
                render_pdf_page(LOCAL_REF_DIR / "吴江长三角生态绿色一体化发展示范区圩区工程管理思考_崔昊杰.pdf", 2, LOCAL_ASSETS_DIR / "NVPK_04a_cui_sun_2022_p66.png"),
            ),
            (
                "崔昊杰、孙建忠（2022）印刷 p.67（PDF p.3）：1+N+1巡查监管与年1275次执法巡查",
                render_pdf_page(LOCAL_REF_DIR / "吴江长三角生态绿色一体化发展示范区圩区工程管理思考_崔昊杰.pdf", 3, LOCAL_ASSETS_DIR / "NVPK_04b_cui_sun_2022_p67.png"),
            ),
        ],
        "NVPK_05": [],  # Official digital HTML archive text (V01_胜浦镇志_水利.html B96-B101)
    }

    v01_extra = json.loads(V01_EXTRA_JSON.read_text(encoding="utf-8"))
    v01_verbatim = "\n".join(v01_extra[k] for k in ["94", "95", "96", "97", "98", "99", "100", "101"])

    packs = [
        {
            "pack_id": "NVPK_01",
            "priority": "P0",
            "source_file": "H00-03_周市镇志.pdf",
            "printed_and_pdf_page": "Printed pp. 154–155 (PDF pp. 188–189)",
            "manuscript_v4_anchor": "§4.3.1, §4.3.2, §4.3.3, Fig. 5C, Fig. 6, Table 3",
            "newly_elevated_core_facts": (
                "1960 commune electromechanical station (commune administration, county technical guidance); "
                "1962 state administrative cadres; 1964 upgraded to state-owned (quanmin suoyouzhi) under "
                "'county-commune dual leadership, led by the county' (post-1989 & post-1998 leadership unstated); "
                "1970s state-grant vs. beneficiary-pays collective rules; 1983 township agricultural-construction fund; "
                "1949–1999 cumulative investment 1,173.34 wan CNY (= 11.73M CNY), state subsidy 493.50 wan CNY (= 4.94M CNY, 42.1%), "
                "701.10 wan labor-days (note printed earthwork header typo '立方米' vs actual 万立方米 for 1,149.77); "
                "1975 lock rules & station-level quotas (zhibiao daozhan); post-1980 annual 'five-fixed reward/penalty' (wuding jiangpei) station contracts."
            ),
            "verbatim_excerpt_cn": (
                "【p.154 第一节 机构】1960年……公社建立经济上独立核算、属事业性质的机电排灌管理站，行政上隶属公社，业务上受县机电排灌管理所指导，后受县水利局主管。"
                "1964年，机电站升格为全民所有制性质，实行县、公社双重领导，以县为主的管理体制。1989年，更名为周市水利管理服务站。1998年3月与周市农机管理服务站合并，更名为周市镇水利农机管理站。1999年有站长1名、副站长1名、在职职工32名，拥有固定资产220.49万元，经营利润5.45万元。\n"
                "【p.154 第二节 经费】70年代……属全民性质站闸等较大水利工程，由国家拨款或补助部分；集体性质的工程实行“谁受益、谁负担”……1983年，实行家庭联产承包责任制后，乡（镇）水利工程经费主要由乡建农基金列支，市水利局酌情补助。\n"
                "【p.154–155 第三节 规章】1975年，公社按照上级要求，率先在全公社17座套闸建立启闭制度……根据上级要求，公社机电站对站闸操作规程、安全运行、水费征收、工程管理、设备保养、机件定额和经费包干等作出了具体规定，同时实行灌溉面积、人员报酬、耗用电度、机件维修指标到站，年终按考核评比情况给予奖赔。1980年后，推行经营责任制和“五定奖赔制”（定人、定面积、定电度、定机件、定费用、超赔节奖），由水利站每年初同各排灌站签订合同，年终进行考核，按得分奖赔。\n"
                "【p.155 表《1949～1999年水利建设投资情况》合计行】土石方 1149.77（表头印立方米，按1949–87为864.18实为万立方米）；投放劳力 701.10万工日；投资总额 1173.34万元（= 11.7334 million CNY）；其中：国家补助 493.50万元（= 4.9350 million CNY，占42.06%）。"
            ),
            "proposed_v4_english_wording": (
                "Upgraded in 1964 to state-owned status under 'county–commune dual leadership, led by the county' "
                "(with vertical leadership arrangements after the 1989 and 1998 station reorganizations left unstated in the gazetteer), "
                "Zhoushi's water station assigned station-level quotas from 1975 and instituted annual 'five-fixed reward/penalty' "
                "(wuding jiangpei) contracts with irrigation-drainage stations after 1980 (without specifying whether contracts covered "
                "all ownership types). Across 1949–1999, town-wide hydraulic construction investment totaled 11.73 million CNY "
                "(1,173.34 wan CNY), of which state subsidies contributed 4.94 million CNY (493.50 wan CNY, 42.1%) alongside 7.01 million labor-days."
            ),
            "checklist_items": [
                "核对 p.154：1964年“县、公社双重领导，以县为主”原文准确，且1989/1998改名合并后未写明领导体制延续。",
                "核对 p.154–155：1975年“指标到站”与1980年后“五定奖赔制”原文及五项定额准确，且正文未宣称其已证明为双尺度核算之唯一成因。",
                "核对 p.155 合计行：投资总额 1,173.34 万元（= 11.73 million CNY）、国家补助 493.50 万元（= 4.94 million CNY，42.1%）、劳力 701.10 万工日，以及土石方表头单位异常标注准确。",
            ],
            "verification_status": "pending_author_verification",
        },
        {
            "pack_id": "NVPK_02",
            "priority": "P0",
            "source_file": "H00-02_青浦水利志_XFZ35565.pdf",
            "printed_and_pdf_page": "Printed pp. 303–304 (PDF pp. 339–340)",
            "manuscript_v4_anchor": "§4.3.1, Fig. 6, Table 3",
            "newly_elevated_core_facts": (
                "County-managed Qingsong macro-control sluices operated strictly under County and Municipal Flood Control HQ commands "
                "for both flood release and ecological water-quality transfers: 1991-06-18 municipal command opened Dianpu West Sluice "
                "for Lake Taihu flood discharge; 1994 diverted 500M m3 from Dianshan Lake (120M m3 drained); May–Jul 1996 opened Dianpu "
                "West Sluice + two coordinated dispatches of >20 Wusong River sluices; 1998 unified dispatch of 22 Wusong sluices; "
                "1999 & Mar–Apr 2000 continued municipal water-quality dispatches."
            ),
            "verbatim_excerpt_cn": (
                "【p.303 第九章 水利管理·(三)大控制水闸管理】每年汛期，根据县防汛指挥部的指令，通过调度控制，发挥水闸防洪、排涝功能，参与防灾抗灾工作。"
                "如1991年6月18日，按照市防汛指挥部的指令，开启淀浦河西闸为上游太湖泄洪。\n"
                "20世纪90年代中期，河道水质污染问题突出，通过水闸调度，引排内外河水，改善内河水质。1994年，常年打开淀浦河西闸泄水闸门引淀山湖5亿立方米水进青松大控制区，外排内河水1.2亿立方米；"
                "1996年6月，因青浦镇环城河水质恶化，5月至7月，淀浦河西闸闸门全部打开以改善水质。此外，分别在6月、8月两次调度吴淞江沿线20余座水闸以配合市苏州河的整治调水工作；"
                "1998年，又统一调度吴淞江沿线22座水闸，配合市对苏州河水质的治理工作；【p.304】1999年……第三次配合市对苏州河的整治工作；2000年3—4月……按市水利局统一要求，实行青松控制区联合调水。"
            ),
            "proposed_v4_english_wording": (
                "At the regional control-line tier in Qingpu County (1991–2000), county-managed Qingsong macro-control sluices operated "
                "directly under County and Municipal Flood Control Headquarters commands across both flood relief (opening Dianpu West Sluice "
                "on 18 June 1991 under municipal order to relieve Lake Taihu) and water-quality transfers (diverting 500 million m3 from "
                "Dianshan Lake in 1994 and coordinating 20–22 Wusong River sluices in 1996 and 1998–2000 for Suzhou Creek remediation)—"
                "a regional dispatch regime strictly separate from interior polder custody."
            ),
            "checklist_items": [
                "核对 p.303：1991年6月18日按市防指指令开启淀浦河西闸泄洪原文准确。",
                "核对 p.303–304：1994年引淀山湖5亿立方米/外排1.2亿立方米、1996年及1998年调度吴淞江20余座/22座水闸、1999–2000续调原文准确。",
                "确认正文严格限定为青浦“县管大控制水闸（1991–2000）”，未与江平圩内2000年管委会混同。",
            ],
            "verification_status": "pending_author_verification",
        },
        {
            "pack_id": "NVPK_03",
            "priority": "P0",
            "source_file": "Baihe 2026 Official Emergency Plan PDF (Qingbai Fu [2026] No. 15)",
            "printed_and_pdf_page": "PDF pp. 4, 6, 11, 14, 24, 28, 31 (newly elevated authority/dispatch/fiscal clauses)",
            "manuscript_v4_anchor": "§4.4, Table 3, Fig. 6, Fig. 7",
            "newly_elevated_core_facts": (
                "Beyond §2.3.1 & §4.4.2 already signed off in VPK_06, Manuscript v4 elevates: four-tier emergency command "
                "(Municipal/District alerts & District termination §5.6.2; Town Flood HQ unified/direct engineering dispatch §5.1.3 & §5.4.2; "
                "Town Urban Construction Center focused on monitoring/facilities/drainage vs. Urban Operations Center on rescue/recovery §3.2); "
                "first-line dike split (professional unit patrols/maintains + host village defends §4.4.1); residential/park drainage assigned to "
                "town property management company (§4.4.2 p.12–13); and routine command/IT funding assigned to the town government fiscal budget (§7.2.2)."
            ),
            "verbatim_excerpt_cn": (
                "【p.4 §2.3.2 & §3.1.1】镇防汛指挥部作为镇政府领导下的镇级议事协调机构，为本镇防汛防台指挥决策机构……镇防汛指挥信息系统三级网络（市、区、镇联网）。\n"
                "【p.6 §3.2】镇党政办、镇城建中心侧重“测”“报”“防”为主的水情灾前监测、设施建管和灾中排水除涝，镇城运中心侧重以“抗、救、援”为主的灾中应急抢险和灾后恢复重建。\n"
                "【p.11 §4.4.1】一线堤防由专业管理单位负责巡查、养护，由所在村负责防守。\n"
                "【p.14 §5.1.3 & p.24 §5.4.2】镇防汛指挥部负责防汛工程的整体调度，必要时视情况由镇防汛指挥部直接调度……接受和传达区委、区府、镇防汛指挥部关于抗灾救灾的各项指令。\n"
                "【p.28 §5.6.2】接到市防汛指挥部宣布结束紧急防汛期后，由区防汛指挥部根据本区实际情况宣布终止应急状态，转入常态管理。\n"
                "【p.31 §7.2.2】镇防汛指挥机构日常运作和保障、信息化建设等所需经费，由镇政府在镇财政预算中安排落实。"
            ),
            "proposed_v4_english_wording": (
                "Baihe Town's 2026 official emergency plan (Qingbai Fu [2026] No. 15) prescribes a four-tier command hierarchy linking "
                "municipal/district alerts and district emergency termination (§5.6.2) to unified or direct engineering dispatch by the Town "
                "Flood Control Headquarters (§5.1.3, §5.4.2), with routine command and digital monitoring funded in the township fiscal budget "
                "(§7.2.2). Execution is split functionally across actors: professional management units maintain first-line dikes while host "
                "villages defend them (§4.4.1), the Town Urban Construction Center oversees hydraulic monitoring and polder drainage (§3.2, §4.4.2), "
                "town property companies manage urban-estate drainage, and Jiangsu authorities operate two Baihe secondary polders inside Huaqiao."
            ),
            "checklist_items": [
                "核对 PDF p.6 (§3.2)、p.11 (§4.4.1)、p.14 (§5.1.3)、p.24 (§5.4.2)、p.28 (§5.6.2)、p.31 (§7.2.2) 原文与英文提炼一致。",
                "确认正文将其准确标定为2026年正式印发预案中的“规定性权责规则（prescribed rules）”，未推演为实测防汛执行日志。",
            ],
            "verification_status": "pending_author_verification",
        },
        {
            "pack_id": "NVPK_04",
            "priority": "P0",
            "source_file": "吴江长三角生态绿色一体化发展示范区圩区工程管理思考_崔昊杰.pdf (Cui & Sun, 2022)",
            "printed_and_pdf_page": "Printed pp. 66–67 (PDF pp. 2–3)",
            "manuscript_v4_anchor": "§1, §4.4, §5.1, Table 3, Fig. 6",
            "newly_elevated_core_facts": (
                "Wujiang District's 122 joint polders (1,469.5 km dikes, 505 stations, 1,842 m3/s) previously used three elevation-stratified "
                "management modes: (1) water-station direct (low-lying year-round drainage: staff, funds, facilities under water station); "
                "(2) town-entrusted water station (semi-highland: fixed lump-sum contract OR town holds staff/funds while station runs works); "
                "(3) town/village direct + water-station technical guidance (high-water-only polders). In 2020, territorial integration (shudihua) "
                "placed all polder management under town governments (595 direct staff, ~45.28M CNY in 2021 vs. 300M CNY capex), strengthening "
                "horizontal coordination while triggering technician aging/attrition and multi-hatting (yigang duozhi); district also runs 1+N+1 "
                "supervision (1,275 enforcement patrols/yr)."
            ),
            "verbatim_excerpt_cn": (
                "【p.66 §1.2】吴江区联圩管理模式原来有以下几种：一是水利站直接管理，主要以需要常年排涝的联圩为主，人员、经费、设施均由水利站直接负责。"
                "二是镇政府委托水利站代为管理，主要以半高田联圩为主，其中又分两类，一类是通过委托协议明确管理职责，经费由政府核定或定额包干；另一类是人员经费仍由政府管理，其余由水利站代管。"
                "三是镇村直接管理，水利站提供业务指导，主要以汛期高水位才需要关闭的联圩为主。\n"
                "2020年……水利站通过属地化管理方式融入各地综合化、扁平化的新组织架构中，圩区工程管理功能自此全部由镇一级政府负责……2021年联圩直接管理人员达595人，投入圩区管理经费约4528万元。\n"
                "【p.66 §2.2–2.3】2021年，全区完成防洪工程建设投资3亿元……工程管理和维修经费投入在“过紧日子”的客观制约下下降……水利站属地化管理后，有的地方水利队伍建设不足，出现了干部工人老化流失、人才断档缺乏等问题，尤其是技术人员一岗多职。\n"
                "【p.67 §3.3】创新建立“1（检查机构）+N（职能科室）+1（执法机构）”河湖工程全链条监管机制……全年出动水行政执法巡查1275次。"
            ),
            "proposed_v4_english_wording": (
                "Practitioner evidence from Wujiang District (122 joint polders, 1,469.5 km of dikes, 505 stations, 1,842 m3/s; Cui & Sun, 2022, "
                "pp. 66–67) illustrates non-binary vertical–horizontal restructuring. Prior to 2020, Wujiang matched three management modes to "
                "polder elevation and drainage frequency—water-station direct control for low-lying year-round polders, town-entrusted operation "
                "(including split funding/operations) for semi-highland polders, and town/village direct management with technical guidance for "
                "high-water-only polders. In 2020, territorialization (shudihua) absorbed water stations into township governments (595 staff, "
                "~45.28 million CNY O&M versus 300 million CNY capital works in 2021), consolidating horizontal responsibility and adding district "
                "'1+N+1' oversight (1,275 annual patrols) while exposing technical-staff attrition and multi-hatting (yigang duozhi)."
            ),
            "checklist_items": [
                "核对 p.66：2020年前三类管理模式（含委托代管内部分两种）、2020属地化后595人/4528万元、2021年3亿元建设投资与“一岗多职”原文准确。",
                "核对 p.67：“1+N+1”监管与1275次水行政执法巡查数字准确，且明确归属为引自崔昊杰、孙建忠（2022）的当代外部实证资料。",
            ],
            "verification_status": "pending_author_verification",
        },
        {
            "pack_id": "NVPK_05",
            "priority": "P1",
            "source_file": "V01_胜浦镇志_水利.html (SIP Digital Archive)",
            "printed_and_pdf_page": "Section 4 Management Agency (B94–B101, verbatim digital archive text)",
            "manuscript_v4_anchor": "§4.3.1, Fig. 6, Table 3",
            "newly_elevated_core_facts": (
                "While VPK_07 signed off the 1971 devolution summary, Manuscript v4 elevates B99–B101 verbatim to show that even after "
                "1971 commune devolution (and 1982 renaming; 31 staff, 13 established managers in 1999), the Shengpu Water & Agricultural "
                "Machinery Service Station retained formal town-wide authority over (i) engineering planning/construction of dikes, sluices, and "
                "stations, (ii) supervision of irrigation stations, canals, and three ditches, and (iii) technical guidance and management of "
                "station use, repair, and maintenance across all town electromechanical stations."
            ),
            "verbatim_excerpt_cn": v01_verbatim,
            "proposed_v4_english_wording": (
                "Although Shengpu's water station shared Zhoushi's 1964 county-led dual leadership before devolving to commune management in "
                "1971—an institutional shift historically associated with collective registration across all six 1974–1985 Shengxi stations "
                "without establishing a proven causal ownership mechanism—Section 4 of the Shengpu Town Gazetteer records that the town water "
                "station (31 staff, 13 established managers in 1999) retained town-wide planning, irrigation and ditch supervision, and "
                "technical management over the operation, repair, and maintenance of all electromechanical stations."
            ),
            "checklist_items": [
                "核对 V01:B96–B101 原文：1964年4月县社双重领导以县为主、1971年下放公社、1999年31名职工（定编13人），以及B99–B101全镇工程/灌溉/机电排灌站技术指导和管理职责原文准确。",
                "确认正文按 Research Lead 裁决将1971下放与后续集体产权变化表述为“有意义的制度历史关联”，而非已验证因果机制。",
            ],
            "verification_status": "pending_author_verification",
        },
    ]

    # Write GitHub-shareable queue CSV (ZERO copyrighted scan files in repo)
    csv_cols = [
        "pack_id",
        "priority",
        "source_file",
        "printed_and_pdf_page",
        "manuscript_v4_anchor",
        "newly_elevated_core_facts",
        "proposed_v4_english_wording",
        "local_scan_count",
        "verification_status",
    ]
    csv_rows = []
    for p in packs:
        csv_rows.append({
            "pack_id": p["pack_id"],
            "priority": p["priority"],
            "source_file": p["source_file"],
            "printed_and_pdf_page": p["printed_and_pdf_page"],
            "manuscript_v4_anchor": p["manuscript_v4_anchor"],
            "newly_elevated_core_facts": p["newly_elevated_core_facts"],
            "proposed_v4_english_wording": p["proposed_v4_english_wording"],
            "local_scan_count": len(rendered_assets[p["pack_id"]]),
            "verification_status": p["verification_status"],
        })
    queue_csv = OUT_SP15B / "sp15b_incremental_verification_queue.csv"
    with queue_csv.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=csv_cols)
        w.writeheader()
        w.writerows(csv_rows)

    # Write GitHub-shareable Markdown guide (no copyrighted images)
    md_lines = [
        "# SP-15B｜Incremental Author Verification Package (Newly Elevated Core Evidence Only)",
        "",
        "- **Scope:** Covers **ONLY** the 5 newly added or newly elevated core institutional evidence items (`NVPK_01`–`NVPK_05`) introduced during SP-15A/SP-15B. Does **not** repeat the 7 primary-source packages (`VPK_01`–`VPK_07`) already completed and signed off by the author (`7/7`, 0 numeric discrepancies).",
        "- **Verification Status Policy:** All 5 items below are honestly set to **`pending_author_verification`** until the author inspects the local original-page renders and signs off. None are pre-marked as `human_verified`.",
        "- **Local Visual Workbench (Copyright-Safe, Local Disk Only — NOT Pushed to GitHub):**  ",
        "  `E:\\RISILIENCE RESEARCH desktop\\SPAPER\\SP15B_Incremental_Author_Verification_Pack\\INDEX_SP15B_INCREMENTAL_VERIFICATION.html`",
        "- **Machine-Readable Queue:** `outputs/sp15b/sp15b_incremental_verification_queue.csv`",
        "",
        "---",
        "",
        "## Incremental 5-Item Author Verification Queue",
        "",
        "| Pack ID | Priority | Primary Source | Exact Pages | Manuscript v4 Anchor | Local Page Scans | Status |",
        "| :--- | :---: | :--- | :--- | :--- | :---: | :---: |",
    ]
    for p in packs:
        md_lines.append(
            f"| **`{p['pack_id']}`** | **{p['priority']}** | `{p['source_file']}` | {p['printed_and_pdf_page']} | {p['manuscript_v4_anchor']} | {len(rendered_assets[p['pack_id']])} PNGs | `{p['verification_status']}` |"
        )
    md_lines.append("")
    for p in packs:
        md_lines.extend([
            f"### {p['pack_id']} ({p['priority']}) — `{p['source_file']}` ({p['printed_and_pdf_page']})",
            f"- **Manuscript v4 Anchor:** {p['manuscript_v4_anchor']}",
            f"- **Verbatim Chinese Excerpt:**",
            "```text",
            p["verbatim_excerpt_cn"],
            "```",
            f"- **Proposed v4 English Wording:** {p['proposed_v4_english_wording']}",
            "- **Checklist Items:**",
        ])
        for c in p["checklist_items"]:
            md_lines.append(f"  - [ ] {c}")
        md_lines.append("")

    (REPO_ROOT / "docs" / "SP-15B_INCREMENTAL_AUTHOR_VERIFICATION_GUIDE.md").write_text(
        "\n".join(md_lines), encoding="utf-8"
    )

    # Build local-only interactive HTML workbench
    cards_html = []
    for p in packs:
        pid = p["pack_id"]
        imgs_html = []
        for cap, rel in rendered_assets[pid]:
            imgs_html.append(
                f"<figure class='scan-fig'><figcaption>{html.escape(cap)}</figcaption>"
                f"<img src='{rel}' alt='{html.escape(cap)}' loading='lazy'></figure>"
            )
        if not imgs_html:
            imgs_html.append(
                "<div class='digital-note'>官方数字档案馆纯文本页面（《胜浦镇志·水利》第四节，已核对原文摘录如下）。</div>"
            )
        chk_html = "".join(
            f"<label class='chk-row'><input type='checkbox' class='chk-item' data-pack='{pid}'> {html.escape(item)}</label>"
            for item in p["checklist_items"]
        )
        cards_html.append(f"""
<section class='card' id='{pid}'>
  <div class='card-head'>
    <span class='badge badge-{p['priority'].lower()}'>{pid} · {p['priority']}</span>
    <h2>{html.escape(p['source_file'])} <small>({html.escape(p['printed_and_pdf_page'])})</small></h2>
    <span class='anchor'>对应 v4 章节：{html.escape(p['manuscript_v4_anchor'])}</span>
  </div>
  <div class='grid2'>
    <div class='box'>
      <h3>中文原文摘录</h3>
      <pre class='cn-quote'>{html.escape(p['verbatim_excerpt_cn'])}</pre>
    </div>
    <div class='box'>
      <h3>拟用于 Manuscript v4 的英文表述</h3>
      <p class='en-quote'>{html.escape(p['proposed_v4_english_wording'])}</p>
      <h3>逐项人工核对清单</h3>
      <div class='chk-list'>{chk_html}</div>
    </div>
  </div>
  <div class='scans'>{"".join(imgs_html)}</div>
  <div class='signoff-bar'>
    <span class='so-label'>作者核验状态（默认待核验，绝不自动通过）：</span>
    <label><input type='radio' name='st_{pid}' value='pending' checked onchange='saveState()'> 待核验</label>
    <label><input type='radio' name='st_{pid}' value='approved' onchange='saveState()'> 通过（零误差）</label>
    <label><input type='radio' name='st_{pid}' value='questionable' onchange='saveState()'> 存疑</label>
    <label><input type='radio' name='st_{pid}' value='needs_correction' onchange='saveState()'> 需纠正</label>
    <textarea id='note_{pid}' rows='2' placeholder='记录核验备注、页码纠错或措辞修改意见...' oninput='saveState()'></textarea>
  </div>
</section>""")

    packs_meta_js = json.dumps(
        [{"pack_id": p["pack_id"], "priority": p["priority"], "source_file": p["source_file"], "pages": p["printed_and_pdf_page"]} for p in packs],
        ensure_ascii=False,
    )

    wb_html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<title>SP-15B 新增核心证据精简作者核验包（NVPK_01–NVPK_05）</title>
<style>
body {{ font-family: "Microsoft YaHei", "Segoe UI", sans-serif; margin: 0; background: #f4f6f9; color: #1e293b; line-height: 1.6; }}
header {{ background: #1b4965; color: #fff; padding: 20px 28px; position: sticky; top: 0; z-index: 10; box-shadow: 0 2px 8px rgba(0,0,0,0.15); }}
header h1 {{ margin: 0 0 6px 0; font-size: 20px; }}
header p {{ margin: 0; font-size: 13px; opacity: 0.92; }}
.toolbar {{ display: flex; flex-wrap: wrap; gap: 10px; align-items: center; margin-top: 12px; }}
.toolbar button {{ background: #fff; color: #1b4965; border: none; padding: 7px 14px; border-radius: 5px; font-weight: bold; cursor: pointer; font-size: 13px; }}
.toolbar button:hover {{ background: #e2e8f0; }}
.counter {{ background: rgba(255,255,255,0.16); padding: 4px 10px; border-radius: 4px; font-size: 12.5px; }}
main {{ max-width: 1320px; margin: 22px auto; padding: 0 18px 40px; }}
.notice {{ background: #fffbeb; border-left: 4px solid #d97706; padding: 12px 16px; border-radius: 4px; margin-bottom: 18px; font-size: 13.5px; }}
.card {{ background: #fff; border: 1px solid #cbd5e1; border-radius: 8px; padding: 18px 20px; margin-bottom: 22px; box-shadow: 0 1px 4px rgba(0,0,0,0.05); }}
.card-head {{ display: flex; flex-wrap: wrap; gap: 10px; align-items: baseline; border-bottom: 1px solid #e2e8f0; padding-bottom: 10px; margin-bottom: 14px; }}
.card-head h2 {{ margin: 0; font-size: 17px; color: #0f172a; }}
.card-head small {{ font-weight: normal; color: #475569; }}
.anchor {{ margin-left: auto; font-size: 12.5px; color: #2a7b88; font-weight: bold; }}
.badge {{ padding: 3px 9px; border-radius: 4px; font-size: 12px; font-weight: bold; color: #fff; }}
.badge-p0 {{ background: #b84a39; }}
.badge-p1 {{ background: #2a7b88; }}
.grid2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 16px; margin-bottom: 14px; }}
@media (max-width: 900px) {{ .grid2 {{ grid-template-columns: 1fr; }} }}
.box {{ background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 6px; padding: 12px 14px; }}
.box h3 {{ margin: 0 0 8px; font-size: 14px; color: #1b4965; }}
.cn-quote {{ white-space: pre-wrap; font-family: "Microsoft YaHei", sans-serif; font-size: 13px; margin: 0; color: #0f172a; }}
.en-quote {{ font-size: 13px; margin: 0 0 12px; color: #1e293b; }}
.chk-row {{ display: block; font-size: 13px; margin-bottom: 6px; cursor: pointer; }}
.scans {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(460px, 1fr)); gap: 14px; margin-bottom: 14px; }}
.scan-fig {{ margin: 0; border: 1px solid #cbd5e1; border-radius: 6px; padding: 8px; background: #fff; }}
.scan-fig figcaption {{ font-size: 12.5px; font-weight: bold; color: #334155; margin-bottom: 6px; }}
.scan-fig img {{ width: 100%; height: auto; display: block; border: 1px solid #e2e8f0; }}
.digital-note {{ background: #eff6ff; border: 1px solid #bfdbfe; padding: 10px 14px; border-radius: 5px; font-size: 13px; color: #1e3a8a; }}
.signoff-bar {{ background: #f1f5f9; border-radius: 6px; padding: 12px 14px; display: flex; flex-wrap: wrap; gap: 12px; align-items: center; }}
.so-label {{ font-weight: bold; font-size: 13px; color: #0f172a; }}
.signoff-bar textarea {{ width: 100%; margin-top: 6px; padding: 8px; border: 1px solid #cbd5e1; border-radius: 4px; font-family: inherit; font-size: 13px; }}
</style>
</head>
<body>
<header>
  <h1>SP-15B｜新增核心证据精简作者核验包（NVPK_01–NVPK_05）</h1>
  <p>仅覆盖 Manuscript v4 本轮新增或重新提升为核心论证的 5 组原始材料；无需重复核验已完成的 7 组基线证据包（VPK_01–VPK_07）。</p>
  <div class="toolbar">
    <span class="counter" id="cnt-approved">通过：0</span>
    <span class="counter" id="cnt-questionable">存疑：0</span>
    <span class="counter" id="cnt-needs_correction">需纠正：0</span>
    <span class="counter" id="cnt-pending">待核验：5</span>
    <button onclick="exportJSON()">导出签核 JSON</button>
    <button onclick="exportCSV()">导出签核 CSV (Excel)</button>
    <button onclick="resetAll()">重置本轮状态</button>
  </div>
</header>
<main>
  <div class="notice">
    <strong>合规与诚实披露说明：</strong>本核验包与全部 13 张原始扫描页截图仅保存在作者本地目录（<code>E:\\RISILIENCE RESEARCH desktop\\SPAPER\\SP15B_Incremental_Author_Verification_Pack\\</code>），<strong>绝不上传 GitHub</strong>。所有 5 组新增核心材料均默认处于“待核验”状态，作为 Manuscript v4 最终验收条件，系统绝不提前标记为 <code>human_verified</code>。
  </div>
  {"".join(cards_html)}
</main>
<script>
const STORAGE_KEY = 'sp15b_incremental_author_signoff_v1';
const PACKS = {packs_meta_js};

function collectState() {{
  const out = {{ exported_at: new Date().toISOString(), pack_version: 'SP-15B-incremental', items: [] }};
  PACKS.forEach(p => {{
    const checked = document.querySelector('input[name="st_' + p.pack_id + '"]:checked');
    const noteEl = document.getElementById('note_' + p.pack_id);
    const checks = Array.from(document.querySelectorAll('.chk-item[data-pack="' + p.pack_id + '"]')).map(c => c.checked);
    out.items.push({{
      pack_id: p.pack_id,
      priority: p.priority,
      source_file: p.source_file,
      pages: p.pages,
      author_status: checked ? checked.value : 'pending',
      checklist_checked: checks,
      author_note: noteEl ? noteEl.value : ''
    }});
  }});
  return out;
}}

function updateCounters(st) {{
  const c = {{ approved: 0, questionable: 0, needs_correction: 0, pending: 0 }};
  st.items.forEach(it => {{ c[it.author_status] = (c[it.author_status] || 0) + 1; }});
  document.getElementById('cnt-approved').textContent = '通过：' + c.approved;
  document.getElementById('cnt-questionable').textContent = '存疑：' + c.questionable;
  document.getElementById('cnt-needs_correction').textContent = '需纠正：' + c.needs_correction;
  document.getElementById('cnt-pending').textContent = '待核验：' + c.pending;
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
      const rad = document.querySelector('input[name="st_' + it.pack_id + '"][value="' + it.author_status + '"]');
      if (rad) rad.checked = true;
      const noteEl = document.getElementById('note_' + it.pack_id);
      if (noteEl && typeof it.author_note === 'string') noteEl.value = it.author_note;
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
  downloadBlob('sp15b_incremental_author_signoff.json', 'application/json;charset=utf-8', JSON.stringify(collectState(), null, 2));
}}

function csvEsc(v) {{
  return '"' + String(v == null ? '' : v).replace(/"/g, '""') + '"';
}}

function exportCSV() {{
  const st = collectState();
  const header = ['pack_id','priority','source_file','pages','author_status','checklist_done','author_note','exported_at'];
  const lines = [header.join(',')];
  st.items.forEach(it => {{
    const done = (it.checklist_checked || []).filter(Boolean).length + '/' + (it.checklist_checked || []).length;
    lines.push([it.pack_id, it.priority, it.source_file, it.pages, it.author_status, done, it.author_note, st.exported_at].map(csvEsc).join(','));
  }});
  downloadBlob('sp15b_incremental_author_signoff.csv', 'text/csv;charset=utf-8', '\\uFEFF' + lines.join('\\r\\n'));
}}

function resetAll() {{
  if (!confirm('确认重置本轮 5 组新增核验状态吗？')) return;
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
</html>
"""
    wb_path = LOCAL_PACK_DIR / "INDEX_SP15B_INCREMENTAL_VERIFICATION.html"
    wb_path.write_text(wb_html, encoding="utf-8")

    # Verify zero broken local image links
    img_refs = re.findall(r"src='(assets/[^']+)'", wb_html)
    missing = [r for r in img_refs if not (LOCAL_PACK_DIR / r).exists()]
    assert not missing, f"Broken local scan links: {missing}"

    metrics = {
        "incremental_pack_count": len(packs),
        "all_default_pending": all(p["verification_status"] == "pending_author_verification" for p in packs),
        "local_scan_pngs_rendered": len(img_refs),
        "broken_local_links": len(missing),
        "local_workbench_html": str(wb_path).replace("\\", "/"),
        "repo_queue_csv": str(queue_csv.relative_to(REPO_ROOT)).replace("\\", "/"),
        "github_scan_upload": False,
    }
    print(json.dumps(metrics, indent=2, ensure_ascii=False))
    return metrics


if __name__ == "__main__":
    build_incremental_pack()
