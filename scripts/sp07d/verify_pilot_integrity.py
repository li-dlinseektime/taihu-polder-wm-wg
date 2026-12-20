"""Lightweight integrity, provenance, and recomputation verifier for SP-07D-A pilot data.

Run from repository root:
    python scripts/sp07d/verify_pilot_integrity.py

Checks:
1. Unique IDs across all JSONL tables and valid JSON parsing.
2. Foreign-key referential integrity (source_id, evidence_ids, entity_id, wm_ids, wg_ids, accounting_unit_id).
3. Provenance rules:
   - original_archived sources MUST have 64-char hex sha256.
   - non-archived sources MUST have sha256 == null (never forged).
   - If TAIHU_RAW is present, verifies exact SHA-256 of every original_archived file on disk.
   - No review_status == human_verified in machine-generated pilot output.
   - No relation evidence_ids containing page-string placeholders instead of real EV_* IDs.
4. Quantitative recomputations (Spec §3 & §5):
   - Shengxi 1976 4-source funding sum == 35.66 (10k CNY).
   - Shengxi 1999 station ownership: all = 2 state / 6 collective (513 kW, 10.49 m3/s);
     drainage-capable active = 1 state / 4 collective.
   - Zhoushi 1999 drainage-capable active station ownership:
     Genglou = 6 state / 1 collective; Miaojing = 8 state / 0 collective (345 kW electric).
   - Sangtian Beidahuang ownership == unknown (not 0, not collective).
   - Zhoushi 1989-1999 panel completeness (2 polders x 11 years x 4 metrics = 88 observations).
5. Negative relation tests & synthetic fixture isolation check.
"""

from __future__ import annotations

import csv
import hashlib
import json
import os
import re
import sys
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parents[2]
PILOT = REPO / "data" / "sp07d_pilot"
REGISTRY_IDX = REPO / "data" / "registry" / "index.csv"

HEX64_RE = re.compile(r"^[0-9a-f]{64}$")

ALLOWED_ENUMS = {
    "source_type": {"gazetteer", "official_rule", "plan", "operation_log", "table", "map", "research", "other"},
    "archive_status": {"original_archived", "readable_not_archived", "index_only", "unavailable"},
    "medium": {"text", "table_cell", "map", "image"},
    "extraction_method": {"text", "visual_transcription", "OCR"},
    "quote_check": {"exact_segments", "visually_checked", "partial", "unchecked", "mismatch"},
    "review_status": {"unreviewed", "agent_checked", "human_verified", "rejected"},
    "time_kind": {"event", "validity", "observation", "unknown"},
    "time_precision": {"year", "month", "day", "approximate", "unknown"},
    "entity_type": {
        "polder", "polder_group", "facility", "hydraulic_network",
        "project", "administrative_area", "actor", "accounting_unit", "other",
    },
    "lineage_type": {
        "merges_into", "splits_into", "renames_to", "administrative_transfer",
        "hydraulic_membership", "geographic_overlap", "project_within",
        "facility_serves", "uncertain_continuity",
    },
    "assertion_status": {"explicit", "inferred_candidate", "uncertain", "contradicted"},
    "task": {
        "flood_defense", "drainage", "irrigation", "water_level_control",
        "water_exchange", "water_quality_ecology", "maintenance",
        "navigation_conflict", "multi_objective", "other", "unknown",
    },
    "fact_type": {
        "spatial_structure", "facility_status", "engineering_action",
        "operational_action", "management_need", "event_effect", "standard_target",
    },
    "assertion_stage": {
        "recorded_as_existing", "designed", "planned", "as_built",
        "operating_reported", "outcome_reported", "unknown",
    },
    "role": {
        "decides", "regulates", "funds", "contributes_labor", "constructs",
        "owns", "operates", "maintains", "coordinates", "supervises",
        "accounts", "bears_cost", "other",
    },
    "claim_basis": {
        "formal_rule", "recorded_action", "ownership_record",
        "financial_record", "retrospective_account", "inferred_candidate",
    },
    "relation_type": {
        "task_responsibility", "resource_support", "facility_ownership",
        "construction_delivery", "operational_rule", "coordination",
        "response_to_problem", "other",
    },
    "link_status": {"explicit", "bounded_scope", "candidate", "contradicted"},
    "measurement_basis": {
        "design", "actual_reported", "inventory_snapshot",
        "expenditure", "cost", "charge", "target", "unknown",
    },
    "function_mode": {"drainage_only", "irrigation_only", "combined", "not_applicable", "unknown"},
    "status_at_observation": {"active", "inactive", "unknown", "not_applicable"},
}


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    rows = []
    with path.open("r", encoding="utf-8") as f:
        for idx, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            rows.append(json.loads(line))
    return rows


def check_time(obj: Any, ctx: str, errors: list[str]) -> None:
    if not isinstance(obj, dict):
        errors.append(f"{ctx}: time must be object")
        return
    if obj.get("kind") not in ALLOWED_ENUMS["time_kind"]:
        errors.append(f"{ctx}: invalid time.kind={obj.get('kind')}")
    if obj.get("precision") not in ALLOWED_ENUMS["time_precision"]:
        errors.append(f"{ctx}: invalid time.precision={obj.get('precision')}")


def main() -> int:
    errors: list[str] = []
    warnings: list[str] = []

    sources = load_jsonl(PILOT / "sources.jsonl")
    evidence = load_jsonl(PILOT / "evidence.jsonl")
    entities = load_jsonl(PILOT / "entities.jsonl")
    lineage = load_jsonl(PILOT / "lineage.jsonl")
    wm_facts = load_jsonl(PILOT / "wm_facts.jsonl")
    wg_facts = load_jsonl(PILOT / "wg_facts.jsonl")
    relations = load_jsonl(PILOT / "relations.jsonl")
    observations = load_jsonl(PILOT / "observations.jsonl")
    neg_tests = load_jsonl(PILOT / "negative_relation_tests.jsonl")
    fixtures = load_jsonl(PILOT / "fixtures" / "invalid_schema_fixtures.jsonl")

    # 1. Unique IDs
    def collect_ids(rows: list[dict[str, Any]], key: str, tbl: str) -> set[str]:
        seen: set[str] = set()
        for r in rows:
            val = r.get(key)
            if not val or not isinstance(val, str):
                errors.append(f"{tbl}: missing/invalid {key}")
            elif val in seen:
                errors.append(f"{tbl}: duplicate {key}={val}")
            else:
                seen.add(val)
        return seen

    src_ids = collect_ids(sources, "source_id", "sources")
    ev_ids = collect_ids(evidence, "evidence_id", "evidence")
    ent_ids = collect_ids(entities, "entity_id", "entities")
    lin_ids = collect_ids(lineage, "lineage_id", "lineage")
    wm_ids = collect_ids(wm_facts, "wm_id", "wm_facts")
    wg_ids = collect_ids(wg_facts, "wg_id", "wg_facts")
    rel_ids = collect_ids(relations, "relation_id", "relations")
    obs_ids = collect_ids(observations, "obs_id", "observations")
    _ = (lin_ids, rel_ids, obs_ids)

    # 2. Sources check + optional TAIHU_RAW SHA-256 disk check
    raw_env = os.environ.get("TAIHU_RAW")
    raw_root = Path(raw_env) if raw_env else None
    reg_map: dict[str, dict[str, str]] = {}
    if REGISTRY_IDX.exists():
        with REGISTRY_IDX.open("r", encoding="utf-8-sig") as f:
            for row in csv.DictReader(f):
                reg_map[row["source_id"]] = row

    sha_disk_checked = 0
    for s in sources:
        sid = s["source_id"]
        if s.get("source_type") not in ALLOWED_ENUMS["source_type"]:
            errors.append(f"sources:{sid}: invalid source_type")
        ast = s.get("archive_status")
        if ast not in ALLOWED_ENUMS["archive_status"]:
            errors.append(f"sources:{sid}: invalid archive_status")
        sha = s.get("sha256")
        if ast == "original_archived":
            if not isinstance(sha, str) or not HEX64_RE.match(sha):
                errors.append(f"sources:{sid}: original_archived must have 64-char hex sha256")
            elif raw_root and raw_root.exists() and sid in reg_map:
                fp = raw_root / reg_map[sid]["folder"] / reg_map[sid]["archive_filename"]
                if fp.exists():
                    actual = hashlib.sha256(fp.read_bytes()).hexdigest()
                    if actual != sha:
                        errors.append(f"sources:{sid}: disk SHA-256 mismatch ({actual} != {sha})")
                    else:
                        sha_disk_checked += 1
                else:
                    warnings.append(f"sources:{sid}: file missing in TAIHU_RAW ({fp})")
        else:
            if sha is not None:
                errors.append(f"sources:{sid}: unarchived source must have sha256=null")

    if not (raw_root and raw_root.exists()):
        warnings.append("TAIHU_RAW not set or unavailable; skipped on-disk SHA-256 re-hashing.")

    # 3. Evidence checks
    for e in evidence:
        eid = e["evidence_id"]
        if e["source_id"] not in src_ids:
            errors.append(f"evidence:{eid}: unknown source_id={e['source_id']}")
        for fkey in ("medium", "extraction_method", "quote_check", "review_status"):
            if e.get(fkey) not in ALLOWED_ENUMS[fkey]:
                errors.append(f"evidence:{eid}: invalid {fkey}={e.get(fkey)}")
        if e.get("review_status") == "human_verified":
            errors.append(f"evidence:{eid}: machine pilot must not mark human_verified")

    # 4. Entities checks
    for ent in entities:
        eid = ent["entity_id"]
        if ent.get("entity_type") not in ALLOWED_ENUMS["entity_type"]:
            errors.append(f"entities:{eid}: invalid entity_type")
        if not ent.get("evidence_ids"):
            errors.append(f"entities:{eid}: empty evidence_ids")
        for ev in ent.get("evidence_ids", []):
            if ev not in ev_ids:
                errors.append(f"entities:{eid}: unresolved evidence_id={ev}")

    # 5. Lineage checks
    for lin in lineage:
        lid = lin["lineage_id"]
        check_time(lin.get("time"), f"lineage:{lid}", errors)
        if lin.get("relation_type") not in ALLOWED_ENUMS["lineage_type"]:
            errors.append(f"lineage:{lid}: invalid relation_type")
        if lin.get("assertion_status") not in ALLOWED_ENUMS["assertion_status"]:
            errors.append(f"lineage:{lid}: invalid assertion_status")
        for ref in lin.get("from_entity_ids", []) + lin.get("to_entity_ids", []):
            if ref not in ent_ids:
                errors.append(f"lineage:{lid}: unresolved entity_id={ref}")
        for ev in lin.get("evidence_ids", []):
            if ev not in ev_ids:
                errors.append(f"lineage:{lid}: unresolved evidence_id={ev}")

    # 6. WM & WG checks
    for wm in wm_facts:
        wid = wm["wm_id"]
        check_time(wm.get("time"), f"wm:{wid}", errors)
        if wm["entity_id"] not in ent_ids:
            errors.append(f"wm:{wid}: unresolved entity_id={wm['entity_id']}")
        if wm.get("task") not in ALLOWED_ENUMS["task"]:
            errors.append(f"wm:{wid}: invalid task")
        if wm.get("fact_type") not in ALLOWED_ENUMS["fact_type"]:
            errors.append(f"wm:{wid}: invalid fact_type")
        if wm.get("assertion_stage") not in ALLOWED_ENUMS["assertion_stage"]:
            errors.append(f"wm:{wid}: invalid assertion_stage")
        if wm.get("review_status") == "human_verified":
            errors.append(f"wm:{wid}: machine pilot must not mark human_verified")
        for ev in wm.get("evidence_ids", []):
            if ev not in ev_ids:
                errors.append(f"wm:{wid}: unresolved evidence_id={ev}")

    for wg in wg_facts:
        gid = wg["wg_id"]
        check_time(wg.get("time"), f"wg:{gid}", errors)
        if wg.get("actor_id") is not None and wg["actor_id"] not in ent_ids:
            errors.append(f"wg:{gid}: unresolved actor_id={wg['actor_id']}")
        if wg.get("governed_entity_id") is not None and wg["governed_entity_id"] not in ent_ids:
            errors.append(f"wg:{gid}: unresolved governed_entity_id={wg['governed_entity_id']}")
        if wg.get("task") not in ALLOWED_ENUMS["task"]:
            errors.append(f"wg:{gid}: invalid task")
        if wg.get("role") not in ALLOWED_ENUMS["role"]:
            errors.append(f"wg:{gid}: invalid role")
        if wg.get("claim_basis") not in ALLOWED_ENUMS["claim_basis"]:
            errors.append(f"wg:{gid}: invalid claim_basis")
        if wg.get("review_status") == "human_verified":
            errors.append(f"wg:{gid}: machine pilot must not mark human_verified")
        for ev in wg.get("evidence_ids", []):
            if ev not in ev_ids:
                errors.append(f"wg:{gid}: unresolved evidence_id={ev}")

    # 7. Relations checks
    link_status_counts: dict[str, int] = {}
    for rel in relations:
        rid = rel["relation_id"]
        check_time(rel.get("time"), f"rel:{rid}", errors)
        if rel.get("relation_type") not in ALLOWED_ENUMS["relation_type"]:
            errors.append(f"rel:{rid}: invalid relation_type")
        ls = rel.get("link_status")
        if ls not in ALLOWED_ENUMS["link_status"]:
            errors.append(f"rel:{rid}: invalid link_status")
        else:
            link_status_counts[ls] = link_status_counts.get(ls, 0) + 1
        if not rel.get("wm_ids") or not rel.get("wg_ids"):
            errors.append(f"rel:{rid}: wm_ids and wg_ids must be non-empty arrays")
        for wid in rel.get("wm_ids", []):
            if wid not in wm_ids:
                errors.append(f"rel:{rid}: unresolved wm_id={wid}")
        for gid in rel.get("wg_ids", []):
            if gid not in wg_ids:
                errors.append(f"rel:{rid}: unresolved wg_id={gid}")
        if not rel.get("evidence_ids"):
            errors.append(f"rel:{rid}: evidence_ids must be non-empty")
        for ev in rel.get("evidence_ids", []):
            if ev not in ev_ids:
                errors.append(f"rel:{rid}: unresolved evidence_id={ev} (page strings forbidden!)")

    # 8. Observations checks
    all_fact_ids = wm_ids | wg_ids
    for obs in observations:
        oid = obs["obs_id"]
        check_time(obs.get("time"), f"obs:{oid}", errors)
        if obs["entity_id"] not in ent_ids:
            errors.append(f"obs:{oid}: unresolved entity_id={obs['entity_id']}")
        for fid in obs.get("associated_fact_ids", []):
            if fid not in all_fact_ids:
                errors.append(f"obs:{oid}: unresolved associated_fact_id={fid}")
        for sid in obs.get("scope_entity_ids", []):
            if sid not in ent_ids:
                errors.append(f"obs:{oid}: unresolved scope_entity_id={sid}")
        if obs.get("accounting_unit_id") is not None and obs["accounting_unit_id"] not in ent_ids:
            errors.append(f"obs:{oid}: unresolved accounting_unit_id={obs['accounting_unit_id']}")
        for fkey in ("measurement_basis", "function_mode", "status_at_observation", "review_status"):
            if obs.get(fkey) not in ALLOWED_ENUMS[fkey]:
                errors.append(f"obs:{oid}: invalid {fkey}={obs.get(fkey)}")
        for ev in obs.get("evidence_ids", []):
            if ev not in ev_ids:
                errors.append(f"obs:{oid}: unresolved evidence_id={ev}")

    # 9. Spec Quantitative Recomputations (Tests #4 & #5)
    # 9a. Shengxi 1976 4-source funding sum == 35.66
    sx_parts = [
        o["value"]
        for o in observations
        if o["entity_id"] == "ENT_PROJ_SX_NORTH_1976"
        and o["metric"].startswith("funding_")
        and o["metric"] != "funding_total"
    ]
    sx_total = [o["value"] for o in observations if o["obs_id"] == "OBS_SX_007"][0]
    if round(sum(sx_parts), 2) != round(sx_total, 2) or round(sx_total, 2) != 35.66:
        errors.append(f"Shengxi 1976 funding sum mismatch: parts={sum(sx_parts)}, total={sx_total}")

    # 9b. Shengxi 1999 station ownership & totals
    sx_kw_obs = [o for o in observations if o["obs_id"].startswith("OBS_SX_ST_KW_")]
    sx_fl_obs = [o for o in observations if o["obs_id"].startswith("OBS_SX_ST_FL_")]
    sx_all_state = sum(1 for o in sx_kw_obs if o["ownership_status_ref"] == "state_owned")
    sx_all_coll = sum(1 for o in sx_kw_obs if o["ownership_status_ref"] == "collective")
    sx_drn_state = sum(
        1 for o in sx_kw_obs
        if o["status_at_observation"] == "active"
        and o["function_mode"] in ("drainage_only", "combined")
        and o["ownership_status_ref"] == "state_owned"
    )
    sx_drn_coll = sum(
        1 for o in sx_kw_obs
        if o["status_at_observation"] == "active"
        and o["function_mode"] in ("drainage_only", "combined")
        and o["ownership_status_ref"] == "collective"
    )
    sx_kw_sum = round(sum(o["value"] for o in sx_kw_obs), 2)
    sx_fl_sum = round(sum(o["value"] for o in sx_fl_obs), 2)
    if (sx_all_state, sx_all_coll) != (2, 6):
        errors.append(f"Shengxi all stations expected (2,6), got ({sx_all_state},{sx_all_coll})")
    if (sx_drn_state, sx_drn_coll) != (1, 4):
        errors.append(f"Shengxi drainage active stations expected (1,4), got ({sx_drn_state},{sx_drn_coll})")
    if sx_kw_sum != 513 or sx_fl_sum != 10.49:
        errors.append(f"Shengxi totals expected (513 kW, 10.49 m3/s), got ({sx_kw_sum}, {sx_fl_sum})")

    # 9c. Zhoushi 1999 drainage-capable active station ownership (visually corrected!)
    gl_obs = [o for o in observations if o["obs_id"].startswith("OBS_ZS_GL_ST_")]
    mj_obs = [o for o in observations if o["obs_id"].startswith("OBS_ZS_MJ_ST_")]
    gl_drn_state = sum(
        1 for o in gl_obs
        if o["status_at_observation"] == "active"
        and o["function_mode"] in ("drainage_only", "combined")
        and o["ownership_status_ref"] == "state_owned"
    )
    gl_drn_coll = sum(
        1 for o in gl_obs
        if o["status_at_observation"] == "active"
        and o["function_mode"] in ("drainage_only", "combined")
        and o["ownership_status_ref"] == "collective"
    )
    mj_drn_state = sum(
        1 for o in mj_obs
        if o["status_at_observation"] == "active"
        and o["function_mode"] in ("drainage_only", "combined")
        and o["ownership_status_ref"] == "state_owned"
    )
    mj_drn_coll = sum(
        1 for o in mj_obs
        if o["status_at_observation"] == "active"
        and o["function_mode"] in ("drainage_only", "combined")
        and o["ownership_status_ref"] == "collective"
    )
    mj_drn_kw = round(
        sum(
            o["value"] for o in mj_obs
            if o["status_at_observation"] == "active"
            and o["function_mode"] in ("drainage_only", "combined")
            and o["unit"] == "kW"
        ),
        2,
    )
    if (gl_drn_state, gl_drn_coll) != (6, 1):
        errors.append(f"Genglou drainage active expected (6,1), got ({gl_drn_state},{gl_drn_coll})")
    if (mj_drn_state, mj_drn_coll) != (8, 0):
        errors.append(f"Miaojing drainage active expected (8,0), got ({mj_drn_state},{mj_drn_coll})")
    if mj_drn_kw != 345.0:
        errors.append(f"Miaojing drainage active kW expected 345.0 (visually corrected Putang 1-30), got {mj_drn_kw}")

    # 9d. Sangtian Beidahuang unknown ownership check
    bdh = [o for o in observations if o["obs_id"] == "OBS_ST_001"][0]
    if bdh.get("ownership_status_ref") != "unknown":
        errors.append("Beidahuang ownership_status_ref must remain 'unknown'")

    # 9e. Zhoushi 1989-1999 panel completeness
    pnl_obs = [o for o in observations if o["obs_id"].startswith("OBS_ZS_PNL_")]
    if len(pnl_obs) != 88:
        errors.append(f"Zhoushi 1989-1999 panel expected 88 observations, got {len(pnl_obs)}")

    # 9f. Negative tests & fixtures check
    for nt in neg_tests:
        for ev in nt.get("evidence_ids", []):
            if ev not in ev_ids:
                errors.append(f"negative_test:{nt['neg_id']}: unresolved evidence_id={ev}")
    for fx in fixtures:
        if fx.get("is_synthetic_fixture") is not True:
            errors.append(f"fixture:{fx.get('fixture_id')}: must mark is_synthetic_fixture=true")

    # Report summary
    print("=== SP-07D-A Pilot Integrity & Recomputation Summary ===")
    print(f"Sources: {len(sources)} (on-disk SHA-256 verified: {sha_disk_checked})")
    print(f"Evidence: {len(evidence)} (historical={sum(1 for e in evidence if e['evidence_id'].startswith('EV_H'))}, contemporary_bridge={sum(1 for e in evidence if e['evidence_id'].startswith('EV_C'))})")
    print(f"Entities: {len(entities)} | Lineage: {len(lineage)} | WM: {len(wm_facts)} | WG: {len(wg_facts)}")
    print(f"Relations: {len(relations)} -> {link_status_counts}")
    print(f"Observations: {len(observations)} | Negative tests: {len(neg_tests)} | Synthetic fixtures: {len(fixtures)}")
    print(f"Recomputed Shengxi 1976 funding: {sum(sx_parts):.2f} / {sx_total:.2f} (10k CNY)")
    print(f"Recomputed Shengxi 1999 stations: all={sx_all_state} state / {sx_all_coll} coll ({sx_kw_sum} kW, {sx_fl_sum} m3/s); drainage_active={sx_drn_state} state / {sx_drn_coll} coll")
    print(f"Recomputed Zhoushi 1999 drainage_active: Genglou={gl_drn_state} state / {gl_drn_coll} coll; Miaojing={mj_drn_state} state / {mj_drn_coll} coll ({mj_drn_kw} kW)")
    print(f"Sangtian Beidahuang ownership_status_ref: {bdh.get('ownership_status_ref')}")
    if warnings:
        print("WARNINGS:")
        for w in warnings:
            print(f"  - {w}")
    if errors:
        print("ERRORS:")
        for err in errors:
            print(f"  - {err}")
        return 1
    print("ALL CHECKS PASSED (0 errors).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
