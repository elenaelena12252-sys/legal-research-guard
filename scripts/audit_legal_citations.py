#!/usr/bin/env python3
"""
legal-research-guard — Zero-Dependency Deterministic Legal Citation & Rigor Auditor

Audits a legal/compliance research workspace to catch common LLM hallucination and bias traps:
  1. Unverified Citation Leaks: Detects any draft referencing T0 (lead), T1 (abstract-only),
     T2 (pending pinpoint), or completely undefined source IDs ([S..], [L..], [C..]).
  2. Duplicate Docket Detection: Flags duplicated canonical Docket Numbers in case matrices
     (preventing double-counting across parallel research runs or multi-instance disputes).
  3. Counter-Example / Control Group Check: Verifies that case matrices include at least one
     Control / Non-Liability precedent to prevent confirmation bias.
  4. Schema Completeness: Checks required fields (Verification Tier, Docket Number,
     Party Allegation vs. Court Finding, Official Source / Effective Date).
  5. Epistemic Layer Check: Checks whether drafts separate [FACT], [DOCTRINE], [INFERENCE],
     and [POSITION] markers.

Usage:
  python scripts/audit_legal_citations.py --dir ./templates
  python scripts/audit_legal_citations.py --dir ./templates --draft ./templates/sample_memo_draft.md --strict
  python scripts/audit_legal_citations.py --dir ./templates --json
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path


TIER_RANK = {"T0": 0, "T1": 1, "T2": 2, "T3": 3}


def extract_field(block: str, field_names: list[str]) -> str:
    joined = "|".join(re.escape(n) for n in field_names)
    pattern = rf"^\s*-\s+\*\*(?:{joined})\*\*\s*[:：]\s*(.+)$"
    m = re.search(pattern, block, flags=re.M | re.I)
    if not m:
        return ""
    return m.group(1).strip().strip("`").strip()


def parse_entries(md_path: Path, kind: str) -> list[dict]:
    text = md_path.read_text(encoding="utf-8", errors="ignore")
    blocks = re.split(r"(?=^###\s+)", text, flags=re.M)
    entries: list[dict] = []

    for blk in blocks:
        blk = blk.strip()
        if not blk.startswith("### "):
            continue
        header = blk.splitlines()[0].lstrip("#").strip()
        m_id = re.match(r"\[([A-Za-z0-9_-]+)\]\s*(.*)", header)
        if not m_id:
            continue
        entry_id = m_id.group(1).strip()
        title = m_id.group(2).strip()

        raw_tier = extract_field(blk, ["Verification Tier", "核验等级", "核验状态"]).upper()
        m_tier = re.search(r"\b(T[0-3])\b", raw_tier)
        tier = m_tier.group(1) if m_tier else "UNKNOWN"

        entry: dict = {
            "id": entry_id,
            "kind": kind,
            "file": md_path.name,
            "title": title,
            "tier": tier,
            "issues": [],
        }

        if tier == "UNKNOWN":
            entry["issues"].append("Missing valid Verification Tier (expected T0/T1/T2/T3)")

        if kind == "statute":
            status = extract_field(blk, ["Status", "效力状态"])
            eff_date = extract_field(blk, ["Effective Date", "施行日期"])
            source = extract_field(blk, ["Official Source", "官方来源"])
            entry["status"] = status
            entry["effective_date"] = eff_date
            if not status:
                entry["issues"].append("Missing statutory Status (In Force / Amended / Repealed)")
            if not eff_date:
                entry["issues"].append("Missing Effective Date")
            if not source:
                entry["issues"].append("Missing Official Source")

        elif kind == "literature":
            pub = extract_field(blk, ["Publication", "刊名与期号", "来源"])
            pinpoint = extract_field(blk, ["Pinpoint Pages Verified", "已核页码"])
            entry["publication"] = pub
            if not pub:
                entry["issues"].append("Missing Publication metadata")
            if tier == "T3" and (not pinpoint or "PENDING" in pinpoint.upper()):
                entry["issues"].append("Marked T3 but Pinpoint Pages Verified is missing or PENDING")

        elif kind == "case":
            docket = extract_field(blk, ["Docket Number", "案号"])
            outcome_type = extract_field(blk, ["Outcome Type", "裁判类型", "样本类型"])
            has_party_vs_court = bool(
                re.search(r"Party Allegation vs\.\s*Court Finding|当事人陈述.*法院认定", blk, flags=re.I)
            )
            entry["docket"] = docket
            entry["outcome_type"] = outcome_type
            entry["is_control"] = bool(
                re.search(r"Control|Non-Liability|No-Violation|无责|对照|驳回", outcome_type + " " + entry_id, flags=re.I)
            )
            if not docket:
                entry["issues"].append("Missing canonical Docket Number (needed for deduplication)")
            if not outcome_type:
                entry["issues"].append("Missing Outcome Type (Liability / Control / Non-Liability)")
            if not has_party_vs_court:
                entry["issues"].append("Missing explicit 'Party Allegation vs. Court Finding' separation")

        entries.append(entry)

    return entries


def find_draft_citations(draft_path: Path) -> tuple[list[str], dict[str, int]]:
    text = draft_path.read_text(encoding="utf-8", errors="ignore")
    # Match canonical source IDs like [S01], [L02], [C01], [C02-CTRL]
    ids = sorted(set(re.findall(r"\[((?:S|L|C)\d+(?:-[A-Za-z0-9]+)?)\]", text)))
    layers = {
        "FACT": len(re.findall(r"\[FACT\]", text)),
        "DOCTRINE": len(re.findall(r"\[DOCTRINE\]", text)),
        "INFERENCE": len(re.findall(r"\[INFERENCE\]", text)),
        "POSITION": len(re.findall(r"\[POSITION\]", text)),
    }
    return ids, layers


def audit_workspace(workspace_dir: Path, draft_paths: list[Path]) -> dict:
    statute_files = sorted(workspace_dir.glob("*statute*.md"))
    lit_files = sorted(workspace_dir.glob("*literature*.md"))
    case_files = sorted(workspace_dir.glob("*case*.md"))

    entries: list[dict] = []
    for f in statute_files:
        entries.extend(parse_entries(f, "statute"))
    for f in lit_files:
        entries.extend(parse_entries(f, "literature"))
    for f in case_files:
        entries.extend(parse_entries(f, "case"))

    by_id: dict[str, dict] = {}
    duplicate_ids: list[str] = []
    for e in entries:
        if e["id"] in by_id:
            duplicate_ids.append(e["id"])
        else:
            by_id[e["id"]] = e

    # Duplicate docket detection across case logs
    dockets_seen: dict[str, list[str]] = {}
    case_entries = [e for e in entries if e["kind"] == "case"]
    for c in case_entries:
        d = c.get("docket", "").strip()
        if d:
            dockets_seen.setdefault(d.upper(), []).append(c["id"])
    duplicate_dockets = {d: ids for d, ids in dockets_seen.items() if len(ids) > 1}

    # Control-group / counter-example check
    control_cases = [c["id"] for c in case_entries if c.get("is_control")]
    missing_control_group = len(case_entries) > 0 and len(control_cases) == 0

    # Auto-discover draft files if none passed explicitly
    if not draft_paths:
        draft_paths = sorted(workspace_dir.glob("*draft*.md")) + sorted(workspace_dir.glob("*memo*.md"))
        # Deduplicate while preserving order
        seen_p: set[Path] = set()
        uniq_drafts: list[Path] = []
        for dp in draft_paths:
            rp = dp.resolve()
            if rp not in seen_p:
                seen_p.add(rp)
                uniq_drafts.append(dp)
        draft_paths = uniq_drafts

    draft_reports: list[dict] = []
    blockers: list[str] = []
    warnings: list[str] = []

    if duplicate_ids:
        blockers.append(f"Duplicate citation IDs detected: {', '.join(sorted(set(duplicate_ids)))}")
    if duplicate_dockets:
        for d, ids in duplicate_dockets.items():
            blockers.append(f"Duplicate Docket Number '{d}' across entries: {', '.join(ids)}")
    if missing_control_group:
        warnings.append("Case matrix contains 0 Control / Non-Liability counter-example cases (confirmation-bias risk).")

    for e in entries:
        for iss in e["issues"]:
            warnings.append(f"[{e['id']}] ({e['file']}): {iss}")

    for dp in draft_paths:
        cited_ids, layers = find_draft_citations(dp)
        draft_blockers: list[str] = []
        draft_warnings: list[str] = []
        for cid in cited_ids:
            if cid not in by_id:
                msg = f"{dp.name} cites undefined source [{cid}] (not logged in statutes/literature/case files)"
                draft_blockers.append(msg)
                blockers.append(msg)
            else:
                tier = by_id[cid]["tier"]
                if tier in ("T0", "T1", "UNKNOWN"):
                    msg = f"{dp.name} cites UNVERIFIED source [{cid}] (tier={tier}; T0/T1 strictly forbidden in drafts)"
                    draft_blockers.append(msg)
                    blockers.append(msg)
                elif tier == "T2":
                    msg = f"{dp.name} cites working-draft source [{cid}] (tier=T2; upgrade to T3 pinpoint verification before final submission)"
                    draft_warnings.append(msg)
                    warnings.append(msg)

        if sum(layers.values()) == 0:
            msg = f"{dp.name} has no 4-layer epistemic tags ([FACT]/[DOCTRINE]/[INFERENCE]/[POSITION])"
            draft_warnings.append(msg)
            warnings.append(msg)

        draft_reports.append({
            "file": dp.name,
            "cited_ids": cited_ids,
            "epistemic_layers": layers,
            "blockers": draft_blockers,
            "warnings": draft_warnings,
        })

    tier_counts = {"T3": 0, "T2": 0, "T1": 0, "T0": 0, "UNKNOWN": 0}
    for e in entries:
        tier_counts[e["tier"]] = tier_counts.get(e["tier"], 0) + 1

    status = "FAIL" if blockers else ("WARN" if warnings else "PASS")
    return {
        "workspace": str(workspace_dir),
        "status": status,
        "summary": {
            "total_logged_sources": len(entries),
            "tier_breakdown": tier_counts,
            "case_count": len(case_entries),
            "control_case_count": len(control_cases),
            "duplicate_dockets": duplicate_dockets,
            "drafts_audited": len(draft_reports),
        },
        "blockers": blockers,
        "warnings": warnings,
        "drafts": draft_reports,
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Deterministic legal citation anti-hallucination and case-matrix auditor."
    )
    parser.add_argument("--dir", required=True, help="Path to legal research workspace directory")
    parser.add_argument("--draft", action="append", default=[], help="Optional explicit draft markdown file(s) to audit")
    parser.add_argument("--json", action="store_true", help="Output structured JSON")
    parser.add_argument("--strict", action="store_true", help="Exit with code 1 if any blockers are found")
    args = parser.parse_args()

    ws = Path(args.dir)
    if not ws.exists():
        print(f"Error: workspace directory not found: {ws}", file=sys.stderr)
        sys.exit(2)

    drafts = [Path(d) for d in args.draft]
    report = audit_workspace(ws, drafts)

    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        s = report["summary"]
        tb = s["tier_breakdown"]
        print(f"=== Legal Research Guard Audit [{report['status']}] ===")
        print(
            f"Logged Sources    : {s['total_logged_sources']} "
            f"(T3={tb['T3']}, T2={tb['T2']}, T1={tb['T1']}, T0={tb['T0']})"
        )
        print(
            f"Case Matrix       : {s['case_count']} case(s) | "
            f"Control/Non-Liability={s['control_case_count']} | "
            f"Duplicate Dockets={len(s['duplicate_dockets'])}"
        )
        print(f"Drafts Audited    : {s['drafts_audited']}")
        if report["blockers"]:
            print(f"\n[BLOCKERS - {len(report['blockers'])}] Must resolve before submission:")
            for b in report["blockers"]:
                print(f"  x {b}")
        if report["warnings"]:
            print(f"\n[WARNINGS - {len(report['warnings'])}] Pending verification / hygiene items:")
            for w in report["warnings"]:
                print(f"  ! {w}")
        if not report["blockers"] and not report["warnings"]:
            print("\nAll citations are T3 pinpoint-verified with clean docket deduplication and counter-examples.")

    if args.strict and report["blockers"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
