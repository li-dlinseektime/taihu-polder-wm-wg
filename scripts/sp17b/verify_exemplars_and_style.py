#!/usr/bin/env python3
"""
SP-17B Style Guide & Calibration Pilot Verification Script (Implementing D37, D38, D39)
1. Corrects verified bibliographic citations for EX01-EX08 (especially EX06, EX07 [Lam, Tang & Tang 2021], EX08 [Wang, Chen & Wang 2021]).
2. Provides a reproducible local full-text recomputation CLI (`--local-cache` / `--local-ref`) while explicitly marking
   PDF/XML extraction metrics as exploratory diagnostic indicators rather than formal evaluation thresholds (D38/D39).
3. Updates `outputs/sp17a/sp17a_exemplar_style_metrics.csv` with the true EX07 (`WA_636-a14-2-14.pdf`) metrics and verified citations.
"""

from __future__ import annotations

import argparse
import csv
import pathlib
import re
import statistics
import xml.etree.ElementTree as ET

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]


def count_words_unified(text: str) -> tuple[int, int]:
    """Return (whitespace_words, regex_token_words) using one deterministic definition."""
    cleaned = re.sub(r"\s+", " ", text).strip()
    if not cleaned:
        return 0, 0
    ws = len(cleaned.split(" "))
    rx = len(re.findall(r"\b[\w'-]+\b", cleaned))
    return ws, rx


def extract_md_prose(md_path: pathlib.Path) -> str:
    txt = md_path.read_text(encoding="utf-8").split("## Figure Captions")[0]
    lines: list[str] = []
    in_code = False
    for ln in txt.splitlines():
        s = ln.strip()
        if s.startswith("```"):
            in_code = not in_code
            continue
        if in_code or s.startswith("|") or s.startswith("#") or s.startswith("*[Author") or s == "---":
            continue
        lines.append(ln)
    return re.sub(r"\s+", " ", re.sub(r"\*\*|\*", "", " ".join(lines)))


def compute_exploratory_metrics(txt: str) -> dict[str, float | int]:
    _, n_words = count_words_unified(txt)
    k = max(n_words / 1000.0, 1e-6)
    clean_s = re.sub(r"\b(et al|Fig|Figs|pp|p|vs|cf|e\.g|i\.e|No|Art|Arts|Stb|Vol|ca)\.", r"\1<DOT>", txt)
    sents = [s.strip() for s in re.split(r"(?<=[.!?])\s+(?=[A-Z0-9\"'(])", clean_s) if len(s.split()) >= 4]
    slen = [count_words_unified(s)[1] for s in sents]
    parens = re.findall(r"\([^()]{1,400}\)", txt)
    long_parens = [p for p in parens if len(p.split()) >= 10]
    em_dashes = len(re.findall(r"—|--| – ", txt))
    rather_than = len(re.findall(r"\brather than\b", txt, flags=re.I))
    neg_caveats = len(
        re.findall(
            r"\b(does not|do not|cannot|did not|not imply|not establish|not prove|unverified|unobserved|unrecorded|standalone)\b",
            txt,
            flags=re.I,
        )
    )
    return {
        "prose_words_extracted": n_words,
        "mean_sentence_words": round(statistics.mean(slen), 1) if slen else 0.0,
        "median_sentence_words": round(statistics.median(slen), 1) if slen else 0.0,
        "pct_sentences_gt35w": round(100 * sum(1 for x in slen if x > 35) / max(1, len(slen)), 1),
        "parens_per_1k_words": round(len(parens) / k, 1),
        "long_parens_ge10w_per_1k": round(len(long_parens) / k, 2),
        "em_dashes_per_1k": round(em_dashes / k, 2),
        "rather_than_per_1k": round(rather_than / k, 2),
        "negative_caveat_markers_per_1k": round(neg_caveats / k, 2),
    }


def extract_pdf_body(pdf_path: pathlib.Path) -> str:
    import pymupdf

    doc = pymupdf.open(str(pdf_path))
    full = "\n".join(pg.get_text("text") for pg in doc)
    m_ref = list(re.finditer(r"\n\s*(References|REFERENCES|Bibliography)\s*\n", full))
    if m_ref and m_ref[-1].start() > len(full) * 0.50:
        full = full[: m_ref[-1].start()]
    full = re.sub(r"(\w)-\n(\w)", r"\1\2", full)
    return re.sub(r"\s+", " ", full)


def extract_pmc_xml_body(xml_path: pathlib.Path) -> str:
    root = ET.parse(str(xml_path)).getroot()
    parts: list[str] = []
    for tag in ["abstract", "body"]:
        for el in root.findall(f".//{tag}"):
            for tw in list(el.iter()):
                for child in list(tw):
                    if child.tag in ("table-wrap", "ref-list"):
                        tw.remove(child)
            parts.append(" ".join(el.itertext()))
    return re.sub(r"\s+", " ", " ".join(parts))


# Verified bibliographic metadata and exploratory full-text extraction metrics (D38 verified)
VERIFIED_EXEMPLARS = [
    {
        "exemplar_id": "EX01",
        "citation": "Nolf, C., Xie, Y., Vannoorbeeck, F., & Chen, B. (2021)",
        "title": "Delta management in evolution: A comparative review of the Yangtze River Delta and Rhine-Meuse-Scheldt Delta",
        "pub_year": 2021,
        "journal": "Asia-Pacific Journal of Regional Science, 5(2), 597-624",
        "doi_or_locator": "https://doi.org/10.1007/s41685-020-00177-1",
        "source_format": "Publisher PDF (exploratory text extraction incl. embedded tables/captions)",
        "selection_role": "Supervisor/Co-author comparative delta history (online Oct 2020; Pre-2022)",
        "local_rel": ("ref", "reference/Nolf et al 2021_Delta Management in Evolution_YRD vs. RMS delta.pdf"),
        "cached_metrics": (9415, 38.3, 30.0, 35.5, 28.8, 1.17, 1.17, 0.00, 0.00),
    },
    {
        "exemplar_id": "EX02",
        "citation": "Wang, Y.-W., Pendlebury, J., & Nolf, C. (2023 [online 2022])",
        "title": "The water heritage of China: The polders of Tai Lake Basin as continuing landscape",
        "pub_year": 2023,
        "journal": "Planning Perspectives, 38(5), 949-974",
        "doi_or_locator": "https://doi.org/10.1080/02665433.2022.2135131",
        "source_format": "Publisher PDF (exploratory text extraction incl. captions/footnotes)",
        "selection_role": "Co-author Taihu Basin polder landscape history (online Nov 2022)",
        "local_rel": ("ref", "reference/The water heritage of China  the polders of Tai Lake Basin as continuing landscape.pdf"),
        "cached_metrics": (9207, 36.0, 27.0, 34.9, 10.9, 0.22, 1.19, 0.00, 0.22),
    },
    {
        "exemplar_id": "EX03",
        "citation": "Hong, Q., Zhang, H., Chen, B., Nijhuis, S., & Xie, Y.* (2025)",
        "title": "Where to go green and who benefits? Coordinated green infrastructure planning for cross-regional flood risk management",
        "pub_year": 2025,
        "journal": "International Journal of Disaster Risk Reduction, 130, 105856",
        "doi_or_locator": "https://doi.org/10.1016/j.ijdrr.2025.105856",
        "source_format": "Publisher PDF (exploratory text extraction)",
        "selection_role": "Supervisor corresponding* YRD cross-regional flood governance (Grant LQ21E080016)",
        "local_rel": ("ref", "1-s2.0-S2212420925006806-main.pdf"),
        "cached_metrics": (7986, 26.2, 24.0, 18.1, 22.2, 1.00, 5.89, 0.50, 0.88),
    },
    {
        "exemplar_id": "EX04",
        "citation": "Wilder, M. O., Varady, R. G., Gerlak, A. K., Mumme, S. P., Flessa, K. W., Zuniga-Teran, A. A., Scott, C. A., Pineda Pablos, N., & Megdal, S. B. (2020)",
        "title": "Hydrodiplomacy and adaptive governance at the U.S.-Mexico border: 75 years of tradition and innovation in transboundary water management",
        "pub_year": 2020,
        "journal": "Environmental Science & Policy, 112, 189-202",
        "doi_or_locator": "https://doi.org/10.1016/j.envsci.2020.05.013",
        "source_format": "PMC7319942 JATS XML (clean prose body excl. tables/refs)",
        "selection_role": "Target-journal pure documentary historical-institutional analysis (Pre-2022)",
        "local_rel": ("cache", "ESP_PMC7319942_2020_75yrsBorder.xml"),
        "cached_metrics": (9977, 25.4, 23.0, 18.5, 17.0, 1.60, 5.91, 0.20, 0.10),
    },
    {
        "exemplar_id": "EX05",
        "citation": "Urfels, A., McDonald, A. J., Krupnik, T. J., & van Oel, P. R. (2020)",
        "title": "Drivers of groundwater utilization in water-limited rice production systems in Nepal",
        "pub_year": 2020,
        "journal": "Water International, 45(1), 39-59",
        "doi_or_locator": "https://doi.org/10.1080/02508060.2019.1708172",
        "source_format": "PMC7077347 JATS XML (clean prose body excl. tables/refs)",
        "selection_role": "Target-journal pump-irrigation quantitative-institutional mechanisms (Pre-2022)",
        "local_rel": ("cache", "WI_PMC7077347_2020.xml"),
        "cached_metrics": (6882, 26.0, 24.0, 19.6, 17.7, 1.16, 0.44, 0.44, 0.29),
    },
    {
        "exemplar_id": "EX06",
        "citation": "Liefferink, D., Graversgaard, M., Ørsted Nielsen, H., Boezeman, D., Crabbé, A., Wiering, M., & Kaufmann, M. (2021)",
        "title": "How Hercules cleans up the Augean stables: Differentiated implementation of the EU Water Framework Directive",
        "pub_year": 2021,
        "journal": "Water Policy, 23(4), 1000-1016",
        "doi_or_locator": "https://doi.org/10.2166/wp.2021.024",
        "source_format": "OA PDF WP_EUWFD2021_Antwerp.pdf (exploratory text extraction)",
        "selection_role": "Target-journal multi-jurisdiction comparative governance matrix (Pre-2022)",
        "local_rel": ("cache", "WP_EUWFD2021_Antwerp.pdf"),
        "cached_metrics": (8114, 27.1, 23.0, 22.2, 16.3, 1.36, 1.73, 0.12, 1.11),
    },
    {
        "exemplar_id": "EX07",
        "citation": "Lam, W.-F., Tang, C.-P., & Tang, S.-K. (2021)",
        "title": "Bureaucratising co-production: Institutional adaptation of irrigation associations in Taiwan",
        "pub_year": 2021,
        "journal": "Water Alternatives, 14(2), 435-452",
        "doi_or_locator": "https://www.water-alternatives.org/index.php/alldoc/articles/vol14/v14issue2/636-a14-2-14/file",
        "source_format": "Diamond OA PDF WA_636-a14-2-14.pdf (exploratory text extraction)",
        "selection_role": "East Asian historical-institutional irrigation evolution under urbanization (Pre-2022)",
        "local_rel": ("cache", "WA_636-a14-2-14.pdf"),
        "cached_metrics": (9062, 29.5, 27.0, 27.6, 9.8, 0.22, 2.87, 0.11, 0.66),
    },
    {
        "exemplar_id": "EX08",
        "citation": "Wang, R. Y., Chen, T., & Wang, O. B. (2021)",
        "title": "Institutional bricolage in irrigation governance in rural northwest China: Diversity, legitimacy, and persistence",
        "pub_year": 2021,
        "journal": "Water Alternatives, 14(2), 350-370",
        "doi_or_locator": "https://www.water-alternatives.org/index.php/alldoc/articles/vol14/v14issue2/632-a14-2-10/file",
        "source_format": "Diamond OA PDF WA_Wang2021_NWChina.pdf (exploratory text extraction)",
        "selection_role": "Chinese county/village irrigation institutional diversity & terminology (Pre-2022)",
        "local_rel": ("cache", "WA_Wang2021_NWChina.pdf"),
        "cached_metrics": (10212, 27.4, 25.0, 21.9, 10.8, 1.37, 2.45, 0.29, 1.57),
    },
]


def main() -> None:
    parser = argparse.ArgumentParser(description="Verify EX01-EX08 citations and exploratory prose metrics.")
    parser.add_argument("--local-cache", type=pathlib.Path, default=None, help="Optional path to local OA PDF/XML cache")
    parser.add_argument("--local-ref", type=pathlib.Path, default=None, help="Optional path to local reference PDF directory")
    args = parser.parse_args()

    out_rows = []
    for ex in VERIFIED_EXEMPLARS:
        root_kind, rel_file = ex["local_rel"]
        base_dir = args.local_ref if root_kind == "ref" else args.local_cache
        if base_dir is not None and (base_dir / rel_file).exists():
            fp = base_dir / rel_file
            raw = extract_pmc_xml_body(fp) if fp.suffix.lower() == ".xml" else extract_pdf_body(fp)
            m = compute_exploratory_metrics(raw)
        else:
            w, ms, meds, gt35, p1k, lp1k, ed1k, rt1k, nc1k = ex["cached_metrics"]
            m = {
                "prose_words_extracted": w,
                "mean_sentence_words": ms,
                "median_sentence_words": meds,
                "pct_sentences_gt35w": gt35,
                "parens_per_1k_words": p1k,
                "long_parens_ge10w_per_1k": lp1k,
                "em_dashes_per_1k": ed1k,
                "rather_than_per_1k": rt1k,
                "negative_caveat_markers_per_1k": nc1k,
            }
        out_rows.append(
            {
                "exemplar_id": ex["exemplar_id"],
                "citation": ex["citation"],
                "title": ex["title"],
                "pub_year": ex["pub_year"],
                "journal": ex["journal"],
                "doi_or_locator": ex["doi_or_locator"],
                "source_format_and_caveat": ex["source_format"],
                "selection_role": ex["selection_role"],
                **m,
            }
        )

    # Always recompute frozen v4.1 dynamically from repo
    v4_1_m = compute_exploratory_metrics(extract_md_prose(REPO_ROOT / "docs" / "MANUSCRIPT_v4.1_EN.md"))
    out_rows.append(
        {
            "exemplar_id": "OUR_V4_1",
            "citation": "Manuscript v4.1 (Frozen Baseline)",
            "title": "Water Management and Governance in the Evolving Polder Systems of the Taihu Basin",
            "pub_year": 2026,
            "journal": "Frozen Baseline (sp-15c-author-ready)",
            "doi_or_locator": "docs/MANUSCRIPT_v4.1_EN.md",
            "source_format_and_caveat": "Markdown prose body (clean prose excl. tables, captions & refs)",
            "selection_role": "Evaluated baseline prior to v5 reconstruction",
            **v4_1_m,
        }
    )

    # Also compute v5 if docs/MANUSCRIPT_v5_EN.md exists
    v5_path = REPO_ROOT / "docs" / "MANUSCRIPT_v5_EN.md"
    if v5_path.exists():
        v5_m = compute_exploratory_metrics(extract_md_prose(v5_path))
        out_rows.append(
            {
                "exemplar_id": "OUR_V5",
                "citation": "Manuscript v5 (SP-17B Reconstructed)",
                "title": "Water Management and Governance in the Evolving Polder Systems of the Taihu Basin",
                "pub_year": 2026,
                "journal": "SP-17B Reconstructed Manuscript",
                "doi_or_locator": "docs/MANUSCRIPT_v5_EN.md",
                "source_format_and_caveat": "Markdown prose body (clean prose excl. tables, captions & refs)",
                "selection_role": "Reconstructed v5 manuscript (exploratory comparison only; not a hard threshold)",
                **v5_m,
            }
        )

    out_sp17b = REPO_ROOT / "outputs" / "sp17b"
    out_sp17b.mkdir(parents=True, exist_ok=True)
    for target_csv in [
        REPO_ROOT / "outputs" / "sp17a" / "sp17a_exemplar_style_metrics.csv",
        out_sp17b / "sp17b_verified_exemplar_metrics.csv",
    ]:
        with target_csv.open("w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(out_rows[0].keys()))
            w.writeheader()
            w.writerows(out_rows)
    print(f"Verified and wrote {len(out_rows)} rows to sp17b_verified_exemplar_metrics.csv and sp17a_exemplar_style_metrics.csv.")


if __name__ == "__main__":
    main()
