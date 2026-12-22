"""SP-10A: Long-Term Historical Evidence Audit, Source Catalog, WM-WG Profiles, and Quantitative Anchors.

Inherits frozen SP-07D/08B/09A/09B datasets strictly read-only.
Every source is strictly classified into:
  - primary_source_inspected (亲见原文, local archived PDF/HTML verified directly)
  - verified_secondary_scholarship (可靠二手研究, verified bibliographic & content scope)
  - unverified_lead_not_retrieved (未取得原文的线索, quarantined from factual claims)
  - rejected_inapplicable_citation (明确剔除的不适用引文)

Never fabricates citations, page numbers, DOIs, or historical statistics.

Run from repository root:
    python scripts/sp10a/run_sp10a.py
"""

from __future__ import annotations

import csv
import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "scripts" / "sp08b"))

import run_sp08b  # noqa: E402

OUT_SP10A = REPO / "outputs" / "sp10a"

ALLOWED_SOURCE_STATUS = {
    "primary_source_inspected",
    "verified_secondary_scholarship",
    "unverified_lead_not_retrieved",
    "rejected_inapplicable_citation",
}

ALLOWED_CLAIM_VERDICTS = {
    "retain_with_revision",
    "downgrade_and_reframe",
    "withdraw_and_replace",
    "retain_and_strengthen",
}


def build_historical_source_catalog() -> list[dict[str, Any]]:
    """Catalog of 22 historical sources with strict epistemic verification status (zero fabrication)."""
    specs = [
        # --- Primary sources directly inspected on disk (with verified SHA-256) ---
        (
            "HSRC_01", "primary_source_inspected", "H00-04",
            "《松江县水利志》编志组编，《松江县水利志》（送审/定稿印本，约1990年代初，含1991年图照）",
            "PDF pp. 26, 29, 78–79 (印 pp. 3, 6, 56–57)",
            "060e23a4f246149e4ee58b3615727fe3331e19a95f93ef92d113e99850545c94",
            "吴越国(902–979年)华亭建堰闸圩田与都水营田使统辖数千人撩浅军；宋1069农田水利约束、1119围裹华亭泖、1175平江庸田司；元1293修桥闸坝96处动工13万余人、1326松江都水庸田使司；明1404夏原吉浚范家浜引大黄浦；蟠龙塘/通波塘宋元明清民国连续官督疏浚及1723–25三县会浚。",
            "后修县级水利志之历史大事记与河道志，作为晚近方志转述早期史料的可靠地方档案锚点；版权页出版年待补核。",
        ),
        (
            "HSRC_02", "primary_source_inspected", "H00-01",
            "《青浦县水利志》编纂领导小组编，《青浦县水利志》（内部资料，1986年10月第一版）",
            "PDF pp. 25, 31, 97–99, 102–103 (印 pp. 1, 7, 63–65, 68–69)",
            "cbbddffef57ac27b46fc7b9aa85695df04ff32472e7b523c205cab064327f257",
            "唐后期/吴越塘浦圩田与宋初解体为浜泾小圩；明天启六年(1626)知县郑友元令“业主出米，佃户输力，分大圩为小圩，界长圩为短圩，便于戽救”；清咸丰八年(1858)知县陈其元谕乡董督地保率佃农照“业食佃力”修圩；1932/1933/1947民国修圩土方工日经费；建国初2195只分散圩头；1954年全县淹田25.3万亩；1955–56练塘261小圩(52310亩)联圩建闸为东西两大片；60年代跨行政区界小包围建闸97座/电灌站335座；至1985年建成136只圩区(控制耕地37.4万亩、堤长806.2km、平均调蓄水面率7.4%、5档抗雨标准分布)。",
            "已亲见归档PDF原件并核验版权页(1986年10月)；系衔接晚唐吴越、明清业食佃力、民国修圩与1954–1985县域联圩量化演进的核心一手方志。",
        ),
        (
            "HSRC_03", "primary_source_inspected", "H00-02",
            "《青浦水利志》（北京：方志出版社，2006年5月，CIP 2006第042429号；记事下限2000年）",
            "PDF pp. 50, 202–204, 219–220, 227–228, 268 (印 pp. 182–183, 190–191, 231等)",
            "6f74ddf71a718a038702261b3cbe25d7ac140f2d35144fbaa5c5cb661b31aab6",
            "承续青浦清代业食佃力与1954–1985 136圩历史脉络，并详载1999–2000年赵屯江平圩区灾情、青昆边界大控制堤、联并6村、三级筹资744.6万元及六村管委会设立。",
            "已亲见原图目视核验；核心实证江平案例与长时段县域演变之直接衔接锚点。",
        ),
        (
            "HSRC_04", "primary_source_inspected", "H00-03",
            "《周市镇志》（广东人民出版社，ISBN 7-218-02330-4；记事下限1999年）",
            "PDF pp. 69–70, 75, 183–185, 188–189 (印 pp. 35–36, 41, 149–151, 154–155)",
            "53bfb3e13411732583dd4141237f436db1a9d563b9c69ad6da1ee5433b373486",
            "1956年总结1954抗洪教训将全镇127个小圩合并为九大联圩；1960–1999乡镇水利站机构与经费沿革；1999年更楼/庙泾固定站及集体小电灌站名录与1989–1999双尺度成本面板。",
            "已亲见扫描原图核验；构成1954震荡→1956镇域联圩→晚近双尺度核算的直接实证锚点。",
        ),
        (
            "HSRC_05", "primary_source_inspected", "V01",
            "《胜浦镇志·水利》（苏州工业园区档案管理中心官方网页版，2021-02发布）",
            "DOM blocks B11, B35–B38, B42, B60, B71–B78, B92, B96–B104",
            "ad27614c7667c27dcb144449165c9b762691ab4bfaca241dae93932344b72067",
            "1958–1999胜西联圩建堤、1960两站、1976北部5000亩四源筹资35.66万元与21.4万工日、1987全圩8站、1999产权名录及1962–1999镇机水站沿革。",
            "已逐段核对归档HTML原件；纸本出版年待作者核验。",
        ),
        (
            "HSRC_06", "primary_source_inspected", "X01;X02",
            "《斜塘镇志·农田水利 / 村》（苏州工业园区档案管理中心官方网页版，2021-02发布）",
            "X01: B8, B20, B132–B141, B156–B181; X02: B28, B302",
            "0eb16d73a39201124b46e5b1ce033503e9531d59db826078953d1d23e1f625f7",
            "1950年斜塘5小乡工赈粮加固120余零星小圩；1959年桑田划入斜塘；1960年代县社多次整治桑田“效果甚微”；1976年县拨款3年改造。",
            "已逐段核对归档HTML原件；提供关键反例与行政划界检验。",
        ),
        # --- Verified Secondary Scholarship (Bibliographic & substantive scope verified) ---
        (
            "HSRC_07", "verified_secondary_scholarship", "1120:P118",
            "缪启愉 (Miao, Q.), 1982. 《太湖地区塘浦圩田的形成和发展》, 《中国农史》, (1): 12–32; 另见专著《太湖塘浦圩田史研究》（北京：农业出版社，1985）",
            "pp. 12–32 (1982); monograph (1985)", "",
            "系统考证太湖塘浦圩田的起源、唐后期至吴越国及北宋的制度化建构、撩浅军疏浚及宋以后大圩向中小圩田的演变。",
            "权威农史与太湖水利史经典；已核实书目与核心论点，用于替代原稿对早期8th c. BC–10th c. AD的笼统屯田叙事。",
        ),
        (
            "HSRC_08", "verified_secondary_scholarship", "1120:P132",
            "汪家伦 (Wang, J.), 1989. 《东吴屯田与农田水利的开发》, 《中国农史》, (1): 57–64",
            "pp. 57–64", "",
            "考证三国孙吴在江南及长江防线推行的军屯政策与早期农田水利开发。",
            "已核实真实作者为汪家伦、主题为3世纪三国东吴军屯；原稿1120 P43将其错引至10世纪吴越国，SP-10A已归位至东吴早期开发阶段。",
        ),
        (
            "HSRC_09", "verified_secondary_scholarship", "1120:P144",
            "郑肇经 (Zheng, Z., ed.), 1987. 《太湖水利技术史》（北京：农业出版社）",
            "全书体系已核；吴越86年灾次具体页码列为待核线索(见HSRC_19)", "",
            "论述太湖历代水利工程技术演变，包括五代吴越国（公元915年起设都水营田使与撩浅军七八千人）逐年开豁与堰闸蓄泄技术，以及宋明清圩田演变。",
            "权威水利史专著；保留其吴越专业治水队伍与塘浦技术史实，但撤回原稿以“86年仅4水1旱”推论集权低灾率与高绩效的主张。",
        ),
        (
            "HSRC_10", "verified_secondary_scholarship", "1120:P110",
            "蒋兆成 (Jiang, Z.), 1981. 《宋代官田的演变》, 《杭州大学学报（哲学社会科学版）》, (3): 69–80",
            "pp. 69–80", "",
            "研究宋代官田租佃化与土地产权演变背景，涉及江南官田向租佃经营转化的宏观制度环境。",
            "已核实作者与书目；仅可用作宋代土地与租佃背景，不能单独证明“去中心化导致圩田衰败”。",
        ),
        (
            "HSRC_11", "verified_secondary_scholarship", "1120:P113",
            "林金树 (Lin, J.), 1986. 《明代江南塘长论述》, 《社会科学战线》, (2): 169–174",
            "pp. 169–174", "",
            "系统考证明代江南基层水利职役“塘长制”的设立、职责演变（与粮长、里甲的分合）及其在圩岸海塘修防与徭役危机中的作用。",
            "已核实原题为《明代江南塘长论述》（纠正原稿1120 P113将“塘长”误译为“Longmen (Tang Chang)”）；支撑明代基层水利职役与赋役张力分析。",
        ),
        (
            "HSRC_12", "verified_secondary_scholarship", "1120:P129",
            "(明)耿橘、(清)孙峻 撰，汪家伦 整理, 1980. 《筑圩图说及筑圩法》（北京：农业出版社，中国农书丛刊）",
            "1980年8月整理本（并获H00-01 PDF p.97印证孙峻为清嘉庆青浦重固布衣，总结四十种圩头类型）", "",
            "汇总明万历常熟知县耿橘与清嘉庆青浦孙峻的圩田分类（仰盂/覆盆/倾斜圩、四十种圩头）及修筑技术与劳役组织法则。",
            "已核实原书确系明清农田水利古籍整理本（原稿误写为现代论文作者Sun & Geng 1980）；直接证实明清官民共治与地方治水技术知识传统。",
        ),
        (
            "HSRC_13", "verified_secondary_scholarship", "NEW_SP10A",
            "滨岛敦俊 (Hamashima, A.), 1982. 《明代江南农村社会的研究》（《明代江南農村社会の研究》，东京大学出版会；另见〈業食佃力考〉1980）",
            "专著与代表作论点已核实；具体引页待作者选定中/日版本补充", "",
            "经典论证了明中后期江南商品化、地主城居与优免引发的“役困”危机，以及地方社会向“照田派夫”“业食佃力”“均田均役”转型的水利—赋役联动机制。",
            "国际明清史公认权威研究；直接纠正原稿1120将明清简化为“纯分权失灵”和误读1430年改革的缺陷。",
        ),
        (
            "HSRC_14", "verified_secondary_scholarship", "NEW_SP10A",
            "王建革 (Wang, J.), 2013. 《水乡生态与江南社会（9–20世纪）》（北京：北京大学出版社）",
            "专著出版信息与核心论点已核实（系本文通讯作者代表作，具体引页可由作者团队最终定稿补充）", "",
            "从生态环境史与历史地理学视角系统勾勒9–20世纪太湖流域从宏观塘浦体系向细分圩田与泾浜水网的长期演化，以及圩长/塘长等官民共治机制的生态适配。",
            "直接支撑SP-10A“非单一集权/分权线性演进、而是水文技术与社会组织长期协同演化”的核心长时段分析框架。",
        ),
        (
            "HSRC_15", "verified_secondary_scholarship", "1120:P107",
            "高俊峰、韩昌来 (Gao, J., Han, C.), 1999. 《太湖地区圩区及其对洪涝的影响》, 《湖泊科学》, 11(2): 105–109",
            "pp. 105–109", "",
            "分析太湖地区圩田发展与防洪排涝的关系，指出圩堤标准、抽排与调蓄、田面高程及水面率等多重水文工程因子共同影响洪涝风险。",
            "既提供太湖圩区水文背景，也作为洪灾多因子竞争性解释来源，防止将历史洪灾简单归因于单一治理制度。",
        ),
        (
            "HSRC_16", "verified_secondary_scholarship", "NEW_SP10A",
            "高俊峰、陆铭峰 (Gao, J., Lu, M.), 2004. 《太湖流域省市边界圩区建设问题初探》, 《湖泊科学》, 16(3): 203–208",
            "pp. 203–208（摘要400–533 hm²与排涝模数0.83 m³/(s·km²)已核；12800→2600七县市表待核原页，见HSRC_20）", "",
            "研究太湖苏浙沪边界圩区历史演变、规模格局与省际协商需求，给出边界圩区适宜规模参考400–533 hm²及排涝模数0.83 m³/(s·km²)。",
            "提供20世纪后期省市边界联圩规模与跨界协调的宏观学术锚点。",
        ),
        (
            "HSRC_17", "verified_secondary_scholarship", "1120:P142;P143",
            "张根福、吴月芽 (Zhang, G., Wu, Y.), 2012. 《省际边界的水利纠纷与政府运作——以20世纪五六十年代吴江县联圩引发的省际纠纷为例》, 《浙江社会科学》, (9): 91–96+158; 张根福 (Zhang, G.), 2012. 《联圩筑堤的生态与社会效应》, 《中央民族大学学报(哲学社会科学版)》, 39(4): 36–41",
            "pp. 91–96+158; pp. 36–41", "",
            "实证研究1950s–1970s太湖流域联圩工程带来的跨省排水外溢纠纷、两省协商与生态社会效应。",
            "严禁错引为明清“本土知识”（原稿1120 P51错位）；精准归位为第3期（1950s–2000）联圩跨界外部性的重要区域对照文献。",
        ),
        (
            "HSRC_18", "verified_secondary_scholarship", "1120:P121;NEW_SP10A",
            "Nolf, C., Xie, Y., Vannoorbeeck, F., Chen, B., 2021. Delta management in evolution: a comparative review of the Yangtze River Delta and Rhine-Meuse-Scheldt Delta. Asia-Pac. J. Reg. Sci., 5(2): 597–624 (DOI: 10.1007/s41685-020-00177-1); Wang, Y.-W., Pendlebury, J., Nolf, C., 2023 [online 2022]. The water heritage of China: the polders of Tai Lake Basin as continuing landscape. Planning Perspectives, 38(5): 949–974 (DOI: 10.1080/02665433.2022.2135131)",
            "pp. 597–624 (2021); pp. 949–974 (2023)", "",
            "现有最接近的国际先行研究：已从长时段景观遗产与中欧三角洲对比视角讨论太湖圩区演变，提示本文必须以事件级/设施级WM–WG实证与实现状态分层作为增量贡献。",
            "直接回应审稿人2新颖性意见与SP-01B查新发现，在引言与历史章节中显式对话而非忽视先行文献。",
        ),
        # --- Unverified Leads (Quarantined until original page inspection by human authors) ---
        (
            "HSRC_19", "unverified_lead_not_retrieved", "1120:P45;P144",
            "郑肇经 (1987)《太湖水利技术史》中“吴越国86年仅4次水灾、1次旱灾”具体页码与统计口径；另及森田明《清代水利史研究》具体页码",
            "原书页码未亲见", "",
            "SP-01B指出《松江县水利志》吴越纪年为902–979年（78年），与原稿“86年”存在断代口径差，且古籍灾次受史料存留偏差制约。",
            "未取得原页前严禁将“86年4水1旱”写作已核实数据或治理绩效证明；已从主论证撤回。",
        ),
        (
            "HSRC_20", "unverified_lead_not_retrieved", "1120:P51;P134;SP01B",
            "汪同 (Wang, T., 2006)《太湖流域防洪与水资源管理》中1954年“80%圩区破圩”原页分母口径；及高俊峰、陆铭峰(2004) pp. 204–205 边界七县市“12800→2600”原表核验",
            "原书/PDF具体页表待作者亲见核实", "",
            "太湖局公开摘要记1954年“80%圩区破圩”未明按圩数抑或面积计算；高、陆(2004)七县市汇总数字(12800→2600)在SP-01B有检索线索但本轮未直取全文PDF表。",
            "保留为待作者签核之高价值宏观锚点线索；在作者亲见原页前，正文优先使用已亲见原件的青浦(2195→136圩, 1954淹25.3万亩)与周市(127→9联圩)一手数字。",
        ),
        # --- Rejected Inapplicable Citations from Manuscript 1120 ---
        (
            "HSRC_21", "rejected_inapplicable_citation", "1120:P43;P117",
            "Luo, L., Wang, X., Liu, J., et al., 2017. Uncovering the ancient canal-based tuntian agricultural landscape at China's northwestern frontiers. J. Cult. Herit., 23: 79–88",
            "pp. 79–88 (不适用)", "",
            "该文研究中国西北边疆古代绿洲屯田景观，与太湖流域低洼湿地圩田毫无地理与水力可比性。",
            "明确剔除，严禁在新稿中保留。",
        ),
        (
            "HSRC_22", "rejected_inapplicable_citation", "1120:P29;P133",
            "Wang, J., Gao, M., Guo, H., Chen, E., 2016. Spatiotemporal distribution and historical evolution of polders in the Dongting Lake area, China. J. Geogr. Sci., 26: 1561–1578",
            "pp. 1561–1578 (洞庭湖，非太湖/长三角)", "",
            "原稿1120 P29在陈述长三角/太湖研究区概况时误引洞庭湖垸田演化论文。",
            "从研究区概况中剔除；仅在讨论其他流域对比时方可按洞庭湖原范围引用。",
        ),
        (
            "HSRC_23", "primary_source_inspected", "M05",
            "上海市水务局，《上海市圩区治理导则（试行）》（DB31 SW/Z 005—2023，2023年5月发布及实施）",
            "PDF pp. 4, 20, 28 (印 pp. 1, 17, 25; §§1.0.2, 8.0.1–8.0.4, 条文说明表1)",
            "8e020536404e2777d485935d8ba60fd30fa27e2ed49705a5c98477efb6622517",
            "市级试行技术导则：一/二级圩区“宜”行一圩一方案及非排涝期安全开闸活水畅流，“应”服从水利片统一调度，不自动覆盖三级圩；条文说明表1引2022报告载全市304现状圩（青松片155），137个(45.1%)现状边界与规划一致。",
            "已亲见归档PDF原件；提供第四阶段当代系统尺度宏观锚点与规范层级对照。",
        ),
    ]
    rows = []
    for sid, st, orig_ref, bib, loc, sha, content, note in specs:
        if st not in ALLOWED_SOURCE_STATUS:
            raise ValueError(f"{sid}: invalid source status {st}")
        rows.append(
            {
                "hsrc_id": sid,
                "verification_status": st,
                "repo_or_1120_ref": orig_ref,
                "bibliographic_entry": bib,
                "pages_or_blocks": loc,
                "sha256_if_local_archive": sha,
                "key_historical_content": content,
                "usage_boundary_and_audit_note": note,
            }
        )
    return rows


def build_historical_claims_audit_v2(src_ids: set[str]) -> list[dict[str, Any]]:
    """Granular 14-claim historical audit v2 covering Manuscript 1120 P40-P72 & P83-P86."""
    specs = [
        (
            "HCLM_01", "P40–P42;P83", "Phase I (Early & Tuntian)",
            "将“屯田集权治理阶段”连续跨越公元前8世纪（春秋）至公元10世纪（五代吴越），视为持续一千八百年的统一集权体制。",
            "Gao & Han (1999); Miao (1982)", "withdraw_and_replace",
            ["HSRC_07", "HSRC_08", "HSRC_14"],
            "时间跨度严重混同：春秋战国—两汉为早期零星垦殖（原稿P42自身亦称国家介入甚少）；三国东吴(3世纪)为局部军屯；真正制度化的太湖“塘浦圩田”体系形成于晚唐—五代吴越—北宋(8–11世纪)。",
            "将早期零星垦殖与东吴军屯剥离为“制度化前史(Prelude)”，将第一阶段精准界定为“晚唐—吴越—北宋：国家组织骨干塘浦与大型圩田建构期(c. 8th–11th c. CE)”。",
        ),
        (
            "HCLM_02", "P43", "Phase I (Tuntian & Wuyue)",
            "以Luo et al. (2017)论证203–204年东吴在太湖周围推行屯田，又以Wang (1989)论证10世纪吴越国扩张太湖东部水利。",
            "Luo et al. (2017); Wang (1989)", "withdraw_and_replace",
            ["HSRC_08", "HSRC_21", "HSRC_01"],
            "双重引文错配：(1) Luo et al. (2017)研究西北边疆屯田，完全不适用于太湖；(2) Wang (1989)实为汪家伦《东吴屯田与农田水利的开发》（3世纪三国东吴），与10世纪吴越国相隔七百年。",
            "彻底删除Luo et al. (2017)；将汪家伦(1989)准确归位至3世纪东吴军屯前史；吴越国水利改引亲见方志(H00-04 p.29, H00-01 p.97)及缪启愉(1982/1985)、郑肇经(1987)。",
        ),
        (
            "HCLM_03", "P44", "Phase I (Wuyue Hydraulic Org.)",
            "吴越国建立大型塘浦圩田网络并设常备“撩浅军”专司疏浚河渠、修筑堰闸与固堤护岸。",
            "Miao (1982)", "retain_and_strengthen",
            ["HSRC_01", "HSRC_02", "HSRC_07", "HSRC_09"],
            "核心组织史实获多源交叉支持：《松江县水利志》(PDF p.29)明载吴越时期(902–979年)华亭河浦建堰闸称圩田、常设数千人撩浅军由都水营田使统辖；《青浦县水利志》(PDF p.97)与缪启愉(1982/1985)、郑肇经(1987)亦相互印证。唯800–1000公顷单圩规模须标明属二手研究估计而非全流域均数。",
            "保留并强化为第一阶段WM–WG画像核心：国家专设治水机构（都水营田使）与常备工程队伍（撩浅军）直接承接宏观塘浦清淤与口门堰闸维护。",
        ),
        (
            "HCLM_04", "P45–P46;P83", "Phase I (Performance Inference)",
            "以吴越国“86年仅发生4次水灾、1次旱灾”证明高度集权治理带来了极高防洪韧性与农业生产率优势。",
            "Zheng (1987)", "downgrade_and_reframe",
            ["HSRC_09", "HSRC_19", "HSRC_01"],
            "不可支持的绩效归因：(1) 纪年口径存在差异（松江志记902–979为78年，正史吴越建国907–978为72年）；(2) 古籍灾次受文献存留、记灾门槛与地域范围严重影响；(3) 无同时期气候对照与产量分母。",
            "撤回“低灾率/高生产率证明集权优越”的因果推论；仅保留“国家常备队伍与骨干河浦养护维持了大规模塘浦体系运转”的组织机制分析。",
        ),
        (
            "HCLM_05", "P47–P49;P84", "Phase II (Song–Republican Frame)",
            "将11世纪至1950年代九百年整体贴标为“去中心化圩长制阶段”，认为小农化与治理碎片化单向削弱了圩田韧性。",
            "Jiang (1981); Zheng (1987)", "downgrade_and_reframe",
            ["HSRC_01", "HSRC_02", "HSRC_10", "HSRC_13", "HSRC_14"],
            "过度二元化与线性叙事偏差：(1) 亲见《松江县水利志》(PDF pp. 29, 78–79)证明宋元明清民国历代朝廷与府县官府持续主导骨干干河疏浚（如元1293动工13万余人、明1404夏原吉浚范家浜、蟠龙塘宋至民国17次以上官督疏浚及清雍正三县会浚）；(2) 亲见《青浦县水利志》(PDF p.98)证实1626年知县主动令“分大圩为小圩，便于戽救”，证明小圩细分在人力戽水技术条件下具有明确的水力与组织适应性。",
            "重构第二阶段为“南宋至民国：细分小圩适配与官督民办分层共治期（宏干国家主导 + 微圩官督绅领业食佃力）”，摒弃“纯分权=衰败”的简单定性。",
        ),
        (
            "HCLM_06", "P50;P84", "Phase II (1430 Reform & Water-Land Split)",
            "称明代中期“1430年”中央废除圩长制，改设粮长管农业税赋、河长/溪长分管水系，导致“水土管理分离”背离IWRM。",
            "Lin (1986) [cited in P84]", "withdraw_and_replace",
            ["HSRC_11", "HSRC_13", "HSRC_01"],
            "史实错位：(1) 粮长制创设于明初洪武年间(1371)而非1430年；(2) 1430年(宣德五年)实为周忱巡抚江南推行平米法与济农仓，反而以官仓粮食赈贷结合塘长/圩长修圩，加强而非割裂了赋役与水利联系；(3) 塘长/圩长与粮长之分合及“役困”危机发生于明中后期(弘治—嘉靖—万历)，主因是商品化、地主城居与赋役不均（林金树1986《明代江南塘长论述》；滨岛敦俊1982）。",
            "撤回“1430年废圩长致水土分离”的错误叙述；改写为明代在赋役改革（宣德周忱、弘治姚文灏等）与地主城居背景下，基层治水由里甲/粮长兼办演化出专职塘长/圩长、并逐步确立“照田派夫”与“业食佃力”筹资劳役原则的制度调适。",
        ),
        (
            "HCLM_07", "P51", "Phase II (Indigenous Knowledge Citation)",
            "称基层管理促成“本土知识创新”（开渠外排、水车灌排），并引用Sun & Geng (1980)与Zhang & Wu (2012)。",
            "Sun & Geng (1980); Zhang & Wu (2012)", "retain_with_revision",
            ["HSRC_12", "HSRC_02", "HSRC_17"],
            "引文错位与性质未明：(1) Zhang & Wu (2012)是20世纪五六十年代吴江联圩省际纠纷研究，完全不能用来佐证明清本土治水知识；(2) Sun & Geng (1980)实为汪家伦整理的明代耿橘与清代孙峻农田水利古籍《筑圩图说及筑圩法》（《青浦县水利志》PDF p.97明载清嘉庆青浦布衣孙峻总结四十种圩头类型）。",
            "移出Zhang & Wu (2012)至第3期联圩跨界冲突部分；准确标注耿橘（明）/孙峻（清）《筑圩图说及筑圩法》为明清地方圩田技术与治理知识典籍，并辅以青浦1626年“分大圩为小圩便于戽救”与1858年乡董/地保/业食佃力一手志书记录。",
        ),
        (
            "HCLM_08", "P51;P54", "Phase II -> III Transition (1954 Flood)",
            "称“去中心化深化与责任反复细分”导致1954年太湖大水“80%圩区被毁”，证明分权治理无法维持韧性。",
            "Wang (2006)", "downgrade_and_reframe",
            ["HSRC_02", "HSRC_04", "HSRC_15", "HSRC_20"],
            "因果越界与分母未核：(1) 1954年系极端特大流域梅雨洪水，叠加战后失修、低标准分散小圩（如青浦建国初2195只圩头）与地形水位等多重因子，不可单归因于传统分权；(2) Wang (2006)“80%破圩”原页分母（按圩数抑或面积）待作者核实；但已亲见青浦1954年全县淹田25.3万亩(H00-01 p.25)及周市总结1954教训于1956年127→9联圩(H00-03 p.185)。",
            "将1954年特大洪水定位为暴露分散低标准小圩脆弱性并催化战后大规模联圩并圩的**关键历史冲击事件**（配青浦与周市已亲见一手数字），不再作为“分权治理必然失败”的因果证明。",
        ),
        (
            "HCLM_09", "P55–P58", "Phase III (Post-1954 Consolidation)",
            "1950年代起国家再集权并启动大规模联圩并圩，配套现代堤闸泵站以提高防洪与农业生产能力。",
            "Xie et al. (2022); Zhang & Wu (2012)", "retain_and_strengthen",
            ["HSRC_02", "HSRC_03", "HSRC_04", "HSRC_05", "HSRC_06", "HSRC_16", "HSRC_17"],
            "方向正确但原稿过于笼统，且忽略了“机电排灌技术逆转了1626年人工戽水对小圩的尺度约束”这一核心水力机制，以及省际联圩排水外溢冲突（张根福、吴月芽2012）与阶段性不均衡（青浦1985年136圩分属5档抗雨标准）。",
            "以青浦（2195→136圩，1955–1985）、周市（127→9联圩，1956）一手数据及张根福、高俊峰文献搭桥，自然导入Section 4四大高分辨率实证案例（江平、胜西、周市、桑田）。",
        ),
        (
            "HCLM_10", "P57;P59", "Phase III (35 Central Ministries Proxy)",
            "称1950年代中央设立“35个部门”导致涉水管理职责重叠与推诿扯皮。",
            "Ren (2015); Xu & Zhou (2014)", "withdraw_and_replace",
            ["HSRC_05", "HSRC_04"],
            "“35个中央部门”系宏观国家部委总数，并非太湖圩区实际涉水部门数，更无法度量基层推诿。",
            "删除“35个部门”伪指标；改用胜浦与周市已核实的一手乡镇水务机构沿革（1960s建站→1964县社双重领导→1980s水电/水农分合）及SP-09B跨案例实证，聚焦多层级混合协作与运行记录断层。",
        ),
        (
            "HCLM_11", "P60–P61", "Phase III (Post-1985 Urbanization)",
            "1985年后快速城市化与工业化缩减水面与耕地、增加洪涝与污染压力，并引用Pan et al. (2015)（耕地生产力）、Luo et al. (2011)、Zhang (2012)。",
            "Pan et al. (2015); Luo et al. (2011); Zhang (2012)", "retain_with_revision",
            ["HSRC_02", "HSRC_15", "HSRC_17"],
            "宏观转型趋势成立，但Pan et al. (2015)主旨为耕地生产力变化而非城市水文调蓄损失；青浦1985年136圩实测调蓄水面率仅均值7.4%且25.7%圩区低于4%(H00-01 p.99)提供了更直接的水力基线。",
            "保留城市化与多目标压力转型背景，补充青浦1985年水面率分布一手基线，核验或替换偏题的Pan et al. (2015)引文。",
        ),
        (
            "HCLM_12", "P65–P72;P85", "Phase IV (River Chief System Scope)",
            "称2007年太湖蓝藻事件催生河长制，有效缓解水污染、减少跨部门冲突，但公众参与不足。",
            "Wang et al. (2021); Ren (2015); Liu et al. (2020, 2024)", "downgrade_and_reframe",
            ["HSRC_18", "HSRC_23"],
            "时空与对象跨界：(1) 混同2007年无锡地方试点与2016年全国推行；(2) 引用的水质/信息公开二手研究并未直接检验圩区内部闸泵调度与冲突减少；(3) 忽视了当代圩区治理同时依赖市级导则(M05)、长期规划(M04)、镇村预案(C1_2022)、台风复盘协商(M10)与市场化运维合同(X03)。",
            "将河长制限定在二手文献所证实的河湖断面问责与水质议程范围，明确区隔2007试点与2016全国推行，并与SP-08B/09B当代圩区五组实现状态分层实证对照。",
        ),
        (
            "HCLM_13", "P38;P86", "Cross-Phase Evolutionary Thesis",
            "隐含“集权（第1期）→分权（第2期）→再集权（第3期）→混合协同（第4期）”的线性/钟摆式优劣演进叙事。",
            "Bao et al. (2019)", "downgrade_and_reframe",
            ["HSRC_01", "HSRC_02", "HSRC_13", "HSRC_14", "HSRC_18"],
            "线性或钟摆预设掩盖了每一历史阶段内部都存在的**多层级混合共治**（如第2期宏干官办+微圩业食佃力；第3期省市县财政+集体产权/投工+跨村管委会），且无法跨千年比较治理净绩效。",
            "以**“水力技术尺度 × 国家—地方责任耦合”的非单调演化框架**替代简单集权/分权钟摆论，强调不同时代在不同任务尺度上的混合重组与持续张力。",
        ),
        (
            "HCLM_14", "P22;P87", "Novelty vs Closest Prior Literature",
            "宣称既有研究缺乏历史治理与当代水管理的整合。",
            "None in P22", "withdraw_and_replace",
            ["HSRC_18", "HSRC_14"],
            "Nolf et al. (2021) 与 Wang, Pendlebury & Nolf (2023) 及王建革(2013)已开展太湖长时段水利景观与中欧三角洲对比研究，原稿泛化创新宣称难以通过同行评审。",
            "显式对话Nolf et al. (2021)、Wang et al. (2023)与王建革(2013)，将本文独特增量精准收束为“长时段制度画像 + 晚近事件/设施级WM–WG结构化实证 + 当代实现状态分层审计”。",
        ),
    ]
    rows = []
    for cid, para, phase, orig, cited, verdict, sids, diag, rev in specs:
        if verdict not in ALLOWED_CLAIM_VERDICTS:
            raise ValueError(f"{cid}: invalid verdict {verdict}")
        for s in sids:
            if s not in src_ids:
                raise ValueError(f"{cid}: unknown hsrc_id {s}")
        rows.append(
            {
                "hclaim_id": cid,
                "orig_1120_para": para,
                "historical_phase_ref": phase,
                "orig_1120_claim": orig,
                "orig_1120_citations": cited,
                "audit_verdict": verdict,
                "verified_hsrc_ids": sids,
                "audit_diagnosis": diag,
                "revised_sp10a_claim": rev,
            }
        )
    return rows


def build_historical_wm_wg_profiles(src_ids: set[str]) -> list[dict[str, Any]]:
    """Structured long-term WM-WG historical profiles across Prelude + 4 reconstructed non-linear phases."""
    specs = [
        (
            "HPROF_00", "Prelude: Pre-Institutional Reclamation & Early Military Tuntian",
            "c. 5th c. BCE – 7th c. CE (Warring States, Han, Eastern Wu)",
            "lower_granularity_historical_context",
            "局部湿地围垦、早期军屯农田开发与零星引排水",
            "零星分散垦殖区与局部军屯农区；人工挖掘沟渠与低矮土堤",
            "民间零星开发与局部政权军屯（如3世纪东吴军屯）并存，尚未形成全流域连片塘浦圩田网",
            "军屯由政权调配兵力与屯粮；民间垦殖由宗族与定居农户自发投入",
            "东吴军屯由军事行政体系直管；一般民间垦殖缺乏持续性全流域水利专管机构",
            "无证据支持全流域系统协同；属太湖平原早期开发前史而非制度化圩区治理阶段",
            "不构成可比定量序列（撤回原稿8th c. BC–10th c. AD连续屯田跨度）",
            ["HSRC_07", "HSRC_08", "HSRC_15"],
            "确立太湖低洼湿地长期人为改造的前史起点，并纠正原稿把东吴军屯与吴越塘浦混为一谈的断代错误。",
            "严禁与10世纪吴越塘浦圩田合并为连续千年的“屯田集权体制”，严禁推论高防洪绩效。",
        ),
        (
            "HPROF_01", "Phase I: State-Organized Trunk-Canal & Large-Polder Formation (塘浦圩田与撩浅军体制)",
            "c. 8th – 11th c. CE (Late Tang, Wuyue Kingdom 902/907–978/979, Northern Song)",
            "lower_granularity_analytical_evidence",
            "干流泄洪入江海（吴淞江等）、棋盘式纵浦横塘开浚、口门堰闸挡潮蓄泄与大型圩田保农",
            "宏观流域干河骨架 + 大型塘浦圩田网格；依赖重力潮汐启闭堰闸与人工大规模清淤",
            "政权主导规划与常备工程队伍维护：吴越国设都水营田使统辖数千人“撩浅军”常年清淤修堤；北宋熙宁二年(1069)颁《农田水利约束》并设农田水利官员推动大规模修治",
            "国家财政/赋税支撑常备撩浅军（吴越）；北宋辅以官方募夫、官贷水利钱谷与民间按户出夫",
            "中央/区域政权专职水利官署（都水营田使、转运司、庸田司）统摄干支河浦与大圩堤闸",
            "以行政命令与常备工程兵制实现干河—塘浦—堰闸的跨县域协同；但北宋后期已出现官民围湖占水矛盾（如1119围裹华亭泖）",
            "吴越常设撩浅军“数千人”(H00-04 p.29) / 文献载七八千人(郑肇经1987)；单圩规模二手研究估约800–1000 ha（非全流域实测均数）；撤回“86年4水1旱”绩效主张",
            ["HSRC_01", "HSRC_02", "HSRC_07", "HSRC_09"],
            "展示太湖历史上首次通过专职机构与常备队伍实现“干河—大圩”宏观耦合，为理解后世宏观干河治理传统奠定对照基准。",
            "严禁以古籍灾次推断“集权治理灾害率更低或产出更高”；严禁忽视北宋后期围湖造田引发的内部张力。",
        ),
        (
            "HPROF_02", "Phase II: Subdivided Small-Polder Adaptation & Layered State–Local Co-Governance (细分小圩与官督民办分层共治)",
            "c. 12th c. – 1949 (Southern Song, Yuan, Ming, Qing, Republican)",
            "lower_granularity_analytical_evidence",
            "双重分化任务：(1) 骨干干河与入海尾闾周期性大浚（防洪通航）；(2) 细分小圩岁修培岸与人工/畜力车水排灌（防涝抗旱）",
            "两级空间分化：宏观干河（吴淞江、黄浦江、蟠龙塘、通波塘）仍属跨县/流域尺度；微观圩田随人工戽救技术与小农产权细分为浜泾小圩/鱼鳞圩（如1626青浦主动分大圩为小圩便于戽救）",
            "分层组织：(1) 干河由朝廷特派重臣（夏原吉1404、周忱1430、海瑞1569）、庸田司(1175/1326)或府县会浚（如1723–25三县会浚蟠龙塘）组织；(2) 微圩由知县谕饬乡董/塘长/圩长/地保督率佃农分段修筑",
            "骨干工程由官府拨款、征夫、以工代赈（如周忱济农仓、民国1932–33征工/工赈）；微圩岁修在明中后期逐步确立“照田派夫”与“业食佃力”（业主出米/资、佃户出力，1626与1858青浦志书实证）",
            "绝非纯去中心化，而是“官督绅领、业资佃力”的复合权责：官府保留派役法权与跨县干河主责，基层塘长/圩长/乡董与农书技术知识（耿橘、孙峻）承担微圩日常维护",
            "干河靠跨县官府会浚协调；微圩靠乡规、租佃分担与官府督责协调，但长期受地主城居优免、役困、战乱失修及通航/围垦冲突制约，民国末期形成高度分散的低标准小圩格局",
            "元1293松江修桥闸坝96处动工>13万人(H00-04 p.29)；蟠龙塘宋至民国官督疏浚17+次(H00-04 pp.78–79)；青浦1624–1949平均每5年余一大水，1932修甲种圩岸60,385 m³、1933修54,022 m耗资>1,700元、1947劳动服役修堤142.3 km/37,757工日/50,271 m³，建国初存分散圩头2,195个(H00-01 pp.97–98)",
            ["HSRC_01", "HSRC_02", "HSRC_11", "HSRC_12", "HSRC_13", "HSRC_14"],
            "纠正“纯分权必然失灵”误读，揭示“技术约束（人力戽救）× 尺度分化（干河官办/微圩共治）× 筹资机制（业食佃力）”如何塑造了1950年代联圩并圩前的物理与社会基线（青浦2195圩头、周市127小圩）。",
            "严禁将1954年极端洪涝单因归咎于明清分权；严禁断言1430年明廷废圩长致水土分离；严禁跨朝代比较防洪净绩效。",
        ),
        (
            "HPROF_03", "Phase III: Mechanized Joint-Polder Consolidation & Multi-Tier Hybrid Mobilization (联圩并圩、机电化与多层级混合治理 — 核心高分辨率实证锚点)",
            "1950s – 2000 (Post-1954 Consolidation, Collective Mechanization & Late-20th-Century Transition)",
            "high_resolution_primary_archival_core",
            "联圩并圩缩短堤线、建闸挡洪、机电抽排治涝降渍与农业灌溉（1980s后叠加乡镇企业防护与早期城市化排水压力）",
            "技术逆转尺度：电力排灌泵站突破人力戽救上限，使跨村/跨界大型联圩（数千至上万亩）成为主导水力单元，但内部呈现“排涝按联圩、灌溉按单站”的双尺度分化与行政—水力边界错位",
            "多层级混合交付：县/市水利局规划标准与骨干大控制工程（如青松大控制）+ 乡镇专管机构（胜浦机水站、周市水利站）+ 局部项目动员或跨村管委会（江平2000六村管委会）",
            "多源建设筹资闭环但跨案例分化显著：胜西1976北部5000亩四源筹资35.66万元（县31.4%/社队22.3%/生产队32.3%/社员14.0%+21.4万工日）vs 江平2000主体744.6万元（市50%/县30%/镇20%，青昆堤>80万单列）；周市1989–1999双尺度名义作业成本核算",
            "1999同口径含排站产权呈现显著跨案例分化（周市14国/1集 vs 胜西1国/4集）；镇级机构与规章（外三沟岁修、五定奖赔制）属上位覆盖，但单站/集体站实际调度与建后分账日志系统性缺失（证据停止线）",
            "江平个案呈现灾后镇—县联合规划与建后六村管委会共现；省市边界联圩则伴随跨省排水外溢纠纷与省际协商（张根福、吴月芽2012）；桑田1960s反例证明多层级投入不必然带来成效",
            "青浦1954淹田25.3万亩→1956练塘261小圩(52310亩)并2片→1960s建闸97座/电灌站335座→1985建成136圩(37.4万亩, 堤806.2km, 均值水面率7.4%, 5档抗雨能力)(H00-01 pp.25,98–99)；周市1956 127→9联圩(H00-03 p.185)；三大核心案例189条结构化观测（SP-08B/09B）",
            ["HSRC_02", "HSRC_03", "HSRC_04", "HSRC_05", "HSRC_06", "HSRC_16", "HSRC_17"],
            "本文核心实证层（Section 4）：以高分辨率地方志档案验证“联圩扩尺并非单一集权化，而是多层级混合配置、产权分化与运行证据断层并存”，直接检验并校正长时段宏大叙事。",
            "严禁将胜西1976与江平2000的筹资差异解读为单一地区纵向历史转变；严禁以产权推断调度权或以设计标准替代实测水文绩效。",
        ),
        (
            "HPROF_04", "Phase IV: Urbanized Multi-Objective & Realization-Layered Governance (城市化多目标治理与实现状态分层 — 当代独立对照)",
            "2000s – Present (2007/2016 River Chief System & 2022–2028 Polder Governance Instruments)",
            "contemporary_independent_contrast_by_realization_status",
            "从单一农业防洪排涝扩展为“防洪除涝 + 流域片区统一调度 + 生态活水畅流 + 城市水环境养护 + 数字化管控”耦合多目标",
            "嵌套多尺度治理：流域/河长制断面 + 水利控制片 + 分级城市圩区（一/二/三级圩）+ 打包运维标段；上海304现状圩仅137个(45.1%)与规划边界一致，显示物理—规划空间仍高度异步",
            "多元并存机制：河长制河道问责（外部文献）与圩区专项制度并行——包括市级技术导则(M05)、中长期规划(M04)、镇级应急预案(C1_2022)、灾后多方座谈(M10)及政府购买市场化专业运维(X03)",
            "公共财政主导的市/区规划投入与市场化购买服务合同（如苏州工业园区2027–2028 B标1381.87万元打包33处防洪与水环境设施）",
            "文本与合同层高度精细化：M05区分“宜”（一圩一方案/开闸活水）与“应”（服从水利片统一调度）且排除三级圩；C1_2022区分村书记首长指挥制与双人责任表；X03明确管养分离受托方，但履约与执行日志普遍缺失",
            "吴江2025台风复盘座谈(M10)证实极端事件可触发区局—区镇—村社—专家跨层级反馈议程；但规范/规划/合同与实际多目标权衡执行之间仍存在显著实现状态断层",
            "上海2022报告304现状圩(青松片155)，137/304(45.1%)现状与规划边界一致(M05)；苏州园区5圩17.2 km²/37座闸泵站、B标33处1381.87万元(X03)；独立实测水文/水质绩效为0条(SP-09B)",
            ["HSRC_18", "HSRC_23"],
            "作为独立当代机制对照（Section 4.4 & Discussion），揭示多目标扩展下“制度精细化”与“执行可核验性”的持续张力，为IWRM与条件性荷兰对照提供实证落点。",
            "严禁将当代城市圩区与历史农业联圩强行拼接为同界连续谱系；严禁将规范/规划/未生效合同或单次座谈会解读为已验证的高绩效治理。",
        ),
    ]
    rows = []
    for (
        pid, name, span, gran, tasks, scale_tech, eng_org, res_mob, resp_cfg, coord, quant, sids, link_note, forbid
    ) in specs:
        for s in sids:
            if s not in src_ids:
                raise ValueError(f"{pid}: unknown hsrc_id {s}")
        rows.append(
            {
                "profile_id": pid,
                "phase_label": name,
                "time_span": span,
                "evidence_granularity_tier": gran,
                "management_tasks": tasks,
                "hydraulic_scale_and_tech": scale_tech,
                "engineering_organization": eng_org,
                "resource_mobilization": res_mob,
                "responsibility_configuration": resp_cfg,
                "coordination_mechanisms": coord,
                "quantitative_anchors_raw": quant,
                "verified_hsrc_ids": sids,
                "linkage_to_core_and_contemporary": link_note,
                "forbidden_inferences": forbid,
            }
        )
    return rows


def build_historical_quantitative_records(src_ids: set[str]) -> list[dict[str, Any]]:
    """Extract verifiable historical quantitative anchors preserving raw units, periods, and scopes."""
    specs = [
        (
            "HQ_01", "HPROF_01", "902–979年（吴越国时期）", "华亭县/两浙太湖下游",
            "常备治水队伍规模", "数千人（文献亦载七八千人）", "persons (approximate)",
            "HSRC_01", "primary_source_inspected",
            "《松江县水利志》PDF p.29记吴越国常设“数千人的撩浅军”，郑肇经(1987)引古籍记七八千人；保留约数不伪精确。",
        ),
        (
            "HQ_02", "HPROF_02", "1293年（元至元三十年）", "松江府湖泖河港",
            "官方整修桥梁闸坝与征工规模", "96处；动用工匠13万余人", "structures / persons",
            "HSRC_01", "primary_source_inspected",
            "《松江县水利志》PDF p.29记元代大规模骨干水工动员，证伪第2期“无国家大工程动员”的简化假设。",
        ),
        (
            "HQ_03", "HPROF_02", "1038–1946年（北宋至民国）", "松江县蟠龙塘（干河）",
            "骨干干河官督疏浚频次", "17+次（含1723–25华亭、娄、上海三县会浚）", "recorded_dredging_events",
            "HSRC_01", "primary_source_inspected",
            "《松江县水利志》PDF pp.78–79逐朝列举，直接证实宋元明清民国骨干干河维持官府与跨县协同疏浚。",
        ),
        (
            "HQ_04", "HPROF_02", "1624–1949年（325年）", "青浦县低洼地区",
            "志载较严重水灾频率", "平均每5年多出现1次", "years_per_event (gazetteer_summary)",
            "HSRC_02", "primary_source_inspected",
            "《青浦县水利志》(1986) PDF p.97记事摘要，反映低洼圩区长期暴露于水患，不可直接换算现代水文重现期。",
        ),
        (
            "HQ_05", "HPROF_02", "1932–1933年（民国廿一—廿二年）", "青浦县甲种圩岸",
            "民国官督修圩土方与经费", "1932年60,385 m³(工赈3,185+征工57,200)；1933年7条长54,022 m、土方45,048.3 m³、耗资>1,700元", "m3 / m / yuan (nominal_republican)",
            "HSRC_02", "primary_source_inspected",
            "《青浦县水利志》(1986) PDF p.98详载，体现民国时期局部征工与工赈修圩的有限规模。",
        ),
        (
            "HQ_06", "HPROF_02", "1947年春（民国三十六年）", "青浦县7个片区（唐安、泰南、崧圣等）",
            "民国劳动服役修圩规模", "堤长142.3 km、平均加高0.26 m、用工37,757工日、土方50,271 m³", "km / person_days / m3",
            "HSRC_02", "primary_source_inspected",
            "《青浦县水利志》(1986) PDF p.98原载，提供1949年前夕人力修圩强度的珍贵量化参照。",
        ),
        (
            "HQ_07", "HPROF_02", "1949–1950年代初（建国初）", "青浦全县",
            "联圩前分散小圩（圩头）总数", "2,195个（小则几十亩，大则几百亩）", "polders",
            "HSRC_02", "primary_source_inspected",
            "《青浦县水利志》(1986) PDF p.98原载，构成青浦县域联圩并圩的精确历史基线。",
        ),
        (
            "HQ_08", "HPROF_03", "1954年（特大洪水）", "青浦全县",
            "1954年全县农田淹没面积", "25.3万亩（对比1980年同相近潮位影响3.55万亩）", "10k_mu",
            "HSRC_02", "primary_source_inspected",
            "《青浦县水利志》(1986) PDF p.25原载；系已亲见原页的1954县域灾情实据（不可直接等同全太湖流域比例）。",
        ),
        (
            "HQ_09", "HPROF_03", "1955–1956年", "青浦练塘泖河地区",
            "早期联圩建闸试点合并规模", "261只小圩（52,310亩）联并建单闸6座分为东西两大片", "polders / mu / sluices",
            "HSRC_02", "primary_source_inspected",
            "《青浦县水利志》(1986) PDF p.98原载，展现1954灾后由分散小圩转向联圩建闸控水的起点。",
        ),
        (
            "HQ_10", "HPROF_03", "1956年", "昆山周市全镇",
            "镇域联圩并圩合并规模", "127个小圩合并成9大联圩", "polders",
            "HSRC_04", "primary_source_inspected",
            "《周市镇志》PDF p.185原载，直接衔接核心实证案例更楼联圩与庙泾联圩。",
        ),
        (
            "HQ_11", "HPROF_03", "1960年代", "青浦全县低洼区",
            "跨行政区界小包围圩区建闸与电灌站", "建3.5–4 m孔径水闸97座、电灌站335座", "sluices / pumping_stations",
            "HSRC_02", "primary_source_inspected",
            "《青浦县水利志》(1986) PDF p.98原载，明确记载“跨越行政区界，按自然条件考虑建设小包围圩区”与机电排灌普及。",
        ),
        (
            "HQ_12", "HPROF_03", "至1985年底", "青浦全县",
            "县域联圩并圩阶段性总量、标准分层与水面率", "136只圩区、控制耕地37.4万亩、堤长806.2 km、平均调蓄水面率7.4%（≥200mm 43只/176–199mm 26只/147–175mm 30只/120–146mm 25只/<120mm 12只；25.7%圩区水面率≤4%）", "polders / 10k_mu / km / percent",
            "HSRC_02", "primary_source_inspected",
            "《青浦县水利志》(1986) PDF p.99原载；以县域统计证明联圩达标具有长期不均衡性（仍有12只<120mm与2.9万亩抱娘圩未治），为1999–2000江平达标建设提供县域背景。",
        ),
        (
            "HQ_13", "HPROF_03", "2004年研究口径", "太湖苏浙沪省市边界圩区",
            "边界圩区适宜工程规模与排涝模数建议", "理想规模400–533 hm²（约6000–8000亩）；建议排涝模数0.83 m³/(s·km²)", "ha / m3_per_s_km2",
            "HSRC_16", "verified_secondary_scholarship",
            "高俊峰、陆铭峰(2004)《湖泊科学》16(3): 203–208已核摘要；另该文边界七县市12800→2600合并表列为HSRC_20待作者亲见核页。",
        ),
        (
            "HQ_14", "HPROF_04", "2022年度统计断面（2023导则引）", "上海市全市（含青松片）",
            "当代现状圩区总数与规划边界一致率", "全市304个现状圩（青松片155个），其中137个(45.1%)现状边界与规划一致，167个(54.9%)尚未按规划建设到位", "polders / percent",
            "HSRC_23", "primary_source_inspected",
            "引自本地已归档M05《上海市圩区治理导则（试行）》(2023)条文说明表1（PDF p.28），构成当代系统尺度宏观锚点（注意与M04现状302个保留断面差ISS_011）。",
        ),
    ]
    rows = []
    for qid, pid, period, spatial, metric, val_raw, unit, sid, vstatus, note in specs:
        if sid not in src_ids:
            raise ValueError(f"{qid}: unknown hsrc_id {sid}")
        rows.append(
            {
                "hquant_id": qid,
                "profile_id": pid,
                "period_raw": period,
                "spatial_scope": spatial,
                "metric_label": metric,
                "value_raw": val_raw,
                "unit_raw": unit,
                "hsrc_id": sid,
                "verification_status": vstatus,
                "epistemic_note": note,
            }
        )
    return rows


def build_historical_claim_changelog(claims_v2: list[dict[str, Any]]) -> list[dict[str, Any]]:
    rows = []
    for c in claims_v2:
        rows.append(
            {
                "change_id": f"HCHG_{c['hclaim_id'].split('_')[1]}",
                "hclaim_id": c["hclaim_id"],
                "orig_1120_para": c["orig_1120_para"],
                "change_action": c["audit_verdict"],
                "before_1120_claim": c["orig_1120_claim"],
                "after_sp10a_claim": c["revised_sp10a_claim"],
                "reason_and_evidence": c["audit_diagnosis"],
                "verified_hsrc_ids": c["verified_hsrc_ids"],
            }
        )
    return rows


def main() -> None:
    OUT_SP10A.mkdir(parents=True, exist_ok=True)
    catalog = build_historical_source_catalog()
    src_ids = {r["hsrc_id"] for r in catalog}

    claims_v2 = build_historical_claims_audit_v2(src_ids)
    profiles = build_historical_wm_wg_profiles(src_ids)
    quant = build_historical_quantitative_records(src_ids)
    changelog = build_historical_claim_changelog(claims_v2)

    run_sp08b.write_csv(OUT_SP10A / "historical_source_catalog.csv", list(catalog[0].keys()), catalog)
    run_sp08b.write_csv(OUT_SP10A / "historical_claims_audit_v2.csv", list(claims_v2[0].keys()), claims_v2)
    run_sp08b.write_csv(OUT_SP10A / "historical_wm_wg_profiles.csv", list(profiles[0].keys()), profiles)
    run_sp08b.write_csv(OUT_SP10A / "historical_quantitative_records.csv", list(quant[0].keys()), quant)
    run_sp08b.write_csv(OUT_SP10A / "historical_claim_changelog.csv", list(changelog[0].keys()), changelog)

    summary = {
        "sources_total": len(catalog),
        "sources_by_status": dict(Counter(r["verification_status"] for r in catalog)),
        "claims_audit_v2_total": len(claims_v2),
        "claims_by_verdict": dict(Counter(r["audit_verdict"] for r in claims_v2)),
        "profiles_total": len(profiles),
        "quantitative_records_total": len(quant),
        "quantitative_by_status": dict(Counter(r["verification_status"] for r in quant)),
        "changelog_total": len(changelog),
    }
    (OUT_SP10A / "sp10a_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
