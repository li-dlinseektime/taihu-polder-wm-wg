"""
build_v0_2_and_diff_audit.py
----------------------------
Reproducibly builds SP-07C v0.2 independent reconstruction dataset, verifies
raw file SHA-256 and verbatim quotes against original HTML DOM blocks, performs
Round 2 record-by-record diff audit against SP-07B baseline (35 records + 5
lineage relations) WITHOUT modifying any SP-07B files, and constructs the
6-dimension typed WM-WG relation graph.

Usage (from repo root):
    $env:TAIHU_RAW='G:\\...\\原始资料库（SP-07）'
    python scripts/sp07c/build_v0_2_and_diff_audit.py
"""

import csv
import hashlib
import json
import os
import re
from collections import Counter
from pathlib import Path
from lxml import html as lhtml

REPO_ROOT = Path(__file__).resolve().parents[2]
DATA_V02 = REPO_ROOT / "data" / "sp07c_v0_2"
DATA_V02.mkdir(parents=True, exist_ok=True)

RAW_DEFAULT = Path(
    r"G:\其他计算机\我的笔记本电脑\A历史地理韧性课题\水政策小论文\原始资料库（SP-07）"
)
RAW_ROOT = Path(os.environ.get("TAIHU_RAW", str(RAW_DEFAULT)))

SOURCE_FILES = {
    "X01": RAW_ROOT / "01_历史志书与工程资料" / "X01_斜塘镇志_农田水利.html",
    "X02": RAW_ROOT / "01_历史志书与工程资料" / "X02_斜塘镇志_村.html",
    "V01": RAW_ROOT / "01_历史志书与工程资料" / "V01_胜浦镇志_水利.html",
    "V02": RAW_ROOT / "01_历史志书与工程资料" / "V02_胜浦镇志_大事记.html",
}

EXPECTED_SHA256 = {
    "X01": "0eb16d73a3920112",
    "X02": "8d044d9ab0628cb3",
    "V01": "ad27614c7667c27d",
    "V02": "7878f5a552c5b080",
}


def norm_compact(s: str) -> str:
    return re.sub(r"[\s|｜]+", "", s or "")


def load_html_blocks(path: Path) -> tuple[str, dict[str, str], str]:
    rb = path.read_bytes()
    sha = hashlib.sha256(rb).hexdigest()
    try:
        text = rb.decode("utf-8")
    except UnicodeDecodeError:
        text = rb.decode("gb18030", errors="replace")
    doc = lhtml.fromstring(text)
    nodes = doc.xpath("//p[not(ancestor::table)] | //tr")
    blocks = {}
    all_parts = []
    for idx, el in enumerate(nodes, 1):
        tag = el.tag.lower() if isinstance(el.tag, str) else ""
        if tag == "tr":
            cells = el.xpath("./td|./th")
            val = " | ".join(re.sub(r"\s+", "", "".join(c.itertext())) for c in cells)
        else:
            val = re.sub(r"\s+", "", "".join(el.itertext()))
        blocks[f"B{idx}"] = val
        if val:
            all_parts.append(val)
    return sha, blocks, "\n".join(all_parts)


def verify_quote_in_source(quote: str, locator: str, blocks: dict[str, str], full_text: str) -> str:
    if not quote:
        return "FAIL_EMPTY"
    # Extract all B-ids mentioned in locator
    b_ids = re.findall(r"B\d+", locator or "")
    # Handle ranges like B100-B104
    for m in re.finditer(r"B(\d+)\s*[-–~]\s*B?(\d+)", locator or ""):
        a, b = int(m.group(1)), int(m.group(2))
        if b >= a and (b - a) <= 60:
            b_ids.extend(f"B{i}" for i in range(a, b + 1))
    b_ids = sorted(set(b_ids), key=lambda x: int(x[1:]))

    loc_blob = norm_compact("".join(blocks.get(bid, "") for bid in b_ids))
    full_blob = norm_compact(full_text)

    # Split multi-segment quotes joined by ... / …… / ; / newline
    segments = [
        norm_compact(seg)
        for seg in re.split(r"(?:\.{3}|…{1,2}|\n|；\s*\.\.\.|\[B\d+\])", quote)
        if len(norm_compact(seg)) >= 6
    ]
    if not segments:
        segments = [norm_compact(quote)]

    if loc_blob and all(seg in loc_blob for seg in segments):
        return "EXACT_LOCATOR"
    if all(seg in full_blob for seg in segments):
        return "EXACT_SOURCE"
    # Fallback: check 80% of segments
    hit = sum(1 for seg in segments if seg in full_blob)
    if segments and hit / len(segments) >= 0.8:
        return "PARTIAL_SEGMENT_EXACT"
    return "NEEDS_CHECK"


def infer_period_bucket(ys, ye, time_raw: str, ev_kind: str = "") -> str:
    tr = time_raw or ""
    # Stock/status tables spanning historical build years up to late-1980s/1999 represent P4 terminal stock
    if ye is not None and ye >= 1988 and ("1999" in tr or "1988" in tr or "1992" in tr or "1997" in tr or "现状" in tr or "至1999" in tr or ev_kind == "statistic"):
        return "P4_1980_1999_PostHRS_Formalization"
    if ys is None and ye is None:
        if any(k in tr for k in ["民国", "解放前", "清", "建国前"]):
            return "P0_Pre1949_Background"
        if "今" in tr or "防汛季节" in tr or "10月下旬" in tr or "每年" in tr:
            return "P4_1980_1999_PostHRS_Formalization"
        return "PX_Undated_Snapshot"
    y = ys if ys is not None else ye
    if y < 1949:
        return "P0_Pre1949_Background"
    if y <= 1957:
        return "P1_1949_1957_Early_Reform"
    if y <= 1970:
        return "P2_1958_1970_Commune_Early_Polder"
    if y <= 1979:
        return "P3_1971_1979_Campaign_Lianwei"
    return "P4_1980_1999_PostHRS_Formalization"


def map_canonical_object(rec: dict) -> tuple[str, str]:
    """Return (object_id, case_group) aligned with SP-07B IDs + clean v0.2 extensions."""
    tid = rec["temp_id"]
    name = rec["object_name"]
    scale = rec["object_scale"]
    src = rec["source_id"]

    if src in ("X01", "X02"):
        cg = "xietang_sangtian"
        if tid in ("XT_R1_021", "XT_R1_051"):
            return "SA", cg
        if tid in ("XT_R1_031",):
            return "S1_SLUICES", cg
        if tid in ("XT_R1_035",):
            return "S1_DRAIN_STATION", cg
        if tid in ("XT_R1_036",):
            return "S1_VILLAGE_STATIONS", cg
        if tid in ("XT_R1_039",):
            return "S1_CENTER_RIVER", cg
        if tid in ("XT_R1_046", "XT_R1_047", "XT_R1_048", "XT_R1_049", "XT_R1_050"):
            return "SV", cg  # 桑田行政村 (distinct from S1 桑田圩!)
        if "桑田" in name:
            return "S1", cg
        if "救灾委员会" in name:
            return "XT_RELIEF_1950", cg
        if "抽水机站" in name or "管理服务站" in name or "生产建设科" in name:
            return "XT_AGENCY", cg
        if "120多只" in name:
            return "XT_SMALL_POLDERS", cg
        if "南北两大联圩" in name:
            return "XT_NS_LIANWEI", cg
        if "东方红" in name or "天仙" in name or "南湖" in name or "西沙湖" in name or "斜渔" in name or "娄斜港" in name:
            return "XT_PEER_PROJECT", cg
        return "XT", cg
    else:
        cg = "shengpu_shengxi"
        if tid in ("SP_R1_016", "SP_R1_017", "SP_R1_042"):
            return "VN", cg
        if tid in ("SP_R1_006",):
            return "VN_RIVERS", cg
        if tid in ("SP_R1_023",):
            return "V1_STATIONS", cg
        if "胜西" in name:
            return "V1", cg
        if tid in ("SP_R1_011",):
            return "V0", cg
        if tid in ("SP_R1_012",):
            return "V4", cg
        if tid in ("SP_R1_004", "SP_R1_005", "SP_R1_041"):
            return "VT_BORDER_RIVERS", cg
        if tid in ("SP_R1_003", "SP_R1_043"):
            return "VT_QINGQIUPU", cg
        if tid in ("SP_R1_026", "SP_R1_027", "SP_R1_028", "SP_R1_038", "SP_R1_048"):
            return "VT_AGENCY", cg
        if "太浦河" in name or "西太湖" in name or "东沙湖" in name:
            return "VT_REGIONAL_MOB", cg
        return "VT", cg


# Explicit Round 2 diff audit classification for every Round 1 record against SP-07B (35 records)
# Categories strictly required by prompt:
#   EXISTING_MATCH | NEW_EVIDENCE | NEEDS_REVISION | SOURCE_AMBIGUITY | EXCLUDE_FROM_ANALYSIS
R1_TO_SP07B_AUDIT = {
    # --- XIETANG (XT_R1_001 .. XT_R1_052) ---
    "XT_R1_001": ("NEW_EVIDENCE", "", "新增1949年解放初斜塘严重水灾背景，解释1950救灾治水动因"),
    "XT_R1_002": ("NEW_EVIDENCE", "", "核心新增：1950年上半年斜塘5小乡生产水利救灾委员会及“民圩民修、按田分方、按劳出力、按方给粮”负担政策（须注桑田1959年前属甪直/淞南，不得下推）"),
    "XT_R1_003": ("NEW_EVIDENCE", "", "新增1950年上半年全乡120余零星小圩加高加固记录（与XT_R1_002构成早年镇域WM-WG双侧）"),
    "XT_R1_004": ("NEW_EVIDENCE", "", "新增1954年特大洪水冲垮零星小圩、受灾17641.76亩（37.5%）事件，系由小圩转联圩的直接触发点"),
    "XT_R1_005": ("NEW_EVIDENCE", "", "新增1954年冬改小圩建斜塘河南北两大联圩及引发圩心低田排灌困难的新矛盾记录"),
    "XT_R1_006": ("NEW_EVIDENCE", "", "新增1958年冬公社三级干部会动员4445壮劳力苦战100天建天仙圩与金家堰灌区记录"),
    "XT_R1_007": ("EXISTING_MATCH", "M01;G01", "与SP-07B M01/G01（X01 B10，1963冬桑田联圩4200人）独立一致命中；补充血吸虫病兼治目标与1970改名回写提示"),
    "XT_R1_008": ("NEW_EVIDENCE", "", "新增70年代至1978年斜塘“四分开、两控制”建成8只联圩（28905亩、外堤28.6km）区域格局"),
    "XT_R1_009": ("NEEDS_REVISION", "G02", "SP-07B G02仅截取X01 B20后半句（1976拨款），遗漏前半句“60年代县、社两级多次投入人力物力财力整治，效果甚微”关键反例/低效前史"),
    "XT_R1_010": ("NEEDS_REVISION", "G02", "对应SP-07B G02（1976县政府拨款3年新农村建设）；SP-07B将其编码于(S1,S76,新农村建设)而将1977-79施工编于(SA,S77/S79)，人为割裂拨款与施工链"),
    "XT_R1_011": ("SOURCE_AMBIGUITY", "M06", "对应SP-07B M06（X01 B21，2650亩/6机房/5闸）；与B46套闸数（1座 vs 2座）及X02 B304 1997年耕地（2270亩 vs 950.8亩）存在口径差异，年份未明"),
    "XT_R1_012": ("NEW_EVIDENCE", "", "新增X01表2-3-1桑田圩耕地高程分级数据（3.0m以下93亩至4.5m以上，合计2650亩），为高低田分级排水提供微地形依据"),
    "XT_R1_013": ("EXCLUDE_FROM_ANALYSIS", "", "邻圩东方红联圩（金家堰等8村）得名及基本情况，仅作镇域对照参考，不纳入桑田核心纵向主链"),
    "XT_R1_014": ("EXCLUDE_FROM_ANALYSIS", "", "镇内对照低田圩（天仙圩2440亩，排涝228mm），保留作斜塘内部对照，不混入桑田本体"),
    "XT_R1_015": ("EXISTING_MATCH", "M07", "与SP-07B M07（X01 B38桑田圩堤6.3km）一致，并补齐B37全镇8联圩28.6km+南湖/沙湖合计32.83km分母校验"),
    "XT_R1_016": ("SOURCE_AMBIGUITY", "", "新增桑田圩块石浆砌护坡1.7公里（X01 B39）；但全镇护坡分项加总6.825km与原文总计5.68km冲突，属原资料算术歧义"),
    "XT_R1_017": ("EXISTING_MATCH", "G05", "与SP-07B G05（X01 B40，村组分工管堤、镇农机水利服务站汛期统一指挥、沙湖南湖专人管护）独立一致命中"),
    "XT_R1_018": ("EXCLUDE_FROM_ANALYSIS", "", "1968年南湖（独墅湖）围垦工程属镇内非桑田独立项目，仅保留作镇级围垦筹资参考"),
    "XT_R1_019": ("EXCLUDE_FROM_ANALYSIS", "", "1969-1970西沙湖跨公社围垦工程，非桑田对象，不纳入桑田主分析"),
    "XT_R1_020": ("NEW_EVIDENCE", "", "新增70年代江苏省“吨粮田”六条标准及斜塘全社建成3.12万亩“吨粮方”政策目标锚点"),
    "XT_R1_021": ("SOURCE_AMBIGUITY", "M05;G04", "对应SP-07B M05/G04（X01 B46，1977.11-1979底3907壮劳力、5河6.84km、12.25万方）；与X02 B306分河土方和169871.6方及B20起始年1976存在原资料冲突"),
    "XT_R1_022": ("EXCLUDE_FROM_ANALYSIS", "", "1958年大娄、天仙机房明渠工程（桑田尚未划入斜塘），仅作全镇渠系史背景"),
    "XT_R1_023": ("NEW_EVIDENCE", "", "新增1962年吴县水利局推广“四快”低渠与斜塘公社动员1400人10天改渠15300米的技术—组织协同案例"),
    "XT_R1_024": ("NEW_EVIDENCE", "", "新增1972-1978灰土暗渠因施工规程不严与树根破坏坍塌而于1979年后停建的工程回撤/执行落差证据"),
    "XT_R1_025": ("NEW_EVIDENCE", "", "新增60年代至1975年田间沟道由灌排不分演进为“四面脱空”田台化的农田WM技术演变"),
    "XT_R1_026": ("NEW_EVIDENCE", "", "新增1960拆旧船板建木渡槽→1965-66改建倒虹吸的跨河输水与航运冲突解决记录"),
    "XT_R1_027": ("EXCLUDE_FROM_ANALYSIS", "", "70年代一般支斗门材质演进（砖石木门→预制构件），属镇域技术细节，非核心WM-WG关系主线"),
    "XT_R1_028": ("NEW_EVIDENCE", "", "新增1959-1990s传统龙骨水车（三车）退出轨迹及1983联产承包后短暂复现细节"),
    "XT_R1_029": ("NEW_EVIDENCE", "", "新增联圩后封坝阻航/高低田水位冲突催生“三分开一控制→四分开二控制”工程适配机制"),
    "XT_R1_030": ("NEW_EVIDENCE", "", "新增1964年起斜塘结合联圩建“三闸”（1997全镇套闸9、防洪闸33、分级闸1）及低田/半高田设闸分化规则"),
    "XT_R1_031": ("NEW_EVIDENCE", "", "核心新增：X01表2-3-2列出桑田圩5座具名防洪闸（1977南河、1978西谢村、1993新开河、1994大队部、1995西河口），补齐90年代桑田延续建设证据"),
    "XT_R1_032": ("NEW_EVIDENCE", "", "新增民国私营戽水→1955吴县国营抽水机站公私合营统调的产权与服务体制前史"),
    "XT_R1_033": ("NEW_EVIDENCE", "", "核心新增：1962年大娄机房选址低洼致涝3000亩后，公社向县水利局申请迁拆重组为3站的“工程失效→跨层级调整”完整机制链"),
    "XT_R1_034": ("NEW_EVIDENCE", "", "核心新增：70年代电灌反超机灌（1978达峰），而80年代家庭联产承包责任制后柴油机灌面积与效率再度反超集体电灌，直接揭示制度变迁对WM技术选择的影响"),
    "XT_R1_035": ("NEEDS_REVISION", "", "核心补证并修正SP-07B Issue 05：X01表2-3-3载1976.8竣工桑田北大荒排涝机泵（80马力/2650亩，“双田圩”），结合X02 B28明确“双田=桑田”，确立其归属桑田圩"),
    "XT_R1_036": ("NEW_EVIDENCE", "", "核心新增：X01表2-3-4载桑田4座具名村办机电泵站（1973建1座、1977建3座，均未废除），补齐SP-07B缺失的桑田站级产权（全村办）与存续证据"),
    "XT_R1_037": ("NEW_EVIDENCE", "", "核心新增：X01表2-3-4全镇48站双轨权属（60年代国营 vs 70年代村办）及1980-1986废除9站的联产承包后设施退出格局"),
    "XT_R1_038": ("NEW_EVIDENCE", "", "新增1976-1977斜塘配合吴县拓浚娄江，动员5000壮劳力开挖娄斜港/南娄斜港贯通太湖泄洪道的县社协同工程"),
    "XT_R1_039": ("NEW_EVIDENCE", "", "新增X01 B212桑田中心河1977.11断面参数（2.1km、6.8万方、底宽3m），与X02 B306（2099.5m、67755.6方）互相印证"),
    "XT_R1_040": ("NEW_EVIDENCE", "", "新增50年代末至70年代斜塘生产河道新开21条19.2公里（兼顾排灌与农船交通）"),
    "XT_R1_041": ("NEW_EVIDENCE", "", "核心新增：X01 B216补齐1949-1958斜塘农水管理由县生产建设科转归公社管委会的早期机构链"),
    "XT_R1_042": ("NEW_EVIDENCE", "", "核心新增：X01 B217补齐1960.6斜塘国营抽水机站→1970下放社办农机水电管理站（国家干部调出、亦工亦农接替）的关键体制下放节点"),
    "XT_R1_043": ("NEEDS_REVISION", "G06", "对应SP-07B G06（X01 B218 1982定员5人年补600元）；补全SP-07B漏录的1983定编8人、1987增至9人及1992改名水利管理服务站协助乡政府职责"),
    "XT_R1_044": ("NEW_EVIDENCE", "", "新增1994年苏州工业园区设立后斜塘镇分划（北21村入园区规划区，含桑田村在内的南12村辟为规划区外斜塘分区），解释现代名录未列桑田的制度空间背景"),
    "XT_R1_045": ("EXCLUDE_FROM_ANALYSIS", "", "X02 B7全镇农田建设综述（含1956高级社迁坟、1996关停砖窑等），多涉一般农业，仅桑田无桥阻隔细节可供背景引用"),
    "XT_R1_046": ("NEEDS_REVISION", "", "核心补证：X02 B28表1-4-1明确“桑田曾书写名双田”，直接解决SP-07B Issue 05的异名悬案"),
    "XT_R1_047": ("NEW_EVIDENCE", "", "核心新增：X02 B76/B302完整桑田村政区沿革（解放前属甪直板桥乡→1957淞南乡→1959.4始划入斜塘公社21大队→1970桑田大队→1983桑田村），划定1959年前斜塘镇制不可下推桑田的硬边界"),
    "XT_R1_048": ("SOURCE_AMBIGUITY", "", "新增X02 B301/B303桑田村5段河道总长7.9km（中心港2300m等），与1977开挖5河6.84km口径不同，须区分后期全村河道与1977单次工程"),
    "XT_R1_049": ("EXCLUDE_FROM_ANALYSIS", "", "1997年桑田村户数人口产值统计（其中耕地950.80亩与X01 B21之2270亩差异已标于口径冲突，其余纯经济指标不入WM-WG主分析）"),
    "XT_R1_050": ("NEW_EVIDENCE", "", "新增X02 B305 1955-1980桑田村血吸虫病防治过程，佐证1963联圩“水利+血防”双重目标的历史真实性"),
    "XT_R1_051": ("NEEDS_REVISION", "M02;M03;M04;G03", "对应SP-07B M02/M03/M04/G03（X02 B306）；SP-07B对M03（筑堤12387工日）和M04（1978平田出动民工3097人次）均漏编WG劳力动员侧，人为放大单侧缺口"),
    "XT_R1_052": ("EXCLUDE_FROM_ANALYSIS", "", "斜渔村沙湖低田住房倒塌案例属非桑田围垦村落，可作外围风险注记，不入桑田核心矩阵"),

    # --- SHENGPU (SP_R1_001 .. SP_R1_055) ---
    "SP_R1_001": ("NEW_EVIDENCE", "", "新增V01 B5胜浦全镇水系地势与建国后总账（水域13.5%、联圩4、排灌站37→30座、1998-99清淤65河）"),
    "SP_R1_002": ("NEW_EVIDENCE", "", "新增V01 B7 70年代胜浦河网骨架改造总账（县河1、乡河3、生产河11）"),
    "SP_R1_003": ("NEW_EVIDENCE", "", "核心新增：1976.12-1977.1青秋浦（胜西联圩西界主干河）拓浚改道，胜浦出动3524人挖18.5万方并与唯亭跨公社协同施工"),
    "SP_R1_004": ("NEW_EVIDENCE", "", "新增V01 B9新浦河（胜西东界）全长5.9km、1975.12-76.1开挖4.793km及伴随拆迁细节"),
    "SP_R1_005": ("NEW_EVIDENCE", "", "新增V01 B10友谊河（胜西北界，2.76km、7.44万方）与新浦河同期施工"),
    "SP_R1_006": ("SOURCE_AMBIGUITY", "", "新增V01 B11-13胜西中心河（由沽浦重开，此处载3.23km vs B42载2.32km，原资料数字倒置）、6372人次民工及拆迁3大队民房247间"),
    "SP_R1_007": ("NEW_EVIDENCE", "", "新增1998-1999年胜浦全镇河道淤积整治（清淤19+46=65条、24.4km）维护证据"),
    "SP_R1_008": ("NEW_EVIDENCE", "", "新增建国前个体零散筑堤→1954大水后各乡组织建“保家圩”及生物护堤（水花生/芦苇）的早期组织演进"),
    "SP_R1_009": ("NEW_EVIDENCE", "", "新增1959年底7446民工加高五浦一江圩堤与1975冬起建标准圩岸54km/石护坡5.84km"),
    "SP_R1_010": ("NEW_EVIDENCE", "", "新增1999年全镇加高加宽防洪圩堤21800米（64处、9万余方）灾中/灾后应急加固"),
    "SP_R1_011": ("EXISTING_MATCH", "M08", "与SP-07B M08（V01 B20，1975前6只自然联圩）一致，并补齐B21-26六圩各自具体四至/界河描述（含金家、红旗、陆巷三圩位于尖浦—青秋浦间）"),
    "SP_R1_012": ("EXISTING_MATCH", "M09", "与SP-07B M09（V01 B27，1975底6圩重组为4大联圩）一致，并补齐B28-31各联圩界河"),
    "SP_R1_013": ("SOURCE_AMBIGUITY", "M14", "对应SP-07B M14（V01表2-3-1 B38胜西1999统计：11217亩、8站511kW/10.04m³/s、排涝200mm）；与表2-3-2逐站加总513kW/10.49m³/s存在微差"),
    "SP_R1_014": ("NEW_EVIDENCE", "", "新增V01表2-3-1全镇四大联圩横向对比统计（界浦/胜东/胜西排涝200mm vs 翻身150mm）"),
    "SP_R1_015": ("NEW_EVIDENCE", "", "新增V01 B42前半段胜西联圩5村辖域（南巷/旺坊/胜巷/褚巷/邓巷）、地形高程3.5-3.8m及1958筑堤/1960跃进红旗两站（抗雨50mm）前史基线"),
    "SP_R1_016": ("EXISTING_MATCH", "M11", "与SP-07B M11（V01 B42，1976春胜西北4大队5000亩吨粮方综合治理）独立一致命中，并补记治理后御1954年型洪水、日抗雨181mm实际防洪标准"),
    "SP_R1_017": ("EXISTING_MATCH", "G10;G11;G12;G13", "与SP-07B G10-G13（V01 B42总投资35.66万四级分担）独立一致命中，并补记用工21.4万工日"),
    "SP_R1_018": ("EXISTING_MATCH", "M12;M13", "与SP-07B M12/M13（1985增建1站、1987全圩8站510kW/日抗雨210mm）一致，并补记1984年获江苏省水利厅“半高田联圩治理先进典型”奖"),
    "SP_R1_019": ("NEW_EVIDENCE", "", "新增1963-1999胜浦“三闸”从临时打桩筑坝→7座套闸→改防洪闸50座→1999检修52座的设施演化"),
    "SP_R1_020": ("SOURCE_AMBIGUITY", "", "核心新增：V01 B49分级控制闸“高田高排、低田低排，先排低田、后排高田”运行调度原则（同时检出B49称1980年起建 vs B42称胜西1976已建1座的年份歧义）"),
    "SP_R1_021": ("NEW_EVIDENCE", "", "新增胜浦传统“三车”1957(1314部)→1964(1093部)→1969淘汰的动力替代过程（可与斜塘对比）"),
    "SP_R1_022": ("NEW_EVIDENCE", "", "核心新增：V01 B57-58胜浦排灌站历代筹建机制（70年代机电站统排、大队按圩区投资建21站）及90年代因“金光”纸业项目拆除5站的园区化缩减"),
    "SP_R1_023": ("NEEDS_REVISION", "M71;M72;M73;M74;M75;M76;M77;M78", "对应SP-07B M71-M78（V01表2-3-2胜西8站）；SP-07B仅编入WM表而遗漏“国有2座(1959) vs 集体6座(1974-85)”双轨产权的WG资产治理编码，且表列1959建造与B42 1960建成存1年差"),
    "SP_R1_024": ("NEW_EVIDENCE", "", "核心新增：V01表2-3-2全镇30站双轨产权格局（国有9座集中1959-68 vs 集体21座集中70年代大队投建），与斜塘48站格局高度平行"),
    "SP_R1_025": ("EXISTING_MATCH", "G08", "与SP-07B G08（V01 B92，村机电灌溉站规划+镇站10月下旬布置岁修+管水员划段包干）一致，并补记B93外三沟1056条及低田改鱼池工程背景"),
    "SP_R1_026": ("EXISTING_MATCH", "G09", "与SP-07B G09（V01 B96，胜浦机水站1962-1982五次体制演进）独立一致命中"),
    "SP_R1_027": ("NEW_EVIDENCE", "", "核心新增：V01 B97/99-101 1999年胜浦机水站31人（定编13人）“管理与经营分设”及工程/灌溉/机电三类具体管理职责清单"),
    "SP_R1_028": ("NEW_EVIDENCE", "", "新增V01 B103-104胜浦机水站通过农机门市部、水利物资站、加油站经营创收并自备挖泥船1条的机构财务自持模式"),
    "SP_R1_029": ("EXCLUDE_FROM_ANALYSIS", "", "1931/1934/1935民国旱涝抗租背景（今胜浦境域），仅作长时段前史背景，不入1949后WM-WG主矩阵"),
    "SP_R1_030": ("EXCLUDE_FROM_ANALYSIS", "", "1912-1948民国区乡行政沿革，纯背景区划史"),
    "SP_R1_031": ("NEW_EVIDENCE", "", "新增1949-1957胜浦乡建制合并沿革及陆巷村=今胜巷村（胜西五村之一）的地名谱系锚点"),
    "SP_R1_032": ("NEW_EVIDENCE", "", "核心新增：1954年7月28日特大洪涝水位4.05米、三乡受淹16564亩及政府排涝抢险基准事件"),
    "SP_R1_033": ("NEW_EVIDENCE", "", "新增1958胜浦人民公社建制、1959凤里4村划归斜塘公社及11大队=今旺坊村（胜西五村之一）谱系锚点"),
    "SP_R1_034": ("EXCLUDE_FROM_ANALYSIS", "", "1958.12沽浦抽干积肥搭台演戏，属生活史/积肥事件，非核心WM-WG治理证据"),
    "SP_R1_035": ("NEW_EVIDENCE", "", "新增1959年胜浦出动2027人次（30万+劳动日）跨县支援太浦河一期工程的区域劳力调配记录"),
    "SP_R1_036": ("NEW_EVIDENCE", "", "新增1959.12-1960.1胜浦公社7446民工编成“20中队40排88班”准军事化组织加高五浦一江圩岸"),
    "SP_R1_037": ("NEW_EVIDENCE", "", "新增1959-1962旱涝台风频发、1961公社组织突击队排涝及粮食单产受创记录"),
    "SP_R1_038": ("NEW_EVIDENCE", "", "新增V02 B174确证胜浦机水站成立于1962年3月（精确至月份）"),
    "SP_R1_039": ("EXCLUDE_FROM_ANALYSIS", "", "1964年血防专职副社长结合干浜积肥灭螺，属公共卫生兼带背景"),
    "SP_R1_040": ("EXCLUDE_FROM_ANALYSIS", "", "1970-1972东沙湖围垦建吴县沙湖渔场（仅作翻身联圩北界参考，非胜西对象）"),
    "SP_R1_041": ("NEEDS_REVISION", "M10", "对应SP-07B M10（V02 B258，1975.12-76.1开挖新浦河/友谊河动用民工3268人）；SP-07B仅编WM漏编WG劳力动员，致(VT,Vwinter,开河)误显为单侧缺口"),
    "SP_R1_042": ("EXISTING_MATCH", "G07", "与SP-07B G07（V02 B262，1976.3-5投入6000多劳力胜西吨粮方大会战）一致，并补记拆迁私房190间/集体房57间与总土方151.9万方"),
    "SP_R1_043": ("NEW_EVIDENCE", "", "新增1976-1977青秋浦裁直及1978.1.5苏州地区农田水利现场会在胜浦召开的区域示范认可"),
    "SP_R1_044": ("NEW_EVIDENCE", "", "新增1978-1979胜浦出动650人赴吴江参加太浦河二期工程的持续区域劳力外派"),
    "SP_R1_045": ("NEW_EVIDENCE", "", "核心新增：1980-1983胜浦联产承包→政社分设（胜浦乡政府+经联会+25行政村）基层治理底座转型锚点"),
    "SP_R1_046": ("NEW_EVIDENCE", "", "新增1984.1政社分设后胜浦乡仍组织民工参加西太湖复堤二期工程，表明建乡初期仍保留区域义务工动员机制"),
    "SP_R1_047": ("NEW_EVIDENCE", "", "核心新增：1991.7.5-6洪涝（水位3.91m）全乡动员4636人/123机泵排涝8809亩，及11月灾后加高加固圩岸的“扰动—应急—灾后加固”链"),
    "SP_R1_048": ("NEW_EVIDENCE", "", "新增1991.12.28胜浦机水站投资20万元开办加油站精确时间点，印证水务机构市场化自我造血"),
    "SP_R1_049": ("NEW_EVIDENCE", "", "核心新增：1992.1.15胜浦乡十届四次人代会正式通过《胜浦乡水利工程管理实施细则》，标志1991大涝后乡级水利管护的制度法制化"),
    "SP_R1_050": ("NEW_EVIDENCE", "", "新增1992年（91大涝次年）胜浦乡完成25个水利项目、总投资67万元的灾后资本投入"),
    "SP_R1_051": ("NEW_EVIDENCE", "", "核心新增：1993.8洪涝（水位3.91m，与1991同水位）致14950亩农作物、750户住宅及56家企事业单位受淹，反映90年代乡镇工业化后承灾体结构变化"),
    "SP_R1_052": ("EXCLUDE_FROM_ANALYSIS", "", "1994年冬管现场会及市领导视察，属礼节/行政督导背景，不入核心关系矩阵"),
    "SP_R1_053": ("NEW_EVIDENCE", "", "核心新增：1994.2撤乡建镇、1994.5胜浦镇成建制由吴县划归苏州市/苏州工业园区管委会的重大体制跃迁"),
    "SP_R1_054": ("NEW_EVIDENCE", "", "核心新增：1995.7.6水位3.80m全镇排灌站统一开泵排涝 + 1996-97“金光”纸业征地318公顷（直接解释V01拆除5座排灌站）"),
    "SP_R1_055": ("NEW_EVIDENCE", "", "核心新增：1999.7.1超历史水位4.28m（超1954年4.05m），镇机关全员下乡防汛、苏州工业园区领导现场办公，构成建国50年终期极端洪水治理压力测试"),
}


def main():
    # 1. Copy Round 1 blind JSONs into repo data/sp07c_v0_2/ for immutable traceability
    r1_src_dir = Path(
        r"C:\Users\tmpph\.gemini\antigravity\brain\b2b11c24-80bf-422d-9443-956b593a5955\scratch\sp07c_round1"
    )
    r1_xt_path = DATA_V02 / "round1_blind_xietang.json"
    r1_sp_path = DATA_V02 / "round1_blind_shengpu.json"
    if (r1_src_dir / "xietang_round1_independent.json").exists():
        r1_xt_path.write_text(
            (r1_src_dir / "xietang_round1_independent.json").read_text(encoding="utf-8"),
            encoding="utf-8",
        )
    if (r1_src_dir / "shengpu_round1_independent.json").exists():
        r1_sp_path.write_text(
            (r1_src_dir / "shengpu_round1_independent.json").read_text(encoding="utf-8"),
            encoding="utf-8",
        )

    # 2. Load and hash all 4 raw HTML sources
    src_sha = {}
    src_blocks = {}
    src_full = {}
    for sid, fpath in SOURCE_FILES.items():
        if not fpath.exists():
            raise FileNotFoundError(f"Missing raw file {fpath}. Set TAIHU_RAW env var.")
        sha, blocks, full_txt = load_html_blocks(fpath)
        assert sha.startswith(EXPECTED_SHA256[sid]), f"SHA256 mismatch for {sid}: {sha}"
        src_sha[sid] = sha
        src_blocks[sid] = blocks
        src_full[sid] = full_txt

    # 3. Build worker_execution_log.json
    worker_log = {
        "protocol": "SP-07C Blind Round 1 Independent Reconstruction + Round 2 Diff Audit",
        "anti_anchoring_guard": "Round 1 workers received ONLY parsed B-block text of X01/X02 and V01/V02; SP-07B wm_evidence.csv, wg_evidence.csv, object_lineage.csv, matches.csv, and SP-07B report were never exposed in Round 1.",
        "workers": [
            {
                "worker_id": "xietang_blind_round1",
                "role": "Xietang Blind Extractor",
                "conversation_id": "52205927-6293-4a94-8510-2eeff7589a89",
                "sources_read": ["X01", "X02"],
                "output_artifact": "data/sp07c_v0_2/round1_blind_xietang.json",
            },
            {
                "worker_id": "shengpu_blind_round1",
                "role": "Shengpu Blind Extractor",
                "conversation_id": "fe158d67-855d-4494-9173-a0601845aef2",
                "sources_read": ["V01", "V02"],
                "output_artifact": "data/sp07c_v0_2/round1_blind_shengpu.json",
            },
            {
                "worker_id": "zhoushi_transfer_task_c",
                "role": "Zhoushi Transfer Extractor",
                "conversation_id": "1179bc83-0fd5-4666-bed6-d8fa2b4f3b86",
                "sources_read": ["H00-03", "SP-05B_tables"],
                "output_artifact": "data/sp07c_v0_2/zhoushi_transfer_evidence_v0_2.csv",
            },
        ],
        "source_sha256": src_sha,
    }
    (DATA_V02 / "worker_execution_log.json").write_text(
        json.dumps(worker_log, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    # 4. Load Round 1 records and build evidence_v0_2.csv + diff_audit_vs_sp07b.csv
    xt_data = json.loads(r1_xt_path.read_text(encoding="utf-8"))
    sp_data = json.loads(r1_sp_path.read_text(encoding="utf-8"))
    all_r1 = xt_data["evidence_records"] + sp_data["evidence_records"]

    ev_rows = []
    diff_rows = []
    audit_counter = Counter()
    quote_counter = Counter()

    for rec in all_r1:
        tid = rec["temp_id"]
        sid = rec["source_id"]
        loc = rec["locator"]
        quote = rec["verbatim_quote"]
        vcheck = verify_quote_in_source(quote, loc, src_blocks[sid], src_full[sid])
        quote_counter[vcheck] += 1

        obj_id, case_group = map_canonical_object(rec)
        p_bucket = infer_period_bucket(rec.get("year_start"), rec.get("year_end"), rec.get("time_raw", ""), rec.get("evidence_kind", ""))
        audit_cls, sp07b_ids, rationale = R1_TO_SP07B_AUDIT[tid]
        audit_counter[audit_cls] += 1

        ev_rows.append(
            {
                "evidence_id": tid,
                "case_group": case_group,
                "object_id": obj_id,
                "object_name": rec["object_name"],
                "object_scale": rec["object_scale"],
                "side": rec["side"],
                "period_bucket": p_bucket,
                "time_raw": rec.get("time_raw") or "",
                "year_start": "" if rec.get("year_start") is None else rec["year_start"],
                "year_end": "" if rec.get("year_end") is None else rec["year_end"],
                "evidence_kind": rec["evidence_kind"],
                "task_domain": rec["task_domain"],
                "actors": "; ".join(rec.get("actors") or []),
                "resource_or_burden_detail": rec.get("resource_or_burden_detail") or "",
                "source_id": sid,
                "source_sha256": src_sha[sid],
                "source_locator": loc,
                "section_heading": rec.get("section_heading") or "",
                "summary": rec["summary"],
                "verbatim_quote": quote,
                "verbatim_check": vcheck,
                "ambiguity_or_caveat": rec.get("ambiguity_or_caveat") or "",
                "audit_status_vs_sp07b": audit_cls,
                "linked_sp07b_ids": sp07b_ids,
                "include_in_core_analysis": "NO" if audit_cls == "EXCLUDE_FROM_ANALYSIS" else "YES",
                "verification_status": "agent_independent_unverified",
                "human_status": "unreviewed",
            }
        )

        diff_rows.append(
            {
                "sp07c_id": tid,
                "audit_category": audit_cls,
                "linked_sp07b_ids": sp07b_ids,
                "case_group": case_group,
                "source_id": sid,
                "source_locator": loc,
                "object_id": obj_id,
                "object_scale": rec["object_scale"],
                "side": rec["side"],
                "time_raw": rec.get("time_raw") or "",
                "task_domain": rec["task_domain"],
                "rationale_and_divergence_note": rationale,
                "human_adjudication_status": "PENDING",
            }
        )

    # Verify all 35 SP-07B baseline records are accounted for!
    sp07b_wm = list(csv.DictReader((REPO_ROOT / "data/evidence/wm_evidence.csv").open("r", encoding="utf-8-sig")))
    sp07b_wg = list(csv.DictReader((REPO_ROOT / "data/evidence/wg_evidence.csv").open("r", encoding="utf-8-sig")))
    all_sp07b_ids = {r["evidence_id"] for r in sp07b_wm + sp07b_wg}
    linked_seen = set()
    for r in diff_rows:
        for x in r["linked_sp07b_ids"].split(";"):
            if x.strip():
                linked_seen.add(x.strip())
    missing_sp07b = sorted(all_sp07b_ids - linked_seen)
    assert not missing_sp07b, f"Unaccounted SP-07B records: {missing_sp07b}"

    # Write evidence_v0_2.csv
    ev_path = DATA_V02 / "evidence_v0_2.csv"
    with ev_path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(ev_rows[0].keys()))
        w.writeheader()
        w.writerows(ev_rows)

    # Write diff_audit_vs_sp07b.csv
    diff_path = DATA_V02 / "diff_audit_vs_sp07b.csv"
    with diff_path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(diff_rows[0].keys()))
        w.writeheader()
        w.writerows(diff_rows)

    # 5. Build objects_v0_2.csv (multi-scale with explicit parent hierarchy!)
    objects_v02 = [
        # Xietang / Sangtian hierarchy
        ("XT", "斜塘镇（公社/乡）", "township_or_commune", "", "xietang_sangtian", "镇域上位治理与整体水系框架（注意：桑田1959年4月始划入）"),
        ("XT_RELIEF_1950", "斜塘5小乡生产水利救灾委员会", "township_or_commune", "XT", "xietang_sangtian", "1950年上半年以工代赈与民圩民修负担政策主体"),
        ("XT_AGENCY", "斜塘水务管理服务站体系", "township_or_commune", "XT", "xietang_sangtian", "1960国营抽水机站→1970社办农机水电站→1982农机水利站→1992水利管理服务站"),
        ("XT_SMALL_POLDERS", "斜塘120余零星小圩", "polder_group", "XT", "xietang_sangtian", "1950加固、1954大水溃决并转向联圩"),
        ("XT_NS_LIANWEI", "斜塘河南北两大联圩", "lianwei_polder", "XT", "xietang_sangtian", "1954年冬初建联圩格局"),
        ("S0", "桑田五自然村数十鱼鳞小圩", "polder_group", "S1", "xietang_sangtian", "1963冬合并前零星小圩群（无逐一名册）"),
        ("S1", "桑田圩（曾书双田圩）", "lianwei_polder", "XT", "xietang_sangtian", "1963冬合圩成形，总面积2650亩、外堤6.3km；X02 B28确证双田=桑田"),
        ("SA", "桑田大队新农村综合建设区", "project_or_facility", "S1", "xietang_sangtian", "1976县拨款启动、1977.11-1979底21大队支援施工区（1500亩平整方正化）"),
        ("SV", "桑田行政村（原21大队/桑田大队）", "village_or_brigade", "XT", "xietang_sangtian", "行政村实体：1959.4自淞南公社划入斜塘，1970改桑田大队，1983改村，1994属规划区外斜塘分区（与圩界非自动同界）"),
        ("S1_CENTER_RIVER", "桑田中心河", "project_or_facility", "SA", "xietang_sangtian", "1977.11新开2.1km（2099.5m），航行排灌中轴"),
        ("S1_SLUICES", "桑田圩5座防洪闸群", "project_or_facility", "S1", "xietang_sangtian", "X01表2-3-2：1977/1978/1993/1994/1995建南河等5闸"),
        ("S1_DRAIN_STATION", "桑田北大荒排涝机泵", "project_or_facility", "S1", "xietang_sangtian", "X01表2-3-3：1976.8竣工，80马力，排涝2650亩（表作双田圩）"),
        ("S1_VILLAGE_STATIONS", "桑田4座村办机电泵站", "project_or_facility", "S1", "xietang_sangtian", "X01表2-3-4：1973建1座、1977建3座，均属村办且无废除"),
        ("XT_PEER_PROJECT", "斜塘镇内对照圩区与围垦工程", "project_or_facility", "XT", "xietang_sangtian", "东方红联圩、天仙圩、南湖/西沙湖围垦、娄斜港等（镇内背景对照）"),
        # Shengpu / Shengxi hierarchy
        ("VT", "胜浦镇（公社/乡）", "township_or_commune", "", "shengpu_shengxi", "镇域上位水务体系；1994.5由吴县成建制划归苏州工业园区"),
        ("VT_AGENCY", "胜浦机水站（水利农机管理服务站）", "township_or_commune", "VT", "shengpu_shengxi", "1962建站→1964县社双重全民→1971下放公社→1982分设至今；1991开加油站经营自持"),
        ("V0", "胜浦1975前六只自然联圩", "polder_group", "VT", "shengpu_shengxi", "界浦、金家、红旗、陆巷、翻身、杨家6旧圩"),
        ("V4", "胜浦四大联圩组", "polder_group", "VT", "shengpu_shengxi", "1975年底新浦河/友谊河开挖后重组为界浦/胜东/胜西/翻身4大联圩"),
        ("VT_BORDER_RIVERS", "新浦河与友谊河（联圩界河）", "project_or_facility", "V4", "shengpu_shengxi", "1975.12-76.1动用3268民工开挖，奠定胜西东/北界"),
        ("VT_QINGQIUPU", "青秋浦（胜西西界县级干河）", "project_or_facility", "VT", "shengpu_shengxi", "1976.12-77.1胜浦3524人与唯亭协同裁直拓浚"),
        ("V1", "胜西联圩", "lianwei_polder", "V4", "shengpu_shengxi", "1975底成圩，辖南巷/旺坊/胜巷/褚巷/邓巷5村，11217亩，1984省先进典型"),
        ("VN", "胜西联圩北部吨粮方项目区", "project_or_facility", "V1", "shengpu_shengxi", "1976春涉4大队5000亩综合治理，35.66万四级筹资、21.4万工日"),
        ("VN_RIVERS", "胜西中心河（原沽浦）及11条生产河", "project_or_facility", "VN", "shengpu_shengxi", "1976-77开挖，民工6372人次、拆迁民房247间"),
        ("V1_STATIONS", "胜西联圩8座机电排灌站", "project_or_facility", "V1", "shengpu_shengxi", "1999表2-3-2：国有2座（1959红旗、跃进）+集体6座（1974-85）"),
        ("VT_REGIONAL_MOB", "胜浦跨县外派水利工程（太浦河/西太湖）", "county_regional", "VT", "shengpu_shengxi", "1959/1978太浦河与1984西太湖区域义务工动员"),
    ]
    with (DATA_V02 / "objects_v0_2.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["object_id", "label", "object_scale", "parent_object_id", "case_group", "scope_note"])
        w.writerows(objects_v02)

    # 6. Build object_lineage_v0_2.csv (all 40 Round 1 lineage relations with SHA256 & verification status)
    lin_rows = []
    idx = 0
    for cg, d in [("xietang_sangtian", xt_data), ("shengpu_shengxi", sp_data)]:
        for l in d["lineage_relations"]:
            idx += 1
            sid = l["source_id"]
            lin_rows.append(
                {
                    "lineage_id": f"LIN_V02_{idx:03d}",
                    "case_group": cg,
                    "from_object": l["from_object"],
                    "to_object": l["to_object"],
                    "relation_type": l["relation_type"],
                    "time_raw": l.get("time_raw") or "",
                    "source_id": sid,
                    "source_sha256": src_sha[sid],
                    "locator": l["locator"],
                    "verbatim_quote": l["verbatim_quote"],
                    "note": l.get("note") or "",
                    "verification_status": "agent_independent_unverified",
                    "human_status": "unreviewed",
                }
            )
    with (DATA_V02 / "object_lineage_v0_2.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(lin_rows[0].keys()))
        w.writeheader()
        w.writerows(lin_rows)

    # 7. Build 6-Dimension Typed WM-WG Relationship Table (wm_wg_relations_v0_2.csv)
    # Dimensions:
    #   1. direct_bilateral
    #   2. hierarchical_scope_link
    #   3. temporal_transition
    #   4. lineage_transformation
    #   5. resource_burden_flow
    #   6. evidence_gap_or_tension
    relations = [
        # --- 1. DIRECT BILATERAL (Explicit WM+WG on same object/event) ---
        ("REL_001", "xietang_sangtian", "direct_bilateral", "P1_1949_1957_Early_Reform", "XT_RELIEF_1950", "XT_SMALL_POLDERS", "1950上半年小乡水利救灾委员会以工赈粮负担政策直接组织120余小圩堤防加高加固", "XT_R1_002;XT_R1_003", "direct_text_supported", "仅适用斜塘5小乡；桑田1959前未属斜塘"),
        ("REL_002", "xietang_sangtian", "direct_bilateral", "P1_1949_1957_Early_Reform", "XT", "XT_NS_LIANWEI", "1954大水后各小乡组织加固斜塘河两岸圩堤至4.5m并封坝形成南北两大联圩", "XT_R1_004;XT_R1_005", "direct_text_supported", "联圩引发圩心低田排灌新矛盾"),
        ("REL_003", "xietang_sangtian", "direct_bilateral", "P2_1958_1970_Commune_Early_Polder", "XT", "S1", "1963冬斜塘公社党委组织各大队4200余人围垦筑堤，合并桑田5自然村数十鱼鳞小圩为桑田圩（兼治血防）", "XT_R1_007;XT_R1_050", "direct_text_supported", "1963用“桑田大队”疑后称回写（1970始改名）"),
        ("REL_004", "xietang_sangtian", "direct_bilateral", "P2_1958_1970_Commune_Early_Polder", "XT", "XT_PEER_PROJECT", "1962年大娄机房低洼致涝3000亩后，公社向吴县水利局申请迁站并拆分大娄为3站", "XT_R1_033", "direct_text_supported", "工程失效直接触发公社—县水利局跨级重构"),
        ("REL_005", "xietang_sangtian", "direct_bilateral", "P2_1958_1970_Commune_Early_Polder", "XT", "S1", "1960年代县、社两级多次投入人力物力财力整治桑田圩，但效果甚微", "XT_R1_009", "direct_text_supported", "关键负向效果证据：多级投入并不自动等于工程有效"),
        ("REL_006", "xietang_sangtian", "direct_bilateral", "P3_1971_1979_Campaign_Lianwei", "XT", "SA", "1976县政府拨款近百万启动、1977.11-1979底吴县县委/县政府安排斜塘公社动员21个大队3907壮劳力支援桑田挖5河筑堤平田建闸站", "XT_R1_010;XT_R1_021;XT_R1_051", "direct_text_supported", "拨款在圩章、施工在大队章；1976 vs 1977.11起始年与五河土方差保留待核"),
        ("REL_007", "xietang_sangtian", "direct_bilateral", "P3_1971_1979_Campaign_Lianwei", "SV", "S1_VILLAGE_STATIONS", "1973-1977年桑田建成4座村办机电泵站（表2-3-4明确村办权属且无废除）", "XT_R1_036", "direct_text_supported", "村办权属≠直接证明调度权或水费分摊细则"),
        ("REL_008", "shengpu_shengxi", "direct_bilateral", "P1_1949_1957_Early_Reform", "VT", "VT", "1954年4.05m特大洪涝后，各乡组织人力物力加高五浦一江“保家圩”并植树种芦护堤", "SP_R1_008;SP_R1_032", "direct_text_supported", "灾后动员推动早期圩堤联防"),
        ("REL_009", "shengpu_shengxi", "direct_bilateral", "P2_1958_1970_Commune_Early_Polder", "VT", "VT", "1959.12-1960.1胜浦公社发动7446民工编成20中队40排88班加高加宽五浦一江圩岸", "SP_R1_009;SP_R1_036", "direct_text_supported", "公社化初期准军事化劳力组织典型"),
        ("REL_010", "shengpu_shengxi", "direct_bilateral", "P3_1971_1979_Campaign_Lianwei", "VT", "VT_BORDER_RIVERS", "1975.12-1976.1胜浦动用3268民工开挖新浦河(4.793km)与友谊河，直接奠定胜西等四大联圩界河框架", "SP_R1_004;SP_R1_005;SP_R1_012;SP_R1_041", "direct_text_supported", "修正SP-07B M10漏编WG劳力动员的伪单侧缺口"),
        ("REL_011", "shengpu_shengxi", "direct_bilateral", "P3_1971_1979_Campaign_Lianwei", "VT", "VN", "1976春投入6000+劳力（21.4万工日）、总投资35.66万四级筹资开展胜西北5000亩吨粮方综合治理，抗雨标准升至181mm", "SP_R1_016;SP_R1_017;SP_R1_042", "direct_text_supported", "仅涉胜西北部4大队5000亩，不直接等同全圩11217亩"),
        ("REL_012", "shengpu_shengxi", "direct_bilateral", "P3_1971_1979_Campaign_Lianwei", "VT", "VT_QINGQIUPU", "1976.12-1977.1胜浦出动3524人与唯亭协同裁直拓浚县级干河青秋浦（胜西西界）", "SP_R1_003;SP_R1_043", "direct_text_supported", "跨公社协同治理县级骨干界河"),
        ("REL_013", "shengpu_shengxi", "direct_bilateral", "P3_1971_1979_Campaign_Lianwei", "VT_AGENCY", "V1_STATIONS", "70年代在机电站统一安排下以圩区为单位由生产大队投资建排灌站，形成胜西8站“国有2(1959)+集体6(1974-85)”双轨产权", "SP_R1_022;SP_R1_023;SP_R1_024", "direct_text_supported", "产权性质不直接推定实际调度权"),
        ("REL_014", "shengpu_shengxi", "direct_bilateral", "P4_1980_1999_PostHRS_Formalization", "VT", "VT", "1991.7水位3.91m全乡动员4636人/123机泵排涝8809亩→11月灾后加高圩岸→1992.1乡人代会通过《水利工程管理实施细则》+投67万建25项工程", "SP_R1_047;SP_R1_049;SP_R1_050", "direct_text_supported", "完整呈现“洪水冲击→应急动员→立法规范+灾后投资”闭环"),
        ("REL_015", "shengpu_shengxi", "direct_bilateral", "P4_1980_1999_PostHRS_Formalization", "VT", "VT", "1999.7超历史水位4.28m镇机关全员下乡防汛、苏州工业园区现场办公，同年加高圩堤21800m、清淤46河、检修52闸", "SP_R1_007;SP_R1_010;SP_R1_019;SP_R1_055", "direct_text_supported", "划入园区后的首次特大洪水跨层级应急响应"),

        # --- 2. HIERARCHICAL SCOPE LINKS (Bounded cross-scale applicability WITHOUT pushing township rules down as verified local execution!) ---
        ("REL_016", "xietang_sangtian", "hierarchical_scope_link", "P4_1980_1999_PostHRS_Formalization", "XT_AGENCY", "S1", "镇级圩堤分级管护制度（各村组分工管堤、镇农机水利服务站汛期统一指挥）在制度适用范围上覆盖含桑田圩在内的全镇一般联圩", "XT_R1_015;XT_R1_017", "scoped_applicability_unverified_local", "严守“镇制不下推”：仅证制度覆盖层级，未证桑田逐段责任名册或实测调度"),
        ("REL_017", "xietang_sangtian", "hierarchical_scope_link", "P4_1980_1999_PostHRS_Formalization", "XT_AGENCY", "S1_SLUICES", "1992年斜塘水利管理服务站协助乡政府负责全乡水利建设与工程管理，与桑田1993-1995新建3座防洪闸处于同一镇-圩管辖层级", "XT_R1_031;XT_R1_043", "scoped_applicability_unverified_local", "缺桑田3座90年代防洪闸单项立项与启闭日志"),
        ("REL_018", "xietang_sangtian", "hierarchical_scope_link", "P4_1980_1999_PostHRS_Formalization", "XT", "SV", "1994年苏州工业园区设立将斜塘南12村（含桑田村）划为规划区外斜塘分区，构成桑田未列入现代园区核心5圩名录的上位空间体制边界", "XT_R1_044", "scoped_applicability_unverified_local", "可解释X03现代名录缺桑田的体制原因，但非桑田圩消失证明"),
        ("REL_019", "shengpu_shengxi", "hierarchical_scope_link", "P4_1980_1999_PostHRS_Formalization", "VT_AGENCY", "V1", "镇级岁修制度（村灌溉站冬春规划、镇机水站10月下旬布置三沟疏通、管水员划段包干）及1999年机水站三类管理职能覆盖含胜西在内的全镇联圩", "SP_R1_025;SP_R1_027", "scoped_applicability_unverified_local", "严守“镇制不下推”：无胜西联圩独立管委会或逐村包干名册"),
        ("REL_020", "shengpu_shengxi", "hierarchical_scope_link", "P4_1980_1999_PostHRS_Formalization", "VT_AGENCY", "V1_STATIONS", "胜浦分级控制闸“高田高排、低田低排，先排低田、后排高田”操作原则（含中心河闸）及1995统一开泵指令在层级上衔接胜西联圩站闸体系", "SP_R1_020;SP_R1_054", "scoped_applicability_unverified_local", "中心河闸属胜西北部，但缺少单闸实测启闭日志"),
        ("REL_021", "shengpu_shengxi", "hierarchical_scope_link", "P4_1980_1999_PostHRS_Formalization", "VT", "V1", "1994年胜浦划归苏州工业园区及1996-97金光纸业征地318公顷拆除5座排灌站，直接改写全镇农水资产存量背景（37→30座）", "SP_R1_022;SP_R1_053;SP_R1_054", "scoped_applicability_unverified_local", "已拆5站未逐一列出是否位于胜西内部"),

        # --- 3. TEMPORAL TRANSITIONS (Same object/agency across phases) ---
        ("REL_022", "xietang_sangtian", "temporal_transition", "P2_to_P3_to_P4", "XT_AGENCY", "XT_AGENCY", "斜塘水务机构演进：1960国营抽水机站(4人)→1970下放社办农机水电站(亦工亦农)→1982分出电力(县定员5→9人年补600元)→1992水利管理服务站", "XT_R1_041;XT_R1_042;XT_R1_043", "direct_text_supported", "与胜浦机水站呈现高度平行的“国营→下放公社→分电建站”轨迹"),
        ("REL_023", "shengpu_shengxi", "temporal_transition", "P2_to_P3_to_P4", "VT_AGENCY", "VT_AGENCY", "胜浦机水站演进：1962事业单位企业管理→1963社办公助→1964全民县社双重领导→1971下放公社→1982分出电力→1991开加油站经营自持(1999共31人/定编13人)", "SP_R1_026;SP_R1_027;SP_R1_028;SP_R1_038;SP_R1_048", "direct_text_supported", "比斜塘多出市场化经营创收（加油站/物资站）显性记录"),
        ("REL_024", "xietang_sangtian", "temporal_transition", "P2_to_P3_to_P4", "S1", "S1", "桑田圩三期工程—治理跃迁：1963公社联圩→60年代县社整治效果甚微→1976-79县拨款+21大队会战方正化→1993-95续建3座防洪闸", "XT_R1_007;XT_R1_009;XT_R1_010;XT_R1_021;XT_R1_031", "direct_text_supported", "工程标准由孤岛小圩提升至排涝199mm，但90年代缺独立洪涝绩效检验"),
        ("REL_025", "shengpu_shengxi", "temporal_transition", "P2_to_P3_to_P4", "V1", "V1", "胜西联圩抗灾标准与站群跃迁：1960两站抗雨50mm→1976北部5000亩综合治理抗雨181mm→1985增站改造→1987全圩8站抗雨210mm→1999表列8站排涝200mm", "SP_R1_013;SP_R1_015;SP_R1_016;SP_R1_018", "direct_text_supported", "注意1976仅北部5000亩，与1987/1999全圩11217亩口径不同"),
        ("REL_026", "xietang_sangtian", "temporal_transition", "P3_to_P4", "XT", "XT", "斜塘排灌动力体制逆转：1978电灌面积效率首超机灌→80年代联产承包后柴油机灌再度反超电灌，伴随1980-86废除9座电灌站（桑田4村办站均存续）", "XT_R1_028;XT_R1_034;XT_R1_036;XT_R1_037", "direct_text_supported", "体现宏观农地制度改革（家庭联产承包）对集体水利技术路径的反向塑造"),

        # --- 4. LINEAGE TRANSFORMATIONS (Mergers, splits, orthographic identity, admin transfer) ---
        ("REL_027", "xietang_sangtian", "lineage_transformation", "P2_1958_1970_Commune_Early_Polder", "S0", "S1", "1963冬桑田5自然村数十鱼鳞小圩及芦苇滩合并围垦成桑田圩（且X02 B28确证双田圩=桑田圩）", "XT_R1_007;XT_R1_035;XT_R1_046", "direct_text_supported", "消解SP-07B Issue 05异名悬案，但小圩无逐一名册"),
        ("REL_028", "xietang_sangtian", "lineage_transformation", "P2_1958_1970_Commune_Early_Polder", "SV", "XT", "1959年4月桑田（原甪直板桥乡→淞南公社永安大队）划入斜塘公社改21大队→1970改桑田大队→1983改桑田村", "XT_R1_047", "direct_text_supported", "硬性排除将1950/1954/1958斜塘全乡记录误套于桑田"),
        ("REL_029", "shengpu_shengxi", "lineage_transformation", "P3_1971_1979_Campaign_Lianwei", "V0", "V1", "1975底开挖新浦河/友谊河将6只自然联圩（含金家、红旗、陆巷）重组为4大联圩并析出胜西联圩（辖南巷/旺坊/胜巷/褚巷/邓巷5村）", "SP_R1_011;SP_R1_012;SP_R1_015;SP_R1_031;SP_R1_033", "direct_text_supported", "多对多空间重组，缺1954/1987对比图故无法计算几何重叠率"),
        ("REL_030", "shengpu_shengxi", "lineage_transformation", "P3_1971_1979_Campaign_Lianwei", "V1", "VN", "1976春在胜西联圩北部划定4大队5000亩实施吨粮方子项目，并重开沽浦为胜西中心河", "SP_R1_006;SP_R1_016", "direct_text_supported", "局部子项目不继承全圩11217亩分母"),

        # --- 5. RESOURCE & BURDEN FLOWS (Labor, funds, subsidies, self-financing, asset ownership) ---
        ("REL_031", "xietang_sangtian", "resource_burden_flow", "P1_1949_1957_Early_Reform", "XT_RELIEF_1950", "XT_SMALL_POLDERS", "1950年以工代赈负担规则：“民圩民修，按田分方，按劳出力，按方给粮（工赈粮）”", "XT_R1_002", "direct_text_supported", "前集体化时期的明确田亩—劳力—工赈粮挂钩规则"),
        ("REL_032", "xietang_sangtian", "resource_burden_flow", "P3_1971_1979_Campaign_Lianwei", "XT", "SA", "1976-79桑田示范村：县政府拨款（耗资近百万）+ 全社21个大队跨村抽调3907壮劳力（开河85072工日+筑堤12387工日+平田3097人次）", "XT_R1_010;XT_R1_021;XT_R1_051", "direct_text_supported", "县级财政转移 + 公社跨大队无偿/协作劳力调剂；缺分项决算明细"),
        ("REL_033", "xietang_sangtian", "resource_burden_flow", "P4_1980_1999_PostHRS_Formalization", "XT", "XT_AGENCY", "1982年县水利局对斜塘农机水利管理服务站定员5人、每人每年事业费补贴600元（1983定编8人、1987增至9人）", "XT_R1_043", "direct_text_supported", "县级财政定额事业费补贴支撑乡镇水利专业队伍"),
        ("REL_034", "shengpu_shengxi", "resource_burden_flow", "P3_1971_1979_Campaign_Lianwei", "VT", "VN", "1976胜西北部吨粮方35.66万元四级筹资闭环：县补助11.21万(31.44%) + 社队投资7.95万(22.29%) + 生产队集资11.5万(32.25%) + 社员自筹5万(14.02%)，用工21.4万工日", "SP_R1_017", "direct_text_supported", "无法拆分折工与现金，且属单次建设资本投入非日常运维费"),
        ("REL_035", "shengpu_shengxi", "resource_burden_flow", "P4_1980_1999_PostHRS_Formalization", "VT_AGENCY", "VT_AGENCY", "1991年起胜浦机水站以农机门市部、水利物资站、加油站（投资20万元）经营创收反哺水利农机事业并自备挖泥船", "SP_R1_028;SP_R1_048", "direct_text_supported", "呈现90年代基层水务机构的“事业管理+经营自持”双轨财务机制"),
        ("REL_036", "shengpu_shengxi", "resource_burden_flow", "P2_to_P4", "VT", "VT_REGIONAL_MOB", "胜浦跨期持续承担区域义务工输出：1959太浦河一期2027人次(30万+工日) → 1978太浦河二期650人(26107工日) → 1984政社分设后仍出工西太湖复堤", "SP_R1_035;SP_R1_044;SP_R1_046", "direct_text_supported", "政社分设建乡后跨县水利劳力摊派并未立即消失"),

        # --- 6. EVIDENCE GAPS & EXPLICIT TENSIONS (Distinguishing missing records from documented conflicts/failures!) ---
        ("REL_037", "xietang_sangtian", "evidence_gap_or_tension", "P3_1971_1979_Campaign_Lianwei", "SA", "S1", "【显性记录冲突】桑田五河土方X01 B46载12.25万方 vs X02 B306逐河加总169871.6方（差47371.6方，北东河同报21404方）；起始年1976 vs 1977.11；套闸1座 vs 2座", "XT_R1_010;XT_R1_011;XT_R1_021;XT_R1_051", "explicit_source_tension", "禁止单边改数或计算土方效率，须查原始决算与竣工图"),
        ("REL_038", "xietang_sangtian", "evidence_gap_or_tension", "P4_1980_1999_PostHRS_Formalization", "S1", "XT_AGENCY", "【证据缺口（非治理缺失）】斜塘缺少桑田圩1980-1990s逐站水电费分摊、闸门启闭日志、1991/1999洪水期间桑田实测水位与排涝效果记录", "XT_R1_017;XT_R1_031;XT_R1_036", "archival_evidence_gap", "仅能建构镇—圩层级覆盖关系，不可推断实际运行绩效"),
        ("REL_039", "shengpu_shengxi", "evidence_gap_or_tension", "P4_1980_1999_PostHRS_Formalization", "V1", "V1_STATIONS", "【显性记录冲突】胜西表2-3-1(511kW/10.04m³/s) vs 表2-3-2逐站加总(513kW/10.49m³/s)；中心河长3.23km(B11) vs 2.32km(B42)；分级闸首建1976(B42) vs 1980(B49)", "SP_R1_006;SP_R1_013;SP_R1_016;SP_R1_020;SP_R1_023", "explicit_source_tension", "保留双值不擅删，须以原始设备台账与河段图核验"),
        ("REL_040", "shengpu_shengxi", "evidence_gap_or_tension", "P4_1980_1999_PostHRS_Formalization", "V1", "VT_AGENCY", "【证据缺口（非治理缺失）】胜浦缺胜西联圩独立管委会记录、1992《水利工程管理实施细则》全文、各站水电费村际分摊账本、1999年分圩受灾数据及1954/1987河网对比图", "SP_R1_023;SP_R1_025;SP_R1_049;SP_R1_055", "archival_evidence_gap", "国有2站与集体6站如何协同调度仍待档案/访谈补证"),
        ("REL_041", "xietang_sangtian", "evidence_gap_or_tension", "P3_1971_1979_Campaign_Lianwei", "XT", "XT", "【显性工程/执行失效】1972-1978灰土暗渠因施工规程执行不严与树根破坏坍塌渗漏，1979年后基本停建；1962大娄机房选址低洼致涝3000亩", "XT_R1_024;XT_R1_033", "explicit_operational_tension", "说明工程建设不等于自动有效，存在明确技术与执行张力"),
    ]
    with (DATA_V02 / "wm_wg_relations_v0_2.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow([
            "relation_id",
            "case_group",
            "relation_dimension",
            "period_bucket",
            "source_object_id",
            "target_object_id",
            "relation_summary",
            "evidence_ids",
            "epistemic_strength",
            "boundary_and_caveat",
        ])
        w.writerows(relations)

    print("=== BUILD SP-07C v0.2 SUMMARY ===")
    print(f"Total Round 1 records compiled: {len(ev_rows)}")
    print(f"Verbatim verification: {dict(quote_counter)}")
    print(f"Diff audit vs SP-07B (35 baseline records 100% mapped): {dict(audit_counter)}")
    print(f"Objects v0.2: {len(objects_v02)} | Lineage v0.2: {len(lin_rows)} | Typed Relations v0.2: {len(relations)}")


if __name__ == "__main__":
    main()
