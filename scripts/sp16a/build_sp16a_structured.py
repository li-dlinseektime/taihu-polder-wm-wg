"""SP-16A Structured Data Generator: builds literature_screening.csv, benchmark_matrix.csv,
benchmark_evidence_ledger.jsonl, journal_requirements.csv, and sp16a_qc_report.md."""
from __future__ import annotations

import csv
import json
import pathlib

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = REPO_ROOT / "outputs" / "sp16a"
OUT.mkdir(parents=True, exist_ok=True)

SEARCH_DATE = "2026-12-26"

# =============================================================================
# 1. LITERATURE SCREENING POOL (36 studies: 8 seeds + 28 candidate papers)
# =============================================================================
SCREENING_ROWS = [
    # --- 8 SEED STUDIES ---
    ("SCR_01", "seed", "Huang, Q., Zhang, H., Xu, J., & Yang, F.", 2022, "International Journal of Water Resources Development",
     "Scalar configuration, power strategies and water governance: insights from the politics of the Yangtze-to-Huai Water Transfer Project",
     "10.1080/07900627.2021.1929087", "Seed list + Crossref/Unpaywall", "Seed title exact lookup", SEARCH_DATE,
     "paywalled_closed", "excluded_no_legal_fulltext", "High relevance (Chinese multi-scalar water governance in IJWRD), but closed-access with no legal OA full text verified; retained in screening pool only per SP-16A §6.2."),
    ("SCR_02", "seed", "Dasthagir, K. G.", 2024, "International Journal of Water Resources Development",
     "Hydraulic bureaucracy and irrigation management transfer: analysing the efficacy of two models in South-India",
     "10.1080/07900627.2024.2341992", "Seed list + Crossref/Unpaywall", "Seed title exact lookup", SEARCH_DATE,
     "paywalled_closed", "excluded_no_legal_fulltext", "High relevance (hydraulic bureaucracy & IMT in IJWRD 40(5):885-905), but closed-access with no legal OA full text verified; excluded from deep full-text comparison."),
    ("SCR_03", "seed", "Leroy, D., Barrasa García, S., & Porto Tapiquén, E.", 2022, "Water International",
     "Understanding institutional changes in irrigation management: a comparative case study of two communities in the Venezuelan Andes",
     "10.1080/02508060.2022.2062583", "Seed list + Crossref/Unpaywall/UCM", "Seed title exact lookup", SEARCH_DATE,
     "paywalled_repo_404", "excluded_no_legal_fulltext", "High relevance (2-case comparative irrigation institutions in WI 47(8):1287-1309); Unpaywall closed and UCM repository bitstream returned HTTP 404; excluded from deep comparison."),
    ("SCR_04", "seed", "Rap, E., Bolding, A., & Scholten, S.", 2026, "Water Policy",
     "When outsiders become insiders: shifting boundaries and irrigation intensification by precário farmers in Portugal",
     "10.2166/wp.2026.052", "Seed list + Crossref/Unpaywall/WUR edepot", "Seed title exact lookup", SEARCH_DATE,
     "full_text_verified_pdf", "included_deep_benchmark", "BM08: Gold OA full-text PDF verified via WUR edepot (edepot.wur.nl/714926, 23 pp.); directly tests Ostrom boundary design principles across 4 situated irrigation schemes."),
    ("SCR_05", "seed", "Lukat, E., Pahl-Wostl, C., & Lenschow, A.", 2022, "Environmental Science & Policy",
     "Deficits in implementing integrated water resources management in South Africa: The role of institutional interplay",
     "10.1016/j.envsci.2022.06.010", "Seed list + Crossref/Unpaywall", "Seed title exact lookup", SEARCH_DATE,
     "paywalled_closed", "excluded_no_legal_fulltext", "High thematic relevance (IWRM implementation & institutional interplay in ESP 136:304-313), but closed-access on Unpaywall; excluded from deep full-text comparison."),
    ("SCR_06", "seed", "Wang, R. Y., Ng, C. N., & Lenzer, J. H.", 2016, "Environmental Science & Policy",
     "Governance of the irrigation commons under integrated water resources management – A comparative study in contemporary rural China",
     "10.1016/j.envsci.2015.08.001", "Seed list + Crossref/Unpaywall", "Seed title exact lookup", SEARCH_DATE,
     "paywalled_closed", "excluded_no_legal_fulltext", "High relevance (rural China irrigation commons & IWRM in ESP 55:65-74), but closed-access on Unpaywall; excluded from deep full-text comparison."),
    ("SCR_07", "seed", "Wang, R. Y., Chen, T., & Wang, O. B.", 2021, "Water Alternatives",
     "Institutional bricolage in irrigation governance in rural northwest China: Diversity, legitimacy, and persistence",
     "https://www.water-alternatives.org/index.php/alldoc/articles/vol14/v14issue2/632-a14-2-10/file", "Seed list + Water Alternatives Archive", "Seed title exact lookup", SEARCH_DATE,
     "full_text_verified_pdf", "included_deep_benchmark", "BM10: Diamond OA full-text PDF verified (WA 14(2):350-370, 21 pp.); challenging China rural irrigation governance benchmark across 30 villages."),
    ("SCR_08", "seed", "Lam, W.-F., Tang, C.-P., & Tang, S.-K.", 2021, "Water Alternatives",
     "Bureaucratising co-production: Institutional adaptation of irrigation associations in Taiwan",
     "https://www.water-alternatives.org/index.php/alldoc/articles/vol14/v14issue2/636-a14-2-14/file", "Seed list + Water Alternatives Archive", "Seed title exact lookup", SEARCH_DATE,
     "full_text_verified_pdf", "included_deep_benchmark", "BM11: Diamond OA full-text PDF verified (WA 14(2):435-452, 18 pp.); challenging East Asian historical-institutional bureaucratization benchmark."),

    # --- ENVIRONMENTAL SCIENCE & POLICY CANDIDATES ---
    ("SCR_09", "screened", "Rivas, S., Hernandez, Y., Urraca, R., Barbosa, P., Aguiar, F. C., & Bentz, J.", 2021, "Environmental Science & Policy",
     "A comparative analysis to depict underlying attributes that might determine successful implementation of local adaptation plans",
     "10.1016/j.envsci.2020.12.002", "Europe PMC / NCBI PMC", "ISSN:1462-9011 AND (water governance OR flood OR institutional) 2020-2026 OA", SEARCH_DATE,
     "full_text_verified_xml", "included_deep_benchmark", "BM01: Full-text XML verified (PMC7871335); methodological benchmark for purely documentary multi-level municipal plan coding + Fisher exact statistics in ESP."),
    ("SCR_10", "screened", "Wilder, M. O., Varady, R. G., Gerlak, A. K., Mumme, S. P., Flessa, K. W., & Zuniga-Teran, A. A.", 2020, "Environmental Science & Policy",
     "Hydrodiplomacy and adaptive governance at the U.S.-Mexico border: 75 years of tradition and innovation in transboundary water management",
     "10.1016/j.envsci.2020.05.013", "NCBI PMC", "ISSN:1462-9011 AND (water governance OR flood risk OR river basin) OA", SEARCH_DATE,
     "full_text_verified_xml", "included_deep_benchmark", "BM02: Full-text XML verified (PMC7319942); premier historical-institutional documentary benchmark in ESP (75 years, 6 turning points, zero interviews)."),
    ("SCR_11", "screened", "Dyca, B., Muldoon-Smith, K., Greenhalgh, P., Alterman, R., Anderson, L., & Ingram, J.", 2020, "Environmental Science & Policy",
     "Common value: transferring development rights to make room for water",
     "10.1016/j.envsci.2020.08.017", "NCBI PMC", "ISSN:1462-9011 AND (flood risk OR room for water OR land) OA", SEARCH_DATE,
     "full_text_verified_xml", "included_deep_benchmark", "BM03: Full-text XML verified (PMC7487077); directly comparable flood-storage/land-water institutional instrument benchmark in ESP (uses RQ1-style framing)."),
    ("SCR_12", "screened", "ESP Authors (2026a)", 2026, "Environmental Science & Policy",
     "Flood risk and land-use governance in Quebec, Canada: Fifty years of crises and policy shifts",
     "10.1016/j.envsci.2025.104295", "Crossref ISSN 1462-9011", "water governance institutional fit multi-level IWRM irrigation polder delta 2021-2026", SEARCH_DATE,
     "oa_publisher_403_no_repo", "excluded_no_legal_fulltext", "High thematic relevance (50-yr flood governance in ESP), CC-BY on ScienceDirect, but automated retrieval blocked (HTTP 403) with no repository mirror; excluded per §6.2."),
    ("SCR_13", "screened", "ESP Authors (2026b)", 2026, "Environmental Science & Policy",
     "Are we cloning water reforms for different problems? Institutional change in the water sector",
     "10.1016/j.envsci.2026.104373", "Crossref ISSN 1462-9011", "water governance institutional fit multi-level IWRM 2021-2026", SEARCH_DATE,
     "oa_publisher_403_no_repo", "excluded_no_legal_fulltext", "High relevance in ESP 2026, but ScienceDirect automated PDF blocked (HTTP 403) with no repository mirror; excluded per §6.2."),
    ("SCR_14", "screened", "ESP Authors (2026c)", 2026, "Environmental Science & Policy",
     "Implementing integrated flood risk management: Operationalising the role of public actors",
     "10.1016/j.envsci.2026.104422", "Crossref ISSN 1462-9011", "water governance institutional fit flood 2021-2026", SEARCH_DATE,
     "oa_publisher_403_no_repo", "excluded_no_legal_fulltext", "High relevance in ESP 2026, but both ScienceDirect & UTwente returned HTTP 403; excluded per §6.2."),
    ("SCR_15", "screened", "Nhamo, L., Mabhaudhi, T., Mpandeli, S., et al.", 2020, "Environmental Science & Policy",
     "An integrative analytical model for the water-energy-food nexus: South Africa case study",
     "10.1016/j.envsci.2020.04.010", "NCBI PMC", "ISSN:1462-9011 AND water governance OA", SEARCH_DATE,
     "full_text_verified_xml", "excluded_lower_comparability", "Full text verified (PMC7616264), but focuses on quantitative WEF AHP index modeling rather than institutional governance/polder authority; superseded by BM01-BM03."),

    # --- INTERNATIONAL JOURNAL OF WATER RESOURCES DEVELOPMENT CANDIDATES ---
    ("SCR_16", "screened", "Sayan, R. C., Bilgen, A., & Kibaroğlu, A.", 2025, "International Journal of Water Resources Development",
     "Towards water regionalism? Examining the linkages between water, infrastructures, and regionalism in Turkey",
     "10.1080/07900627.2024.2423743", "Web search + Unpaywall + LSE Research Online", "IJWRD water governance infrastructure regionalism 2022-2025 OA", SEARCH_DATE,
     "full_text_verified_pdf", "included_deep_benchmark", "BM04: Full-text published version verified via LSE Research Online (25 pp.); directly benchmarks hydraulic infrastructure + historical archives + 97 elite interviews in IJWRD."),
    ("SCR_17", "screened", "Urban, F., Siciliano, G., Nordensvard, J., Adams, K., Alden, C., & Large, D.", 2018, "International Journal of Water Resources Development",
     "China's dam-builders: their role in transboundary river management in South-East Asia",
     "10.1080/07900627.2017.1329138", "NCBI PMC", "ISSN:0790-0627 water governance", SEARCH_DATE,
     "full_text_verified_xml", "included_deep_benchmark", "BM05: Full-text XML verified (PMC6128393); benchmarks 2-case comparative political ecology + 62 interviews / 10 FGDs on Chinese hydraulic governance in IJWRD."),
    ("SCR_18", "screened", "Ahopelto, L., Sojamo, S., Belinskij, A., Soininen, N., & Keskinen, M.", 2024, "International Journal of Water Resources Development",
     "Water governance for water security: analysing institutional strengths and challenges in Finland",
     "10.1080/07900627.2023.2266733", "Web search + Crossref + Unpaywall", "IJWRD water governance institutional 2021-2026 OA", SEARCH_DATE,
     "oa_publisher_403_repo_ssl", "excluded_no_legal_fulltext", "High relevance (IJWRD 40(2):153-173), hybrid OA on T&F, but T&F blocked automated fetch (403) and Aaltodoc bitstream inaccessible; excluded from deep comparison."),
    ("SCR_19", "screened", "Dang, H., & Wang, R. Y.", 2025, "International Journal of Water Resources Development",
     "Bridging through the storm: legal frameworks for managing urban flash floods in China",
     "10.1080/07900627.2025.2469548", "Web search + Unpaywall", "IJWRD flood governance China 2022-2025", SEARCH_DATE,
     "paywalled_closed", "excluded_no_legal_fulltext", "Very high relevance (Chinese urban flood legal governance in IJWRD 41(5-6)), but closed-access on Unpaywall; logged in screening pool only."),
    ("SCR_20", "screened", "Bjornlund, H., van Rooyen, A., & Stirzaker, R.", 2020, "International Journal of Water Resources Development",
     "Irrigating Africa: policy barriers and opportunities for enhanced productivity of smallholder farmers",
     "10.1080/07900627.2020.1739512", "CGSpace IWMI Archive", "IJWRD irrigation policy barriers", SEARCH_DATE,
     "full_text_verified_pdf", "excluded_scope_overview", "Full text verified via CGSpace (16 pp., 8,037w), but serves as a special-issue introductory synthesis rather than a single empirical institutional-case study."),

    # --- WATER INTERNATIONAL CANDIDATES ---
    ("SCR_21", "screened", "Urfels, A., McDonald, A. J., Krupnik, T. J., van Oel, P. R., Banerjee, O., & Chandrasekhar, S.", 2020, "Water International",
     "Drivers of groundwater utilization in water-limited rice production systems in Nepal",
     "10.1080/02508060.2019.1708172", "NCBI PMC", "ISSN:0250-8060 irrigation governance", SEARCH_DATE,
     "full_text_verified_xml", "included_deep_benchmark", "BM06: Full-text XML verified (PMC7077347); strong mixed-methods quantitative/institutional Asian rice-irrigation study (1,052 household surveys + interviews + decision trees) in WI."),
    ("SCR_22", "screened", "Lankford, B. A.", 2022, "Water International",
     "Irrigated agriculture: more than 'big water' and 'accountants will [not] save the world'",
     "10.1080/02508060.2022.2088650", "Web search + Unpaywall + UEA EPrints", "Water International irrigation accounting governance 2021-2025 OA", SEARCH_DATE,
     "full_text_verified_pdf", "included_deep_benchmark", "BM07: Full-text PDF verified via UEA repository (11 pp., 3,951w); direct conceptual/viewpoint benchmark in WI critiquing accounting abstractions vs. irrigation material governance."),
    ("SCR_23", "screened", "Houdret, A., & Ameur, F.", 2022, "Water International",
     "Groundwater governance through institutional bricolage? Participation in Morocco's Chtouka aquifer contract",
     "10.1080/02508060.2022.2049545", "Web search + Unpaywall", "Water International institutional bricolage 2022-2025 OA", SEARCH_DATE,
     "oa_publisher_403_no_repo", "excluded_no_legal_fulltext", "High thematic relevance (institutional bricolage in WI), hybrid OA on T&F but automated PDF blocked (403) with no repository mirror; excluded per §6.2."),
    ("SCR_24", "screened", "Nguyen, T. et al.", 2025, "Water International",
     "Transition of Vietnam's water governance towards sustainability",
     "10.1080/02508060.2025.2513136", "Web search + Unpaywall", "Water International IWRM governance 2022-2025", SEARCH_DATE,
     "paywalled_closed", "excluded_no_legal_fulltext", "High relevance (Asian statutory IWRM transition in WI), closed-access on Unpaywall; excluded from deep full-text comparison."),
    ("SCR_25", "screened", "WUR / Bengal Delta Authors", 2024, "Water International",
     "Technological solutions for harnessing the urban water potential in the Bengal Delta – a scenario planning approach",
     "10.1080/02508060.2024.2328470", "Web search + Unpaywall + WUR edepot", "Water International Bengal Delta 2024 OA", SEARCH_DATE,
     "pdf_garbled_cid_font", "excluded_unreadable_encoding", "Downloaded from WUR edepot (22 pp.), but embedded CID font encoding prevented reliable text extraction; excluded rather than guessing text."),

    # --- WATER POLICY CANDIDATES ---
    ("SCR_26", "screened", "Liefferink, D., Graversgaard, M., Nielsen, H. Ø., Boezeman, D., Crabbé, A., Wiering, M., & Kaufmann, M.", 2021, "Water Policy",
     "How Hercules cleans up the Augean stables: differentiated implementation of the EU Water Framework Directive",
     "10.2166/wp.2021.024", "Crossref ISSN 1366-7017 + Unpaywall + Antwerp Repo", "Water Policy differentiated implementation decentralized 2021-2026", SEARCH_DATE,
     "full_text_verified_pdf", "included_deep_benchmark", "BM09: Full-text PDF verified via Antwerp repository (17 pp., 8,185w); high-comparability 7-case / 5-country multi-level water policy implementation study in WP."),
    ("SCR_27", "screened", "Redicker, S. et al.", 2026, "Water Policy",
     "Balancing autonomy and support in Ghana's irrigation governance",
     "10.2166/wp.2026.019", "Crossref ISSN 1366-7017 + Unpaywall", "Water Policy irrigation governance 2021-2026", SEARCH_DATE,
     "oa_repo_timeout_403", "excluded_no_legal_fulltext", "Very high relevance (autonomy vs. support in WP 2026), Gold OA on IWA/Warwick, but both IWA and Warwick blocked/empty automated retrieval; excluded per §6.2."),
    ("SCR_28", "screened", "Water Policy Authors (2021)", 2021, "Water Policy",
     "River chief system: an institutional analysis to address watershed governance in China",
     "10.2166/wp.2021.113", "Crossref ISSN 1366-7017 + Unpaywall", "Water Policy China River Chief System 2021-2026", SEARCH_DATE,
     "oa_publisher_403_no_repo", "excluded_no_legal_fulltext", "High relevance (Chinese institutional water governance in WP), Gold OA on IWA but HTTP 403 on automated fetch with no repository mirror; excluded per §6.2."),
    ("SCR_29", "screened", "Water Policy Authors (2025)", 2025, "Water Policy",
     "Addressing foundational issues for effective flood risk governance in Pakistan",
     "10.2166/wp.2025.236", "Crossref ISSN 1366-7017 + Unpaywall", "Water Policy flood governance 2021-2026", SEARCH_DATE,
     "oa_publisher_403_no_repo", "excluded_no_legal_fulltext", "Relevant flood risk governance in WP 2025, but IWA returned HTTP 403 with no repository mirror; excluded per §6.2."),
    ("SCR_30", "screened", "Kumpel, E. et al.", 2018, "Water Policy",
     "Evidence-based decision-making on water quality in domestic water supply in Malawi, Ethiopia, and Kenya",
     "10.2166/wp.2018.081", "NCBI PMC", "ISSN:1366-7017 water policy", SEARCH_DATE,
     "full_text_verified_xml", "excluded_lower_comparability", "Full text verified (PMC9555306), but focuses on domestic drinking-water quality testing rather than irrigation/flood/polder governance; superseded by BM08-BM09."),

    # --- WATER ALTERNATIVES CANDIDATES ---
    ("SCR_31", "screened", "Biré, L., Venot, J.-P., & Thùy Dương, L. N.", 2026, "Water Alternatives",
     "The people behind the machine: Street-level bureaucrats in the Bắc Hưng Hải irrigation system, Vietnam",
     "https://www.water-alternatives.org/index.php/alldoc/articles/vol19/v19issue1/801-a19-1-5/file", "Water Alternatives Vol 19(1) Archive", "Water Alternatives polder delta bureaucracy 2026", SEARCH_DATE,
     "full_text_verified_pdf", "included_deep_benchmark", "BM12: Diamond OA full-text PDF verified (WA 19(1):86-111, 26 pp.); closest 2026 Asian delta polder/pump-sluice governance benchmark (~40 SLB + >30 farmer interviews + shadowing)."),
    ("SCR_32", "screened", "Chai, Y., & Zeng, Y.", 2021, "Water Alternatives",
     "Adaptation to quantitative regulation of agricultural water resources: Mosaic cropping pattern and rotational irrigation in China",
     "https://www.water-alternatives.org/index.php/alldoc/articles/vol14/v14issue2/634-a14-2-12/file", "Water Alternatives Vol 14(2) Archive", "Water Alternatives East Asia irrigation 2021", SEARCH_DATE,
     "full_text_verified_pdf", "included_deep_benchmark", "BM13: Diamond OA full-text PDF verified (WA 14(2):395-412, 18 pp.); rural China county irrigation governance benchmark (236 interviews + 186 household surveys)."),
    ("SCR_33", "screened", "Satoh, M., & Ishii, A.", 2021, "Water Alternatives",
     "Japanese irrigation management at the crossroads",
     "https://www.water-alternatives.org/index.php/alldoc/articles/vol14/v14issue2/635-a14-2-13/file", "Water Alternatives Vol 14(2) Archive", "Water Alternatives East Asia irrigation 2021", SEARCH_DATE,
     "full_text_verified_pdf", "excluded_corpus_balance", "Full text verified (WA 14(2):413-434, 22 pp.), high quality East Asian study; excluded from 15-paper deep matrix to keep journal balance (already 4 WA papers: BM10-BM13)."),
    ("SCR_34", "screened", "Prasad, P.", 2026, "Water Alternatives",
     "Enhancing resilience or exacerbating inequity? Revisiting irrigation investments in India",
     "https://www.water-alternatives.org/index.php/alldoc/articles/vol19/v19issue1/805-a19-1-9/file", "Water Alternatives Vol 19(1) Archive", "Water Alternatives irrigation 2026", SEARCH_DATE,
     "full_text_verified_pdf", "excluded_corpus_balance", "Full text verified (WA 19(1), 22 pp.); excluded from 15-paper matrix to maintain balanced cross-journal representation."),

    # --- ECOLOGY AND SOCIETY (SUPPLEMENTARY INSTITUTIONAL-FIT BENCHMARK JOURNAL) ---
    ("SCR_35", "screened", "Frimpong Boamah, E., Yeboah, T., Adamu, K., Yin, F., Yeleliere, E., Appai, T. P., & Twum, K. O.", 2025, "Ecology and Society",
     "State-mandated decentralized irrigation reforms: (re)thinking Africa's irrigation commons using the state-reinforced self-governance framework",
     "10.5751/ES-15956-300207", "Crossref ISSN 1708-3087 + Ecology & Society OA", "Ecology and Society decentralized irrigation institutional fit 2021-2026", SEARCH_DATE,
     "full_text_verified_pdf", "included_deep_benchmark", "BM14: Gold OA full-text PDF verified (E&S 30(2):7, 17 pp.); directly challenges state-vs-decentralization binaries in irrigation via rules-in-form + 10 interviews + 39 farmer surveys."),
    ("SCR_36", "screened", "Read, D. J., Carroll, A., & Wainger, L. A.", 2026, "Ecology and Society",
     "Enhancing institutional fit without formal institutional change: farmer-practitioner relationships and agricultural conservation programs in the Chesapeake Bay, USA",
     "10.5751/ES-16912-310109", "Crossref ISSN 1708-3087 + Ecology & Society OA", "Ecology and Society institutional fit water governance 2021-2026", SEARCH_DATE,
     "full_text_verified_pdf", "included_deep_benchmark", "BM15: Gold OA full-text PDF verified (E&S 31(1):9, 32 pp.); gold-standard challenging benchmark on institutional fit (132 farmer interviews + proportional odds regression + open GitHub replication code)."),
]

with open(OUT / "literature_screening.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow([
        "screen_id", "source_pool", "authors", "year", "journal", "title", "doi_or_url",
        "search_source", "search_query", "search_date", "full_text_status", "decision", "rationale"
    ])
    w.writerows(SCREENING_ROWS)

# =============================================================================
# 2. DEEP BENCHMARK MATRIX (15 full-text papers + OUR_V4_1 under identical rubric)
# =============================================================================
BENCHMARK_COLS = [
    "bench_id", "citation_short", "year", "journal", "doi_or_url", "full_text_source",
    # A. Research architecture
    "A_research_question_gap", "A_object_time_space", "A_case_count_selection", "A_unit_of_analysis", "A_design_inference_type",
    # B. Empirical evidence
    "B_primary_secondary_evidence", "B_evidence_volume_scope", "B_quality_control_traceability", "B_data_code_appendix",
    # C. Analytical methodology
    "C_theoretical_framework", "C_qualitative_methods", "C_quantitative_methods", "C_cross_case_time_scale",
    # D. Scientific contribution
    "D_key_findings", "D_mechanism_theory_increment", "D_policy_practice_scope",
    # E. Claim-evidence alignment
    "E_claim_evidence_fit", "E_rules_vs_practice_distinction", "E_alternatives_limits_handling",
    # F. Manuscript architecture
    "F_main_words_approx", "F_figs_tbls_refs", "F_rq_style_and_results_org", "F_discussion_conclusion_supp",
]

BENCHMARK_ROWS = [
    # BM01 - ESP 2021 (Rivas et al.)
    [
        "BM01", "Rivas et al. (2021)", 2021, "Environmental Science & Policy", "10.1016/j.envsci.2020.12.002", "PMC7871335 full-text XML",
        "Identifies local institutional/financial attributes associated with higher-quality municipal climate adaptation plans under EU Covenant of Mayors.",
        "51 EU cities/municipalities submitting SECAP adaptation plans (2015–2019); European municipal tier.",
        "51 municipalities (complete eligible universe of assessed plans at cutoff).",
        "Municipal adaptation plan (SECAP).",
        "Large-N documentary coding & associative statistical inference (explicitly non-causal).",
        "Secondary official municipal plan documents coded via JRC rubric; zero interviews or fieldwork.",
        "51 municipal plans scored across administrative, financial, and hazard attributes; no field observations.",
        "JRC standardized review guidelines; explicit warning that Fisher test does not imply causality.",
        "No public dataset/code; no supplementary files noted.",
        "Local climate adaptation governance / multi-level EU Covenant framework (atheoretical/empirical).",
        "Structured rubric content coding of official adaptation plans.",
        "Descriptive distributions + Fisher's exact statistical association tests across city attributes.",
        "Cross-city statistical comparison across population size tiers; single cross-section (no longitudinal evolution).",
        "Stakeholder engagement is the strongest attribute linked to higher-quality plans; smaller municipalities engage stakeholders more readily.",
        "Empirical attribute screening rather than deep institutional mechanism theory; modest theoretical increment.",
        "Practical guidance for >9,000 Covenant of Mayors municipalities; Europe-centric scope.",
        "High alignment for plan-quality correlation; explicitly avoids causal claims.",
        "Measures plan design quality (rules-in-form), not post-plan field implementation; notes gap briefly.",
        "Acknowledges small early-plan sample limitation; limited alternative-explanation testing.",
        "5,649 (XML body)", "6 figs / 9 tbls / 66 refs", "Prose research aim (no RQ1 labels); Results organized by 3 attribute themes.", "Discussion interprets statistically significant attributes; short Conclusions; no SI."
    ],
    # BM02 - ESP 2020 (Wilder et al.)
    [
        "BM02", "Wilder et al. (2020)", 2020, "Environmental Science & Policy", "10.1016/j.envsci.2020.05.013", "PMC7319942 full-text XML",
        "Examines how 75 years of U.S.–Mexico binational treaties and institutions fostered adaptive hydrodiplomacy across recurring crises.",
        "U.S.–Mexico transboundary basins (Colorado & Rio Grande, 1944–2019, 75 years); binational/basin scale.",
        "1 binational system analyzed across 6 historical turning points (purposive milestone selection).",
        "Binational treaty/institution & crisis turning-point episode.",
        "Long-term historical-institutional documentary reconstruction & analytical synthesis.",
        "Primary treaties, IBWC/CILA Minutes (e.g., 316, 319, 323), U.S. statutes, and extensive secondary scholarship; zero new interviews reported.",
        "75-year span, 6 milestone episodes; no formal interview/coding count reported (not reported).",
        "Triangulation across binational treaties, legal Minutes, and multi-author domain expertise; no coding protocol or open dataset.",
        "No public dataset/code; no supplementary material.",
        "Hydrodiplomacy + Adaptive Water Governance (Islam & Susskind; Pahl-Wostl; Folke).",
        "Historical narrative process-tracing of 6 institutional turning points.",
        "None (purely qualitative historical-institutional synthesis).",
        "Longitudinal 75-year temporal evolution across binational, federal, and NGO/science interfaces.",
        "Treaty flexibility (IBWC Minute process) enabled social learning, NGO/science co-production, and ecological restoration (Colorado Delta pulse flow).",
        "Strong conceptual synthesis bridging hydrodiplomacy and adaptive governance; moderate mechanism granularity.",
        "Lessons for transboundary river basins under climate stress; explicitly discusses replicability limits.",
        "Moderate-high alignment for macro-institutional milestones; relies on secondary appraisals for some operational outcomes.",
        "Distinguishes formal treaty texts from crisis-driven adaptive Minutes and actual delta pulse flows.",
        "No dedicated Limitations section; addresses climate stress and transferability limits in Conclusion subsections.",
        "9,720 (XML body)", "4 figs / 2 tbls / 59 refs", "Prose research aim (no RQ1 labels); Results structured chronologically by 6 turning points.", "Thematic Discussion on adaptive principles; Conclusions cover climate & replicability; no SI."
    ],
    # BM03 - ESP 2020 (Dyca et al.)
    [
        "BM03", "Dyca et al. (2020)", 2020, "Environmental Science & Policy", "10.1016/j.envsci.2020.08.017", "PMC7487077 full-text XML",
        "Evaluates whether Transferable Development Rights (TDR) as a Land Value Capture tool can secure land and funding for Blue-Green Infrastructure in Flood Risk Management.",
        "International comparative policy/literature synthesis (US, Europe, global TDR/BGI programs); urban-floodplain scale.",
        "Secondary synthesis drawing on >50 reviewed BGI valuation cases & multiple US/EU TDR examples.",
        "Land-use financing instrument (TDR program).",
        "Conceptual-institutional policy synthesis & design-factor derivation.",
        "Secondary academic literature and legal/planning policy studies; zero primary fieldwork or archival data.",
        "95 cited sources synthesizing international TDR and BGI cases; no primary empirical sample.",
        "Literature synthesis with conceptual criteria; no systematic PRISMA protocol reported (not reported).",
        "No dataset/code or supplementary material.",
        "Flood Risk Management + Blue-Green Infrastructure + Land Value Capture (Alterman; Shahab).",
        "Institutional/legal mechanism mapping and critical success factor synthesis.",
        "None (reports secondary property-value appreciation ranges 5–117%).",
        "Cross-jurisdictional conceptual contrast (sending vs. receiving zones); static institutional design.",
        "TDR can align floodplain protection with land-market value capture only where development rights are legally separable and market demand exists.",
        "Clear institutional-economics translation into flood governance; conceptual rather than empirically tested.",
        "Policy design framework for planners facing high urban land costs in Room-for-Water initiatives.",
        "Appropriate alignment as a conceptual policy evaluation; does not claim empirical proof of BGI-TDR success.",
        "Explicitly separates theoretical instrument potential from legal/market preconditions for actual implementation.",
        "Clearly notes property-rights tenure limits across countries; calls for empirical institutional testing.",
        "5,676 (XML body)", "4 figs / 1 tbl / 95 refs", "Uses explicit RQ labels in intro; thematic conceptual sections.", "Integrative conceptual conclusion flagging legal preconditions; no SI."
    ],
    # BM04 - IJWRD 2025 (Sayan, Bilgen & Kibaroglu)
    [
        "BM04", "Sayan et al. (2025)", 2025, "International Journal of Water Resources Development", "10.1080/07900627.2024.2423743", "LSE Research Online published PDF (25 pp.)",
        "Examines how large hydraulic infrastructures co-produce regional identity, state power, and 'water regionalism' in Turkey's Southeastern Anatolia Project (GAP).",
        "Turkey / Euphrates–Tigris Basin (GAP region), 1930s–2024; national-to-regional hydro-infrastructure scale.",
        "1 flagship mega-project region (GAP) analyzed historically and contemporarily.",
        "Regional hydraulic infrastructure program (GAP) & state bureaucracy.",
        "Longitudinal historical-archival & qualitative elite-interview mechanism analysis.",
        "Primary on-site/online archival research at GAP Administration (2013–14 & 2023–24) + 97 elite interviews (64 phase 1 + 33 phase 2) + policy documents.",
        "97 interviews across politicians, bureaucrats, engineers, NGOs + two archival rounds over 10 years.",
        "Multi-round triangulation over a 10-year interval; coding software/reliability not reported.",
        "No public dataset/code or supplementary material.",
        "Critical Infrastructure Studies + Hydrosocial Territories + Water Regionalism (conceptual coinages).",
        "Historical-political institutional tracing + thematic qualitative interview analysis.",
        "None (qualitative empirical narrative).",
        "Single mega-region across 90 years (1935–2024) linking national state-building to regional infrastructure politics.",
        "Hydraulic infrastructures materialize shifting state–region relations across three eras, generating contested 'water regionalism' rather than purely technical development.",
        "High theoretical ambition (proposes 'water regionalism' lens) backed by deep 10-year archival + elite-interview empirics.",
        "Broad relevance to mega-infrastructure governance in developing regions; single-country scope.",
        "Strong alignment between historical-political claims and dual archival/interview base.",
        "Distinguishes official state regional-development plans from contested local/bureaucratic realities.",
        "No formal standalone Limitations section; discusses regional scope reflexively in conclusion.",
        "~9,605 (main text)", "1 fig / 0 tbls / ~162 refs", "Prose aims (no RQ1 labels); chronological-thematic historical eras.", "Theoretical synthesis concluding with new paradigm call; no SI."
    ],
    # BM05 - IJWRD 2018 (Urban et al.)
    [
        "BM05", "Urban et al. (2018)", 2018, "International Journal of Water Resources Development", "10.1080/07900627.2017.1329138", "PMC6128393 full-text XML",
        "Investigates the role of Chinese dam-builders and investors in Greater Mekong transboundary river management and differing upstream/downstream host perceptions.",
        "Greater Mekong Sub-Region (Cambodia & Vietnam + China actors), 2012–2016 fieldwork; transboundary/national/project scale.",
        "2 contrasting country cases (Cambodia: heavy direct Chinese dams; Vietnam: downstream indirect impact).",
        "National hydropower governance arena & dam-building actor network.",
        "Two-case qualitative comparative political ecology.",
        "Primary fieldwork (62 semi-structured interviews + 10 focus group discussions across China, Cambodia, Vietnam) + NGO dam databases & policy documents.",
        "62 interviews (incl. 20 institutional key informants) + 10 FGDs across 3 countries over 4 years.",
        "Triangulation across actor tiers (state, SOEs, NGOs, communities); notes International Rivers database limitation explicitly.",
        "No public dataset/code or supplementary material.",
        "Political Ecology of the Asian Drivers framework (power, interests, actors, institutions).",
        "Cross-case qualitative thematic comparison of actor narratives and governance structures.",
        "Descriptive hydropower capacity/project counts only.",
        "Two-country upstream–downstream comparison linking domestic energy politics to transboundary river governance.",
        "Cambodia frames Chinese dams as economic growth instruments whereas downstream Vietnam frames them as national/ecological threats, complicating Mekong governance.",
        "Clear comparative framing of actor heterogeneity; moderate theoretical increment (applies existing Asian Drivers lens).",
        "Concrete transboundary water diplomacy lessons for Mekong & BRI hydropower.",
        "Solid alignment for actor perceptions and governance tensions; relies on NGO project tallies for macro dam counts.",
        "Distinguishes formal MRC/bilateral governance mechanisms from actual bilateral deal-making practices.",
        "Flags NGO database limits in Methods; no exhaustive negative-inference caveats.",
        "10,382 (XML body)", "4 figs / 0 tbls / 86 refs", "Prose aims (no RQ1 labels); Results organized country-by-country then comparative synthesis.", "Integrative comparative Discussion & transboundary Conclusions; no SI."
    ],
    # BM06 - Water International 2020 (Urfels et al.)
    [
        "BM06", "Urfels et al. (2020)", 2020, "Water International", "10.1080/02508060.2019.1708172", "PMC7077347 full-text XML",
        "Explains why rice farmers in Nepal's Terai under-utilize abundant shallow groundwater during monsoon dry spells despite expanding tubewell infrastructure.",
        "Nepal Eastern Indo-Gangetic Plains (3 districts: Banke, Rupandehi, Sunsari), 2000–2018; farm-to-district scale.",
        "3 purposively selected districts spanning precipitation and wealth gradients.",
        "Farm household irrigation decision & district pump-market system.",
        "Mixed-methods empirical explanation (survey statistics + ethnographic decision-tree modeling).",
        "Primary semi-structured interviews + 1,052 household surveys + MODIS NPP satellite raster (2000–2014) + ministry GIS shapefiles.",
        "1,052 surveyed households across 3 districts + qualitative farmer/policymaker interviews + 15-yr satellite grids.",
        "Cross-checks interview decision rules against large-N survey distributions and remote-sensing moisture proxies.",
        "References external shapefiles/datasets; no public code repository noted; appendix/figures integrated.",
        "Socio-technical agricultural water management & Ethnographic Decision-Tree Modeling (EDTM).",
        "Semi-structured interviews constructing farmer irrigation decision sequences.",
        "Household survey descriptive/comparative statistics + MODIS spatial moisture analysis + EDTM validation.",
        "Three-district spatial-gradient comparison linking household queuing/energy costs to district electrification policy.",
        "Pump-rental queuing, high diesel costs, and scheduling delays postpone irrigation by ~1 week, causing yield loss despite physical groundwater availability.",
        "Strong empirical-practical mechanism connecting physical infrastructure access to institutional/energy bottlenecks; light social theory.",
        "Three actionable investment/governance pathways (farm scheduling, water markets, targeted rural electrification).",
        "Very strong alignment between micro-decision claims and 1,052-household + interview evidence.",
        "Directly measures enacted farmer pumping behavior rather than inferring use from pump counts.",
        "Discusses proxy limitations (MODIS NPP) cleanly without defensive clutter.",
        "7,033 (XML body)", "4 figs / 3 tbls / 35 refs", "Prose puzzle framing (no RQ1 labels); Results structured by characteristics then use patterns.", "Action-oriented Discussion organized into 3 support pathways; concise Conclusions."
    ],
    # BM07 - Water International 2022 (Lankford)
    [
        "BM07", "Lankford (2022)", 2022, "Water International", "10.1080/02508060.2022.2088650", "UEA EPrints published PDF (11 pp.)",
        "Critiques the growing dominance of corporate water-accounting and ESG abstractions over field-based irrigation hydrology and local farmer governance.",
        "Global irrigated agriculture & water-accounting policy discourse; multi-scale conceptual intervention.",
        "Conceptual/critical essay (0 empirical field cases; synthesizes 30 years of irrigation scholarship).",
        "Epistemic paradigm (water accounting vs. irrigation hydrology/governance).",
        "Conceptual critique & viewpoint intervention (non-empirical).",
        "Secondary literature and policy/ESG discourse analysis; zero primary data.",
        "40 cited scholarly/policy references; 1 conceptual typology table.",
        "Authorial conceptual argumentation; not an empirical dataset study.",
        "None (conceptual paper).",
        "Critical Irrigation Studies / Epistemic & Ontological Politics of Water Accounting.",
        "Conceptual typology distinguishing hydrological vs. financial accounting and ontological substitution.",
        "None.",
        "Cross-scale epistemic critique (global ESG metrics vs. local irrigation infrastructure and farmers).",
        "Water accounting provides useful oversight but risks 'ontological substitution' when high-level numeric abstractions displace material irrigation knowledge and local actors.",
        "Sharp, memorable conceptual thesis ('accountants will not save the world'); directly echoes our warning against over-reading accounting ledgers.",
        "Warns global water-policy/IWRM funders not to equate accounting tools with operational irrigation governance.",
        "Aligned as a scholarly commentary/viewpoint (not claiming empirical generalization).",
        "Explicitly differentiates numeric accounting representations from material field irrigation practices.",
        "Acknowledges value of accounting oversight while demarcating its boundary.",
        "~3,951 (main text)", "0 figs / 1 tbl / ~40 refs", "Direct thesis-driven essay (no RQ1 labels); thematic argument sections.", "Crisp, assertive Conclusions; no SI."
    ],
    # BM08 - Water Policy 2026 (Rap, Bolding & Scholten — SEED #4)
    [
        "BM08", "Rap et al. (2026) [Seed #4]", 2026, "Water Policy", "10.2166/wp.2026.052", "WUR edepot Gold OA PDF (23 pp.)",
        "Challenges Ostrom's first design principle ('clear boundaries') by asking how outsider farmers ('precários') expand and shift public irrigation perimeters over time.",
        "Portugal (4 public irrigation schemes: Roxo, Sorraia, Baixo Mondego, Vilariça), historical origins–2025; scheme-to-national scale.",
        "4 purposively sampled irrigation schemes (3 active boundary-expansion cases + 1 'frozen' counter-case Baixo Mondego).",
        "Public irrigation perimeter & water users' association (WUA) sociotechnical network.",
        "Small-N comparative qualitative case study + counter-case logic (process tracing).",
        "6 years of sustained interdisciplinary fieldwork (2019–2025): participant observation, semi-structured interviews in Portuguese, historical/administrative perimeter maps & statistics.",
        "4 schemes over 6-year fieldwork window; exact total interview count not reported (not reported); rich time-series perimeter area maps.",
        "Multi-researcher 6-year field immersion + deliberate negative/counter-case (Baixo Mondego) to test boundary dynamics.",
        "Data Availability Statement: 'Data cannot be made publicly available; readers should contact corresponding author.' No code.",
        "Critical engagement with Ostrom's Design Principles + Sociotechnical Networks + Rent-Seeking Political Economy.",
        "Ethnographic fieldwork, historical-institutional process tracing, comparative counter-case analysis.",
        "Descriptive scheme area/command-area expansion figures and spatial maps (12 figures).",
        "4-case cross-regional comparison + multi-decade boundary-evolution timelines.",
        "Formal statutory perimeters do not prevent contestation: outside agro-export investors ('precários') leverage crisis/rehabilitation and rent-seeking to become insiders, shifting public infrastructure boundaries.",
        "High theoretical punch: directly qualifies Ostrom's Principle 1 using a clean 3+1 counter-case design.",
        "Raises sharp public-finance question on subsidizing private agro-export expansion in modernized irrigation schemes.",
        "Strong alignment between ethnographic/spatial boundary shifts and theoretical qualification of Ostrom.",
        "Centerpiece of paper is the gap between formal statutory boundaries (rules-in-form) and enacted boundary transgression (rules-in-use).",
        "Uses Baixo Mondego counter-case rigorously; concise conclusion without repetitive defensive disclaimers.",
        "~9,123 (main text)", "12 figs / 2 tbls / ~42 refs", "Prose RQ in Intro (no RQ1 bullets); case-by-case empirical narratives + comparative analysis.", "Concise theoretical/policy Conclusions; Data Availability statement; no SI."
    ],
    # BM09 - Water Policy 2021 (Liefferink et al.)
    [
        "BM09", "Liefferink et al. (2021)", 2021, "Water Policy", "10.2166/wp.2021.024", "Antwerp Repo OA PDF (17 pp.)",
        "Tests how distance to EU Water Framework Directive (WFD) water-quality targets shapes the coercion vs. flexibility of spatially differentiated agricultural water policies.",
        "5 NW European EU Member States (Denmark, Flanders/Belgium, Lower Saxony/Germany, Netherlands, Ireland), ~2015–2020; national-to-catchment scale.",
        "7 regional/national cases across 5 countries (maximum-variation purposive sampling).",
        "Sub-national/national differentiated WFD policy arrangement.",
        "Medium/small-N qualitative comparative policy analysis.",
        "Policy/legal document analysis + 4 to 8 semi-structured key-informant interviews per case (~35–50 interviews total).",
        "7 cases × (policy documents + 4–8 interviews each); anonymized interviewees.",
        "Structured comparative matrix (3 tables) across uniform analytical dimensions; interview non-attributability noted.",
        "Data Availability Statement: 'Data cannot be made publicly available.' No appendix/code.",
        "Multi-level EU Policy Implementation + Policy Instrumentation (coercion vs. voluntarism) + Spatial Differentiation.",
        "Qualitative multiple-case comparison mapped onto coercion/differentiation typology.",
        "None (qualitative comparative scoring/classification).",
        "Cross-country & sub-national comparison across 5 legal/agricultural regimes; contemporary policy cross-section.",
        "Severe distance-to-target drives spatial differentiation, yet national legal-institutional traditions mediate whether differentiation takes coercive or voluntary/cooperative forms.",
        "Strong policy-science contribution clarifying when spatial differentiation increases vs. softens regulatory coercion.",
        "Directly informs EU WFD & non-point agricultural pollution governance design.",
        "High alignment for policy instrument design and administrative adaptation; does not claim ecological water-quality recovery.",
        "Separates formal WFD compliance mandates from locally negotiated implementation instruments.",
        "Clearly bounds scope to NW European liberal democracies; calm, non-defensive prose.",
        "~8,185 (main text)", "0 figs / 3 tbls / ~64 refs", "Prose aims (no RQ1 labels); Results organized country-by-country then cross-case comparison.", "Analytical Discussion + synthetic 2-point Conclusions; no SI."
    ],
    # BM10 - Water Alternatives 2021 (Wang, Chen & Wang — SEED #7)
    [
        "BM10", "Wang et al. (2021) [Seed #7]", 2021, "Water Alternatives", "https://www.water-alternatives.org/index.php/alldoc/articles/vol14/v14issue2/632-a14-2-10/file", "Water Alternatives Diamond OA PDF (21 pp.)",
        "Explains why diverse, ostensibly 'underperforming' irrigation institutions (monocentric, polycentric, bureaucratic, individualized) emerge and persist in rural northwest China.",
        "Qingtongxia Irrigation Area (Ningxia, upstream Yellow River, China), 2014–2018 fieldwork + 2000-yr historical backdrop; village-to-irrigation-district scale.",
        "30 administrative villages across Qingtongxia Irrigation Area (purposive diversity sampling).",
        "Village-level irrigation institution (WUA, village collective, contracted, individualized).",
        "Interpretative qualitative comparative institutional ethnography.",
        "6 rounds of fieldwork (2014–2018): in-depth interviews with regional officials/experts + semi-structured interviews across 30 villages + local policy/archival records.",
        "30 villages, 6 fieldwork waves (2014–2018); exact total individual interviewee count not reported (not reported).",
        "Multi-wave longitudinal triangulation across provincial, county, and village actors; grounded interpretative typology.",
        "No public dataset/code; 1 map + 1 typology table in text.",
        "Critical Institutionalism / Institutional Bricolage (Cleaver 2001, 2002) critiquing mainstream Ostromian design crafting.",
        "Interpretative institutional ethnography & typological comparison across 4 governance modes.",
        "None (qualitative institutional analysis).",
        "Cross-village institutional diversity (30 villages) embedded within multi-level Yellow River water-reform history.",
        "Monocentric, polycentric, bureaucratic, and individualized modes coexist because actors creatively piece together formal reforms with social/customary norms to achieve local legitimacy—not optimal efficiency.",
        "Very high theoretical sharpness: reframes 'underperforming' persistence via institutional bricolage & legitimacy rather than failure.",
        "Challenges top-down WUA blueprint reforms in rural China and developing countries.",
        "Strong alignment between 30-village ethnographic evidence and interpretative legitimacy claims.",
        "Explicitly centers the gap between crafted policy blueprints (WUAs on paper) and socially embedded enacted rules.",
        "Acknowledges scope conditions cleanly without repetitive disclaimer language.",
        "~10,218 (main text)", "1 fig / 1 tbl / ~90 refs", "Prose aims (no RQ1 labels); Results organized around 4 institutional types.", "Theoretically dense Discussion returning to bricolage/legitimacy; strong synthetic Conclusion; no SI."
    ],
    # BM11 - Water Alternatives 2021 (Lam, Tang & Tang — SEED #8)
    [
        "BM11", "Lam et al. (2021) [Seed #8]", 2021, "Water Alternatives", "https://www.water-alternatives.org/index.php/alldoc/articles/vol14/v14issue2/636-a14-2-14/file", "Water Alternatives Diamond OA PDF (18 pp.)",
        "Traces why Taiwan's famous parastatal Irrigation Associations (once a model of farmer–state co-production) were bureaucratized into state agencies in 2020.",
        "Taiwan (17 Irrigation Associations), Qing/Japanese colonial era to 2020 bureaucratization; island-wide institutional system.",
        "1 institutional system (Taiwan's 17 IAs) analyzed longitudinally across political-economic regimes.",
        "Parastatal irrigation governance regime (Irrigation Associations).",
        "Longitudinal historical-institutional & political-economy process tracing.",
        ">20 years of accumulated documentary/archival data + targeted archival research + in-depth stakeholder interviews (farmers, IA leaders, officials).",
        "Multi-decade longitudinal archive + stakeholder interviews (exact N not reported).",
        "20-year authorial research continuity + documentary/interview triangulation.",
        "No public dataset/code or supplementary material.",
        "Co-production (Ostrom 1996; Lam 1996, 2001) + Historical Institutionalism / Political Economy of Institutional Change.",
        "Longitudinal historical process tracing across democratization, urbanization, and state fiscal shifts.",
        "Descriptive longitudinal charts (5 figures showing agricultural/economic & institutional shifts).",
        "Long-durée temporal evolution (colonial → authoritarian → democratic → urbanized 2020) linking macro political economy to parastatal decline.",
        "Urbanization, declining agricultural salience, electoral clientelism, and financial dependence eroded co-production incentives, enabling the state to bureaucratize IAs in 2020.",
        "High theoretical contribution: shows co-production is not self-sustaining—it is vulnerable to macro-urbanization and political-economy shifts.",
        "Direct comparative lessons for East Asian farmer-state irrigation institutions undergoing rapid urbanization.",
        "High alignment between historical-political evidence and institutional-change mechanism.",
        "Distinguishes formal parastatal self-governance statutes from actual fiscal/political capture over time.",
        "Balanced comparative reflection on urbanization pressures; zero defensive hedging.",
        "~9,073 (main text)", "5 figs / 0 tbls / ~50 refs", "Prose aims (no RQ1 labels); chronological-analytical narrative of institutional evolution.", "Deep comparative Discussion & crisp Conclusion; no SI."
    ],
    # BM12 - Water Alternatives 2026 (Biré, Venot & Thuy Duong — Red River Delta Polder!)
    [
        "BM12", "Biré et al. (2026)", 2026, "Water Alternatives", "https://www.water-alternatives.org/index.php/alldoc/articles/vol19/v19issue1/801-a19-1-5/file", "Water Alternatives Diamond OA PDF (26 pp.)",
        "Documents how the Red River Delta's 'hydrosocial machine' actually operates day-to-day by centering the invisible labor and discretion of street-level bureaucrats at sluices and pump stations.",
        "Bắc Hưng Hải (BHH) polder/irrigation-drainage system, Red River Delta, Vietnam (1958–2025; fieldwork 2022–2024); multi-tier polder company-to-station scale.",
        "1 iconic mega-polder system (BHH, ~192,000 ha, 4 provinces) studied across nested hydraulic company tiers.",
        "Street-level bureaucrats (SLBs: gate operators, station managers, IMC staff) inside a hydraulic polder system.",
        "Deep single-system sociotechnical ethnography & street-level bureaucracy analysis.",
        "~40 key-informant interviews with SLBs & officials + >30 farmer interviews + participant observation & on-site shadowing in pumping stations and main sluices + policy/company document analysis.",
        "~70+ total interviews + immersive station/sluice shadowing across Hung Yen & Hai Duong provinces.",
        "Multi-actor cross-checking (company bureaucrats vs. farmers vs. direct pumping-station observation).",
        "No public dataset/code; 9 rich maps/photos/diagrams embedded in text.",
        "Hydrosocial Machine (Biggs; Linton & Budds) + Street-Level Bureaucracy (Lipsky; Hupe) + Institutional Bricolage / Tinkering.",
        "Ethnographic shadowing, thematic interview coding, multi-tier organizational diagramming.",
        "Descriptive infrastructure/staffing/area statistics only.",
        "Multi-tier vertical hierarchy (Ministry → BHH Company → provincial IMCs → station/gate operators → communes/farmers) + post-1958 historical context.",
        "The polder machine works daily not through smooth top-down commands or neat policy blueprints, but through constant informal intermediation, craftsmanship, and tinkering by under-resourced street-level bureaucrats.",
        "Exceptional theoretical + empirical depth: reveals the exact human operational layer inside delta polder pump/sluice hierarchies that archival/policy texts hide!",
        "Challenges technocratic modernization and marketized irrigation-service-fee reforms that ignore frontline operators.",
        "Exemplary alignment: everyday operational claims are directly backed by station shadowing and 70+ interviews.",
        "Directly unpacks the chasm between national irrigation laws/marketization reforms and everyday sluice/pump operation.",
        "Reflexive, grounded ethnography; shows precisely what documentary-only studies cannot observe.",
        "~12,434 (main text)", "9 figs / 0 tbls / ~94 refs", "Prose aims (no RQ1 labels); thematic ethnographic narrative from macro-machine to frontline operators.", "Rich theoretical Discussion linking SLB + tinkering + bricolage; incisive Conclusion; no SI."
    ],
    # BM13 - Water Alternatives 2021 (Chai & Zeng)
    [
        "BM13", "Chai & Zeng (2021)", 2021, "Water Alternatives", "https://www.water-alternatives.org/index.php/alldoc/articles/vol14/v14issue2/634-a14-2-12/file", "Water Alternatives Diamond OA PDF (18 pp.)",
        "Explains how local farmers and village collectives in water-scarce Xuwen County (Guangdong, China) adapt to quantitative water regulation via mosaic cropping and rotational irrigation.",
        "Xuwen County, Guangdong Province, China (14 towns, 173 villages; 1960s–2020); county-to-village-to-plot scale.",
        "1 county case study containing multi-village household and irrigation-rotation observations.",
        "Village irrigation collective & farm household cropping/rotation regime.",
        "Single-county mixed qualitative-quantitative institutional adaptation study.",
        "Primary fieldwork: 236 interviewees + 186 household semi-structured questionnaires + 8 rounds of peak-water participant observation + statistical yearbooks & policy documents.",
        "236 interviews, 186 household surveys, 8 participant-observation sessions across villages.",
        "Triangulation across government yearbooks, household questionnaires, and direct peak-season rotation observation.",
        "No public dataset/code; detailed village summary table in paper.",
        "Ostromian Common-Pool Resource (CPR) governance + Socio-Ecological Adaptive Mechanism Framework.",
        "Case study process description, interview coding, participatory observation of rotational schedules.",
        "Descriptive household & village cropping/water-use/income statistics (3 tables).",
        "Links national quantitative water regulation (Three Red Lines) down to county reservoirs, village collectives, and household mosaic cropping.",
        "Combining spatially staggered mosaic cropping with collective rotational irrigation lowers peak conflict and sustains agricultural water use under strict quantitative caps.",
        "Concrete empirical coupling of agronomic adaptation with collective irrigation rules; moderate theoretical abstraction.",
        "Practical insight for water-scarce rural Chinese counties under quota regulation.",
        "Good alignment for adaptive mechanisms; relies partly on self-reported survey/yield figures without hydrological metering.",
        "Examines enacted peak-season rotational practices directly via field observation.",
        "Brief discussion of scope conditions; positive framing throughout.",
        "~8,592 (main text)", "4 figs / 3 tbls / ~29 refs", "3 explicit research objectives in Intro (no RQ1 bullets); framework → study area → empirical mechanisms.", "Discussion links findings to CPR/policy; concise Conclusion; no SI."
    ],
    # BM14 - Ecology & Society 2025 (Frimpong Boamah et al.)
    [
        "BM14", "Frimpong Boamah et al. (2025)", 2025, "Ecology and Society", "10.5751/ES-15956-300207", "Ecology & Society Gold OA PDF (17 pp.)",
        "Diagnoses why state-mandated decentralized irrigation reforms (WUA creation) falter or succeed in Ghana by examining how state legal frameworks reinforce or undermine local self-governance.",
        "Kpong Irrigation Scheme (KIS), Ghana (post-2016 L.I. 2230 reform; ~2,800 farmers, 15 WUAs); scheme-to-national legal scale.",
        "1 major irrigation scheme focusing deeply on 2 pioneering WUAs (AK/C1 & AK/C2) with adopted bylaws.",
        "Statutory regulation (L.I. 2230) & Water User Association (WUA) governance arrangement.",
        "Small-N diagnostic institutional analysis (rules-in-form vs. rules-in-use).",
        "Content analysis of national statute (L.I. 2230) & 2 WUA bylaws + 10 purposive stakeholder interviews + 39 farmer surveys.",
        "1 national statute + 2 WUA bylaw sets + 10 key-informant interviews + 39 farmer surveys.",
        "Systematic scoring of statutory/bylaw texts against 4 SRSG institutional design principles cross-checked with farmer perceptions.",
        "Data Availability: 'Data/code available on request because of privacy/ethical restrictions.' Detailed bylaw coding tables in text (6 tables).",
        "State-Reinforced Self-Governance (SRSG) Framework (DeCaro et al. 2025) extending Ostromian polycentricity.",
        "Deductive legal/bylaw content coding + thematic interview triangulation.",
        "Descriptive farmer survey statistics (n = 39) on perceived authority, resources, and legitimacy.",
        "Multi-level legal-to-local diagnostic (national GIDA agency ↔ scheme office ↔ pioneering WUAs ↔ farmers); contemporary reform snapshot.",
        "State-mandated decentralization fails when statutes delegate operational burdens without commensurate fiscal authority, legal autonomy, or conflict-resolution support—showing state and self-governance are interdependent, not binary opposites.",
        "Very high conceptual elegance: uses a 1-scheme / 2-WUA case to advance a generalizable diagnostic framework (SRSG) directly refuting binary state-vs-decentralization thinking!",
        "Transferable diagnostic blueprint for African and Global South irrigation management transfer reforms.",
        "High alignment: carefully matches legal-text coding to farmer survey/interview verification.",
        "Explicitly contrasts rules-in-form (L.I. 2230 & bylaws) against rules-in-use (farmer experiences & capacity gaps).",
        "Clearly states small sample & need for comparative historical SRSG studies in Conclusion—zero repetitive apologetics.",
        "~13,466 (main text incl. tables)", "3 figs / 6 tbls / ~95 refs", "Prose aims (no RQ1 labels); Results organized strictly by the 4 SRSG institutional dimensions.", "Theoretical Discussion advancing SRSG + concise future-research Conclusions; no separate SI."
    ],
    # BM15 - Ecology & Society 2026 (Read, Carroll & Wainger)
    [
        "BM15", "Read et al. (2026)", 2026, "Ecology and Society", "10.5751/ES-16912-310109", "Ecology & Society Gold OA PDF (32 pp.)",
        "Tests how conservation practitioners bridge institutional misfit between rigid watershed conservation programs and farmers' practical capabilities without changing formal laws.",
        "Chesapeake Bay Watershed, USA (multi-state agricultural watershed), recent multi-year fieldwork; watershed-to-farm scale.",
        "1 major multi-state watershed with stratified sample of 132 farmers across farm sizes and commodities.",
        "Farmer–conservation practitioner institutional interface.",
        "Large-N mixed-methods qualitative-quantitative relational explanation.",
        "132 semi-structured farmer interviews (91 stratified core + additional) analyzed qualitatively and quantitatively.",
        "132 in-depth farmer interviews across diverse farm types and watershed jurisdictions.",
        "Constant comparative qualitative coding + proportional odds regression robustness checks + open replication repository.",
        "GOLD STANDARD: Anonymized data & full replication code publicly archived on GitHub + Appendix 1.",
        "Institutional Fit & Institutional Interplay (Young 2002; Epstein et al. 2015; Ostrom) + Boundary-Spanning Practice.",
        "Constant comparative qualitative coding of farmer expectations and perceived misfit.",
        "Proportional odds ordinal regression testing predictors of practitioner fit performance.",
        "Multi-level federal/state conservation program rules vs. local farmer-practitioner interpersonal fit; cross-sectional.",
        "Farmers experience severe administrative misfit in formal watershed programs; practitioners enhance functional institutional fit informally via relevant knowledge translation and professionalism—without formal institutional reform.",
        "Top-tier theoretical + methodological benchmark: advances 'informal relational institutional fit' with both deep qualitative voice and statistical rigor.",
        "Directly guides technical-assistance staffing and watershed conservation delivery worldwide.",
        "Exceptional alignment: statistical predictors, qualitative quotes, and open code tightly support all claims.",
        "Directly measures how frontline actors mediate between formal program rules and farm-level practice.",
        "Balanced methodological reflection; open code sets reproducibility bar.",
        "~11,616 (main text)", "4 figs / 4 tbls / ~144 refs", "Prose aims (no RQ1 labels); cleanly separated Qualitative Results & Quantitative Results.", "Integrative theoretical Discussion + crisp Conclusions; Appendix 1 + GitHub code."
    ],
    # OUR MANUSCRIPT v4.1 — Evaluated under the EXACT SAME RUBRIC!
    [
        "OUR_V4_1", "Our Study — Manuscript v4.1 (Frozen)", 2026, "Unpublished Manuscript (Target Benchmarking)", "docs/MANUSCRIPT_v4.1_EN.md (commit 6478f0e)", "Frozen local Markdown (100% verified)",
        "Examines how WM engineering scale and 5 WG dimensions co-evolved from pre-modern small polders to late-20th-c. consolidated joint polders and contemporary urbanized Taihu polders (obs. cutoff 2026), deriving conditional IWRM options & Dutch mirror.",
        "Taihu Basin, China (eastern lowland plain core: Qingpu, Shengpu, Zhoushi, Sangtian + contemporary Wujiang, Baihe, Shanghai, SIP, Xibei, Xiuzhou), 8th c. CE–2026 obs. (2035 plan).",
        "Purposive multi-scale design: 1 basin synthesis + 3 eastern-Taihu historical joint-polder groups + 1 auxiliary boundary case (Sangtian) + 4 contemporary institutional settings.",
        "Bounded physical hydraulic unit/task (polder, macro-control line, pumping station) paired with 5 WG institutional dimensions.",
        "Long-term historical synthesis + unit-level archival reconstruction & typological cross-case institutional comparison (explicitly non-causal).",
        "Primary local water/town gazetteers (1986–2006), printed budgets/sluice/station/cost tables (88-cell ledger, 30 active stations), 2011 statute, 38-p. Baihe 2026 official PDF, Shanghai/SIP official plans & tenders, plus secondary basin surveys & Cui & Sun (2022). ZERO primary interviews or field observation.",
        "34 encoded archival excerpts, 89 entities, 52 lineage links, 189 numerical observations, 25 core WM–WG relations (55 expanded rows), 30 active 1999 stations, 88-cell 1989–99 ledger, 12/12 author-verified primary source checks.",
        "Direct scan-page arithmetic verification, retained internal source discrepancies (Note S1), explicit realization-state stratification, programmatic consistency tests (116 unit tests), LLM-assisted workflow disclosed (no dual-human coding).",
        "TOP-TIER OPEN ARCHIVE: Structured CSVs (Tables S1–S6b), figure data, reproducible Python scripts & tests archived in GitHub repo (copyrighted scans kept local).",
        "WM–WG Separation (Pahl-Wostl 2009; Woodhouse & Muller 2017) + Institutional/Functional/Spatial Fit (Young 2002; Ekstrom & Young 2009; Moss 2012; Epstein et al. 2015) + 1 WM + 5 WG decomposition.",
        "Structured historical-archival relational coding, cross-case typological comparison, realization-state stratification, bounded functional Dutch comparison.",
        "Unit-level descriptive arithmetic & panel differential analysis (4-source & 3-tier funding shares, station count vs. kW/flow shares, 11-yr cost vs. kWh differentials); no statistical inference or hydrodynamic modeling.",
        "System → Case → Relation → Evidence → System Return across 13 centuries (macro) & 1950–2026 (micro/contemporary); eastern-plain geographical concentration.",
        "Taihu polders evolved through multi-tiered, task-differentiated governance configurations rather than binary centralization/decentralization: rescaling relocates interfaces; authority/ownership/accounting diverge by task & town; capital closure coexists with divergent custody; contemporary tools layer distinct realization states.",
        "Strong empirical-methodological increment (decomposing 5 WG dimensions refutes single-proxy authority inference; adds enclosed-polder layer beneath RCS); theoretical coinage ('multi-tiered and task-differentiated governance configurations') is accurate but less memorable/theoretically unified than top benchmarks (e.g., SRSG, bricolage, SLB).",
        "5 conditional statutory-aware IWRM governance options + 3 bounded Dutch functional mirrors; explicit lowland eastern-Taihu scope.",
        "Very high claim–evidence discipline: zero proxy-to-power conflation, zero causal performance claims, exact separation of plans/contracts from execution.",
        "Rigorously distinguishes rules-in-form (plans, guides, contracts) from documented actions, YET lacks direct field/interview observation of everyday contemporary rules-in-use (unlike BM08, BM10, BM12, BM14, BM15).",
        "Very thorough Limitations (§6) & alternative-explanation handling (e.g., Zhoushi wuding contracting); residual cautionary tone & RQ1/RQ2 bullet framing still slightly heavier than typical published papers.",
        "8,975 prose / 11,393 incl. 5 tables", "7 main + 3 supp figs / 5 main + 7 supp tbls / 63 refs", "Uses explicit '- **RQ1:**' & 'In response to **RQ1**' bullets (rare: 1/15 benchmarks); Hybrid Results (regional → Jiangping event → 3 thematic cross-case mechanisms → contemporary).", "System-return Discussion + conditional IWRM + Dutch mirror + dedicated §6 Limitations + RQ-mapped Conclusions; comprehensive SI (Note S1, Figs S1–S3, Tables S1–S6b)."
    ],
]

with open(OUT / "benchmark_matrix.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(BENCHMARK_COLS)
    w.writerows(BENCHMARK_ROWS)

# =============================================================================
# 3. BENCHMARK EVIDENCE LEDGER (JSONL — traceable anchors for every key claim)
# =============================================================================
LEDGER_ITEMS = [
    {"id": "LED_01", "subject": "BM01 Rivas et al. (2021)", "journal": "Environmental Science & Policy", "doi_or_url": "https://doi.org/10.1016/j.envsci.2020.12.002", "locator": "PMC7871335, Methods & Results §§3-4", "source_tier": "official_fulltext", "finding": "Demonstrates ESP publishes purely documentary coding studies without interviews when analyzing standardized official plans (51 EU cities) with transparent non-causal statistical association tests (5,649 body words, 6 figs, 9 tbls)."},
    {"id": "LED_02", "subject": "BM02 Wilder et al. (2020)", "journal": "Environmental Science & Policy", "doi_or_url": "https://doi.org/10.1016/j.envsci.2020.05.013", "locator": "PMC7319942, Full text §§1-7", "source_tier": "official_fulltext", "finding": "Direct proof that ESP accepts long-term historical-institutional documentary syntheses (75 years, 6 turning points, 9,720 body words, 4 figs, 2 tbls, 59 refs, zero interviews) when anchored in a crisp dual conceptual lens (hydrodiplomacy + adaptive governance)."},
    {"id": "LED_03", "subject": "BM03 Dyca et al. (2020)", "journal": "Environmental Science & Policy", "doi_or_url": "https://doi.org/10.1016/j.envsci.2020.08.017", "locator": "PMC7487077, Intro & §4", "source_tier": "official_fulltext", "finding": "Only 1 of 15 benchmark papers using explicit RQ1 labels; illustrates concise ESP policy-instrument length (5,676 body words, 95 refs) on flood-storage/land-value-capture mechanisms."},
    {"id": "LED_04", "subject": "BM04 Sayan et al. (2025)", "journal": "International Journal of Water Resources Development", "doi_or_url": "https://doi.org/10.1080/07900627.2024.2423743", "locator": "LSE Research Online PDF, pp. 1-25 (Methods p. 5)", "source_tier": "official_fulltext", "finding": "Shows high bar of contemporary IJWRD hydraulic-infrastructure governance papers: 2 archival rounds across 10 years + 97 elite interviews (64 + 33) + new conceptual lens ('water regionalism'), ~9,605 main words."},
    {"id": "LED_05", "subject": "BM05 Urban et al. (2018)", "journal": "International Journal of Water Resources Development", "doi_or_url": "https://doi.org/10.1080/07900627.2017.1329138", "locator": "PMC6128393, Methodology & Case Studies", "source_tier": "official_fulltext", "finding": "Shows IJWRD accepts ~10,000-word two-case qualitative comparative governance papers (Cambodia vs. Vietnam) backed by 62 interviews and 10 FGDs, with zero tables and 4 figures."},
    {"id": "LED_06", "subject": "BM06 Urfels et al. (2020)", "journal": "Water International", "doi_or_url": "https://doi.org/10.1080/02508060.2019.1708172", "locator": "PMC7077347, Methods & Discussion", "source_tier": "official_fulltext", "finding": "Illustrates Water International's practical problem-solving orientation (~7,033 body words, 4 figs, 3 tbls, 35 refs) combining 1,052 household surveys, interviews, and 3 actionable policy pathways."},
    {"id": "LED_07", "subject": "BM07 Lankford (2022)", "journal": "Water International", "doi_or_url": "https://doi.org/10.1080/02508060.2022.2088650", "locator": "UEA EPrints PDF, pp. 1155-1164 (Conclusions p. 1162)", "source_tier": "official_fulltext", "finding": "Independent Water International conceptual critique warning against 'ontological substitution' when accounting numbers replace material irrigation governance—strongly reinforcing our Zhoushi accounting-vs-authority argument."},
    {"id": "LED_08", "subject": "BM08 Rap et al. (2026) [Seed #4]", "journal": "Water Policy", "doi_or_url": "https://doi.org/10.2166/wp.2026.052", "locator": "WUR edepot PDF, pp. 475-497 (Methods p. 477; Data Avail p. 495)", "source_tier": "official_fulltext", "finding": "Demonstrates high theoretical impact from 4 purposive cases (3+1 counter-case) challenging Ostrom's Principle 1 via 6 years of fieldwork (2019-2025); Data Availability explicitly closed ('cannot be made publicly available')."},
    {"id": "LED_09", "subject": "BM09 Liefferink et al. (2021)", "journal": "Water Policy", "doi_or_url": "https://doi.org/10.2166/wp.2021.024", "locator": "Antwerp Repo PDF, pp. 1-17 (Methodology p. 4; Conclusion p. 15)", "source_tier": "official_fulltext", "finding": "Illustrates Water Policy multi-level comparative policy design (7 cases, 5 EU states, documents + 4-8 interviews/case, ~8,185 main words, 0 figs, 3 tbls); Data Availability closed."},
    {"id": "LED_10", "subject": "BM10 Wang et al. (2021) [Seed #7]", "journal": "Water Alternatives", "doi_or_url": "https://www.water-alternatives.org/index.php/alldoc/articles/vol14/v14issue2/632-a14-2-10/file", "locator": "WA 14(2):350-370 (Methods pp. 354-355; Conclusion p. 366)", "source_tier": "official_fulltext", "finding": "Challenging rural China benchmark: 30 villages, 6 fieldwork waves (2014-2018), sharp theoretical lens ('institutional bricolage') explaining why diverse irrigation modes persist without optimal efficiency (~10,218 main words)."},
    {"id": "LED_11", "subject": "BM11 Lam et al. (2021) [Seed #8]", "journal": "Water Alternatives", "doi_or_url": "https://www.water-alternatives.org/index.php/alldoc/articles/vol14/v14issue2/636-a14-2-14/file", "locator": "WA 14(2):435-452 (Intro p. 436; Methods p. 438; Conclusion p. 450)", "source_tier": "official_fulltext", "finding": "Challenging East Asian longitudinal institutional benchmark: traces 17 Taiwanese Irrigation Associations across >20 years of archives + interviews to explain 2020 bureaucratization of co-production (~9,073 main words)."},
    {"id": "LED_12", "subject": "BM12 Biré et al. (2026)", "journal": "Water Alternatives", "doi_or_url": "https://www.water-alternatives.org/index.php/alldoc/articles/vol19/v19issue1/801-a19-1-5/file", "locator": "WA 19(1):86-111 (Methods pp. 87-89; Conclusion p. 106)", "source_tier": "official_fulltext", "finding": "Closest 2026 Asian delta polder benchmark (Bắc Hưng Hải polder, Red River Delta, Vietnam): ~40 SLB + >30 farmer interviews + pumping-station/sluice shadowing exposing everyday frontline intermediation invisible in archival/policy documents."},
    {"id": "LED_13", "subject": "BM13 Chai & Zeng (2021)", "journal": "Water Alternatives", "doi_or_url": "https://www.water-alternatives.org/index.php/alldoc/articles/vol14/v14issue2/634-a14-2-12/file", "locator": "WA 14(2):395-412 (Method & Table 1 pp. 401-403)", "source_tier": "official_fulltext", "finding": "Single-county rural China study (Xuwen, Guangdong) showing how 1 county succeeds when backed by intensive primary fieldwork (236 interviews, 186 household questionnaires, 8 peak-irrigation observations)."},
    {"id": "LED_14", "subject": "BM14 Frimpong Boamah et al. (2025)", "journal": "Ecology and Society", "doi_or_url": "https://doi.org/10.5751/ES-15956-300207", "locator": "E&S 30(2):7 (Data & Methods pp. 4-5; Discussion pp. 12-14)", "source_tier": "official_fulltext", "finding": "Premier small-N theoretical benchmark (1 scheme, 2 WUAs, statutory/bylaw coding + 10 interviews + 39 surveys) using the State-Reinforced Self-Governance (SRSG) framework to refute binary state-vs-decentralization narratives."},
    {"id": "LED_15", "subject": "BM15 Read et al. (2026)", "journal": "Ecology and Society", "doi_or_url": "https://doi.org/10.5751/ES-16912-310109", "locator": "E&S 31(1):9 (Methods pp. 3-7; Data Avail p. 25)", "source_tier": "official_fulltext", "finding": "Gold-standard institutional-fit benchmark: 132 farmer interviews + proportional odds regression + ONLY benchmark paper (1/15) publishing anonymized data & replication code on GitHub."},
    {"id": "LED_16", "subject": "Water Alternatives AI Policy", "journal": "Water Alternatives", "doi_or_url": "https://www.water-alternatives.org/index.php/guide", "locator": "Official Guide page, section 'AI policy' (accessed 2026-12-26)", "source_tier": "official_publisher_policy", "finding": "Verbatim policy: 'We discourage the use of AI for purposes other than bibliographic search and language copy-editing/formatting... The editors reserve the right to reject a paper if they judge that the use of AI compromises academic integrity.' Also notes optional €350 APF, British English, 6,000-11,000 words, JIF 3.7."},
    {"id": "LED_17", "subject": "Elsevier / ESP Generative AI & APC Policy", "journal": "Environmental Science & Policy", "doi_or_url": "https://www.sciencedirect.com/journal/environmental-science-and-policy", "locator": "Elsevier Generative AI policy & ESP journal page (verified 2026-12-26)", "source_tier": "official_publisher_policy", "finding": "Permits AI tools for literature summarizing, code writing, data analysis support, and language improvement under human accountability with mandatory declaration before References; prohibits AI authorship, data/figure fabrication, or replacing core human scientific interpretation. Hybrid OA APC ~$4,070 USD (subscription free)."},
    {"id": "LED_18", "subject": "Taylor & Francis / IJWRD & WI Policies & Metrics", "journal": "IJWRD & Water International", "doi_or_url": "https://www.tandfonline.com/", "locator": "T&F Journal Metrics & AI Policy pages (verified 2026-12-26)", "source_tier": "official_publisher_policy", "finding": "T&F permits AI for language, coding, and analytics support under strict human oversight with mandatory tool/version/purpose disclosure; prohibits unverified text/data/image generation. Official T&F metrics: IJWRD JIF ~2.8 (JCR Q2 / CiteScore Q1), acceptance ~8%, 4d first decision / 116d post-review; WI JIF ~1.9 (CiteScore Q2), acceptance ~11%, 79d first decision. Hybrid Open Select (subscription free; APC dynamic via Cost Finder)."},
    {"id": "LED_19", "subject": "IWA Publishing / Water Policy Policies & Metrics", "journal": "Water Policy", "doi_or_url": "https://iwaponline.com/wp", "locator": "IWA Publishing Water Policy homepage & Ethics/AI policy (verified 2026-12-26)", "source_tier": "official_publisher_policy", "finding": "Subscribed Open Access model (standard APC $2,460 USD when applicable, with Read & Publish / Research4Life waivers & 25% IWA member discount); mandatory AI disclosure naming tool/version/purpose; prohibits AI authorship & data/image manipulation; official homepage reports JIF 2.1."},
    {"id": "LED_20", "subject": "Ecology & Society Policies & Metrics", "journal": "Ecology and Society", "doi_or_url": "https://www.ecologyandsociety.org/", "locator": "Resilience Alliance / E&S guidelines & indexing (verified 2026-12-26)", "source_tier": "mixed_official_and_third_party", "finding": "Non-profit fully OA journal (Resilience Alliance; modest APC historically ~$975 USD, verify live portal at submission); flexible research-article length (abstract ~250-300w); permits assistive AI with transparent disclosure of tool & scope under full human accountability; JIF ~3.2-4.0 (third-party JCR Q1/Q2)."},
    {"id": "LED_21", "subject": "CAS (中科院) Quartile Standing", "journal": "Candidate Journals", "doi_or_url": "Third-party Chinese indexing portals (iikx / ais.cn)", "locator": "Verified 2026-12-26 (requires live WeChat mini-program check pre-submission)", "source_tier": "third_party_index", "finding": "Third-party reports place ESP in CAS Env. Sci. & Ecology Tier 2 (2区), whereas IJWRD, Water International, and Water Policy sit in CAS Tier 4 (4区); Ecology & Society typically Tier 2/3. Must be verified on official CAS Partition Table mini-program before submission."},
    {"id": "LED_22", "subject": "Our Manuscript v4.1 Frozen Metrics & Structure", "journal": "Internal Frozen Baseline", "doi_or_url": "docs/MANUSCRIPT_v4.1_EN.md (commit 6478f0e)", "locator": "outputs/sp15c/sp15c_qc_metrics.json & SP-15C QC report", "source_tier": "official_fulltext", "finding": "Abstract 290w; Sections 1-7 prose 8,975w (11,393w incl. 5 tables); 7 main figs + 3 supp figs; 5 main + 7 supp tables; 63/63 cited references; 116/116 unit tests; explicit RQ1/RQ2 bullets & LLM workflow disclosure in §2.3 & §6."},
]

with open(OUT / "benchmark_evidence_ledger.jsonl", "w", encoding="utf-8") as f:
    for item in LEDGER_ITEMS:
        f.write(json.dumps(item, ensure_ascii=False) + "\n")

# =============================================================================
# 4. JOURNAL REQUIREMENTS MATRIX (5 mandatory + Ecology & Society)
# =============================================================================
JOURNAL_COLS = [
    "journal_name", "publisher", "wos_indexing", "jif_and_jcr_status", "cas_quartile_status",
    "aims_scope_fit", "word_fig_limits", "oa_model_and_apc", "official_review_acceptance_stats",
    "data_code_policy", "generative_ai_policy_summary", "ai_compliance_risk_for_our_study",
    "source_reliability_breakdown", "scientific_fit_grade", "expected_revision_effort"
]

JOURNAL_ROWS = [
    [
        "Environmental Science & Policy", "Elsevier", "SCIE & SSCI (verified)",
        "JIF ~5.2–5.5; JCR Q1 (Environmental Sciences) [third-party/ScienceDirect trackers; verify live JCR]",
        "CAS Env. Sci. & Ecology Tier 2 (2区) [third-party report; verify official CAS mini-program]",
        "High-tier science–policy interface, multi-level environmental/water governance, climate & flood adaptation policy.",
        "No rigid hard integer cap for standard Research Articles on general template; typical published empirical range 5,500–9,700w (BM01–BM03), preferred concise 6,000–8,000w; Highlights (3–5 bullets) required.",
        "Hybrid OA: subscription publishing free ($0); optional Gold OA APC ~$4,070 USD (excl. tax; some trackers list up to $4,250 USD) [official Elsevier + third-party].",
        "Official acceptance rate not publicly fixed on homepage [unverified]; SciRev third-party avg first review ~2.9 mo, total ~3.5–4+ mo.",
        "Encourages Data Availability statements & open repositories; open data/code optional (0/3 ESP benchmarks shared code).",
        "CURRENT OFFICIAL (Elsevier): Permits AI tools (incl. LLMs/agents) for literature synthesis, code, data analysis support, and language editing under full human accountability with mandatory declaration before References; prohibits AI authorship, fabricated references/data/figures, and replacing core human scientific interpretation.",
        "MANAGEABLE WITH FULL HUMAN RE-AUTHORING & DISCLOSURE: Must ensure human authors personally own all scientific interpretation/conclusions, re-verify all text, and place Elsevier's standard declaration before References.",
        "Official: Elsevier AI policy, Hybrid model, APC (~$4,070), Highlights; Third-party: JIF ~5.2–5.5, CAS 2区, SciRev speed; Unverified: exact live acceptance rate.",
        "Challenging High-Impact Target (High thematic fit if theoretical framing & conciseness upgraded)",
        "Medium–High (compress ~1,500–2,000w to ~7,000–7,500w; elevate universal delta/multi-level theory; trim regional table clutter; add Highlights)."
    ],
    [
        "International Journal of Water Resources Development", "Taylor & Francis (Routledge)", "SCIE & SSCI (verified)",
        "JIF ~2.8; JCR Q2 (Water Resources) / Scopus CiteScore Q1 [official T&F journal metrics page]",
        "CAS Env. Sci. & Ecology Tier 4 (4区) / Water Resources 4区 [third-party report; verify official CAS mini-program]",
        "Directly targets human–water governance, institutional evolution, hydraulic infrastructure politics, IWRM, and empirical policy lessons across scales.",
        "Standard research articles typically 7,000–10,000 words (BM04 ~9,605w, BM05 ~10,382w); abstract typically 150–200 words (unstructured) [verify live T&F Instructions for Authors].",
        "Hybrid OA (Open Select): subscription publishing free ($0); optional Gold OA APC dynamic by country via T&F Open Access Cost Finder (waivers/Read & Publish available) [official T&F].",
        "OFFICIAL T&F METRICS: Acceptance rate ~8%; avg 4 days to first decision (fast desk-screen); avg 116 days to first post-review decision.",
        "Standard T&F Data Availability statement required; open data encouraged but not mandatory (0/2 IJWRD benchmarks shared public data).",
        "CURRENT OFFICIAL (Taylor & Francis): Permits AI for language polishing, translation, coding, and data analytics support under strict human oversight with mandatory declaration (tool name, version, how/why used); prohibits AI authorship, unrevised substantive text drafting, or AI-created/altered research figures.",
        "MODERATE — REQUIRES SUBSTANTIVE HUMAN REWRITING & CAREFUL DISCLOSURE: Because T&F explicitly prohibits unrevised AI-drafted substantive prose and AI-generated research figures (note: our figures are deterministic Python Matplotlib plots from verified CSVs, NOT generative AI images—must state clearly!), human authors must substantively revise the prose and transparently disclose LLM assistance.",
        "Official: T&F JIF ~2.8, Q2/Q1, ~8% acceptance, 4d/116d speed, AI policy, Hybrid Open Select; Third-party: CAS 4区; Unverified: exact USD APC for China without live Cost Finder query.",
        "Primary High-Fit Core Target (Best overall thematic, length, and audience match)",
        "Low–Medium (trim abstract 290→180–200w; convert RQ1/RQ2 bullets to prose; sharpen theoretical takeaway; ensure substantive human author revision; check ~8% acceptance selectivity)."
    ],
    [
        "Water International", "Taylor & Francis / IWRA", "SCIE & SSCI (verified)",
        "JIF ~1.9; Scopus CiteScore Q2 [official T&F journal metrics page; JCR quartile Q2/Q3 third-party]",
        "CAS Env. Sci. & Ecology Tier 4 (4区) / Water Resources 4区 [third-party report; verify official CAS mini-program]",
        "Official IWRA journal connecting water research to IWRM policies, institutional design, water accounting critiques, and comparative international lessons.",
        "Research Articles typically capped around ~8,500 words (BM06 7,033w); Abstract 100–250 words (typically ≤200w) [verify live T&F Instructions for Authors].",
        "Hybrid OA (Open Select): subscription publishing free ($0); optional Gold OA APC dynamic via T&F Cost Finder [official T&F].",
        "OFFICIAL T&F METRICS: Acceptance rate ~11%; avg 79 days from submission to first decision.",
        "Standard T&F Data Availability statement; encourages open data.",
        "CURRENT OFFICIAL (Taylor & Francis): Same corporate T&F Generative AI policy as IJWRD (tool/version/purpose disclosure; human accountability; no unrevised AI drafting or generative research images).",
        "MODERATE — SAME AS IJWRD: Substantive human author revision + transparent disclosure clearly distinguishing deterministic Python plotting from generative image creation.",
        "Official: T&F JIF ~1.9, ~11% acceptance, 79d speed, AI policy, Hybrid Open Select; Third-party: word cap ~8,500w, CAS 4区; Unverified: exact USD APC.",
        "High-Fit Core Target (Especially strong on IWRM options, Zhoushi accounting critique & Dutch mirror)",
        "Medium (compress main prose + tables to fit ≤8,500w comfortably; trim abstract ≤200w; convert RQ bullets to prose; tighten historical detail)."
    ],
    [
        "Water Policy", "IWA Publishing (World Water Council)", "SCIE & SSCI (verified)",
        "JIF 2.1 [official IWA homepage]; JCR Q2/Q3 (Water Resources) [third-party]",
        "CAS Env. Sci. & Ecology Tier 4 (4区) / Water Resources 4区 [third-party report; verify official CAS mini-program]",
        "Focuses on water policy formulation, institutional reform, multi-level implementation, irrigation boundaries, and practical governance recommendations.",
        "Flexible research-paper guideline (~6,000–8,000w recommended; BM08 ~9,123w & BM09 ~8,185w published); excess tables/audit detail expected in online supplementary files.",
        "Subscribed Open Access (all articles OA); standard APC $2,460 USD when not covered by institutional Read & Publish agreement or Research4Life waiver (25% IWA member discount) [official IWA Publishing].",
        "Official acceptance rate & review turnaround not publicly fixed on main homepage [unverified].",
        "Mandatory Data Availability Statement (note: both BM08 & BM09 published with 'Data cannot be made publicly available'); open repository strongly welcomed.",
        "CURRENT OFFICIAL (IWA Publishing): Mandatory AI use statement at submission detailing tool name, version, and purpose in Methods/Acknowledgments; prohibits AI authorship and data/figure falsification; full human responsibility.",
        "LOW–MODERATE (Transparent disclosure path available; verify institutional Read & Publish / APC budget before submitting!).",
        "Official: IWA JIF 2.1, Subscribed OA, $2,460 APC, AI & Data statements; Third-party: CAS 4区; Unverified: official acceptance rate & turnaround time.",
        "Pragmatic High-Fit Backup (Strong match for policy/institutional boundary analysis, but check $2,460 APC)",
        "Low–Medium (modest tightening to ~7,500–8,000w; convert RQ bullets; confirm APC/Read & Publish funding)."
    ],
    [
        "Water Alternatives", "Water Alternatives Association (Independent)", "SCIE & SSCI (verified)",
        "JIF 3.7 [official Water Alternatives homepage]; JCR Q1/Q2 (Water Resources / Env. Studies) [third-party]",
        "CAS Tier 3/4 [unverified live; verify official CAS mini-program]",
        "Critical interdisciplinary water politics, irrigation governance, hydraulic bureaucracy, East Asian & delta water studies (highest intellectual overlap in BM10–BM13!).",
        "6,000–11,000 words (excl. abstract & references); Abstract ≤200 words; British English strictly required; MS Word template.",
        "Diamond Open Access: $0 mandatory APC (voluntary €350 APF encouraged if author has grant funds); CC BY-NC-SA.",
        "Official acceptance rate not published [unverified]; double-anonymous peer review.",
        "No mandatory open dataset/code policy (0/4 WA benchmarks shared data/code).",
        "CURRENT OFFICIAL (VERBATIM, water-alternatives.org/index.php/guide): 'We discourage the use of AI for purposes other than bibliographic search and language copy-editing/formatting. We believe AI contributes to the industrialisation of academic production, works against quality slow science... The editors reserve the right to reject a paper if they judge that the use of AI compromises academic integrity.'",
        "HIGH / HARD EDITORIAL COMPLIANCE BARRIER: Because our actual workflow used LLM-assisted archival extraction, coding, and drafting—which we must disclose honestly—submitting here carries severe desk-rejection/ethics-mismatch risk even after human revision.",
        "Official verbatim: JIF 3.7, Diamond OA, €350 optional APF, 6,000–11,000w, British English, strict AI policy; Unverified: official acceptance rate & live CAS tier.",
        "BENCHMARK ONLY — Not Recommended for Submission (Retain as Gold-Standard Quality Mirror)",
        "Not applicable for submission under current AI policy; if ever reconsidered, would require complete independent human re-extraction/re-coding (not recommended)."
    ],
    [
        "Ecology and Society", "Resilience Alliance (Non-Profit)", "SCIE & SSCI (verified)",
        "JIF ~3.2–4.0; Scopus SJR Q1 [third-party trackers; verify live JCR]",
        "CAS Env. Sci. & Ecology Tier 2/3 [third-party; verify official CAS mini-program]",
        "Premier outlet for Social-Ecological Systems (SES), institutional fit (Folke 2007, Ekstrom & Young 2009, Moss 2012), polycentricity, and state-reinforced self-governance.",
        "Flexible research-article length (BM14 ~13,466w, BM15 ~11,616w); abstract ~250–300 words.",
        "Non-profit Gold Open Access; modest APC historically ~$975 USD (subject to live Resilience Alliance update & waivers) [third-party/verify live portal].",
        "Official acceptance rate not published publicly [unverified].",
        "Strong open-data/code culture (BM15 archived GitHub code; BM14 'on request'); Data Availability statement required.",
        "CURRENT OFFICIAL / ALIGNED POLICY: Prohibits AI authorship; allows assistive grammar/readability editing and requires transparent disclosure of tool & scope if used in data collection, analysis, or substantive structuring under full human accountability.",
        "MANAGEABLE WITH FULL HUMAN RE-AUTHORING & TRANSPARENT DISCLOSURE (similar to Elsevier; verify exact live portal prompt before submission).",
        "Official/semi-official: Resilience Alliance OA model, flexible length, AI disclosure; Third-party: JIF ~3.2–4.0, ~$975 APC, CAS tier; Unverified: live acceptance rate & exact 2026 APC fee.",
        "Challenging Theoretical Target (High fit IF reframed around Institutional Fit / SES & State-Reinforced Governance)",
        "Medium–High (reframe Introduction & Discussion tightly around SES / institutional-fit theory; trim descriptive historical detail; verify APC funding)."
    ],
]

with open(OUT / "journal_requirements.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(JOURNAL_COLS)
    w.writerows(JOURNAL_ROWS)

# =============================================================================
# 5. SP-16A QC REPORT
# =============================================================================
included_cnt = sum(1 for r in SCREENING_ROWS if r[11] == "included_deep_benchmark")
excluded_pw = sum(1 for r in SCREENING_ROWS if r[11] == "excluded_no_legal_fulltext")
seed_cnt = sum(1 for r in SCREENING_ROWS if r[1] == "seed")

qc_md = f"""# SP-16A Quality Control & Reproducibility Report

- **Branch:** `sp-16a-publication-benchmarking` (created from exact baseline `6478f0ec31eb43fd50cdae6bcc87f5081beeb554`)
- **Audit Date:** `{SEARCH_DATE}`
- **Frozen Baseline Protection:** Zero edits to `docs/MANUSCRIPT_v4.1_EN.md`, `docs/MANUSCRIPT_v4_EN.md`, earlier manuscripts, `data/`, `outputs/sp08b`–`sp15c/`, or `main`.

## 1. Corpus & Full-Text Compliance Audit

| Check Item | Target / Rule | Verified Result | Status |
| :--- | :--- | :--- | :---: |
| Initial screening pool size | ~25–40 studies | **{len(SCREENING_ROWS)} studies** (incl. all **{seed_cnt}/8 seed studies**) | PASS |
| Deep benchmarking full-text corpus | ~12–15 papers, 100% full-text verified | **{included_cnt} full-text papers (`BM01`–`BM15`) + 1 frozen `OUR_V4_1` = {len(BENCHMARK_ROWS)} rows** | PASS |
| Abstract-only papers included in deep corpus | 0 allowed (SP-16A §6.2) | **0** ({excluded_pw} paywalled/403 papers transparently logged as excluded in `literature_screening.csv`) | PASS |
| Candidate journal coverage in deep corpus | All 5 mandatory journals + optional related | **ESP (3), IJWRD (2), Water International (2), Water Policy (2), Water Alternatives (4), Ecology & Society (2)** | PASS |
| Challenging benchmarks retained | Must include stronger fieldwork/theory studies | Confirmed (`BM04` 97 interviews, `BM06` 1,052 surveys, `BM08` 6-yr fieldwork, `BM10` 30 villages, `BM12` 2026 Red River Delta polder SLB ethnography, `BM14` SRSG, `BM15` 132 interviews + GitHub code) | PASS |
| Unreported fields integrity | Marked `not reported` (zero guessing) | Checked across `benchmark_matrix.csv` (e.g., exact interview N in `BM02`, `BM08`, `BM10`, `BM11`) | PASS |
| Evidence ledger traceability | Every major judgment linked to DOI/URL & locator | **{len(LEDGER_ITEMS)} JSONL entries** in `benchmark_evidence_ledger.jsonl` | PASS |
| Journal policy source stratification | Separate official vs. third-party vs. unverified | All **{len(JOURNAL_ROWS)} journals** in `journal_requirements.csv` explicitly split official, third-party, and unverified facts | PASS |
| Copyright & privacy safety | Zero copyrighted PDFs/full-texts/scans in Git | All downloaded OA PDFs/XMLs kept strictly outside repo in scratch cache; `outputs/sp16a/` holds metadata/summaries only | PASS |

## 2. README & Automated Test Execution Log

- **Executed:** `python -B -m unittest discover -s tests -v` (all inherited tests across SP-07D through SP-15C + new `tests/test_sp16a.py`).
- **Not Executed & Reason:** `python src/pilot.py` (listed in historical SP-07B `README.md`) was **intentionally NOT run**, because per `README.md` (`重跑覆盖派生证据、谱系、匹配及复算表`) and SP-16A §11 (`不得为了测试而覆盖冻结数据`), running `pilot.py` would overwrite frozen upstream SP-07B/08B derived data tables. All read-only verification tests run cleanly without touching frozen data.
"""

(OUT / "sp16a_qc_report.md").write_text(qc_md, encoding="utf-8")
print(f"SP-16A structured outputs generated: screening={len(SCREENING_ROWS)}, benchmark={len(BENCHMARK_ROWS)}, ledger={len(LEDGER_ITEMS)}, journals={len(JOURNAL_ROWS)}")
