---
name: memo-rigor-audit
description: >-
  Audits legal memos, compliance briefs, and academic legal drafts for structural rules,
  pinpoint citation integrity, epistemic separation, and red-team opposing arguments.
  Activate before finalizing any legal memo, compliance report, or thesis chapter.
---

# Deliverable Rigor & Red-Team Audit Skill

Use this skill as the final pre-submission quality gate before any legal memo, compliance assessment, or legal paper is handed to a partner, reviewer, or committee.

## 1. Five-Point Audit Checklist
1. **Requirement Alignment**: Check the draft against the governing rubric or client brief first (scope, word/length bounds, citation style, mandatory sections, and excluded source types).
2. **Pinpoint Citation Integrity**:
   - Confirm every cited statute ID (`[S..]`), literature ID (`[L..]`), and case ID (`[C..]`) resolves to a **`T3` (Pinpoint Verified)** entry in the workspace logs.
   - Run `python scripts/audit_legal_citations.py --dir <workspace_dir>` and block sign-off on any `FAIL` status.
3. **Epistemic Boundary Check**: Flag any paragraph where unverified allegations, secondary commentary, or author inferences are presented as settled statutory rules or judicial findings.
4. **Element-by-Element Logic Audit**: Verify that each legal conclusion addresses all required statutory elements, burden of proof, and statutory exemptions/defenses without skipping threshold criteria.
5. **Format & Citation Hygiene**: Verify consistent footnote/endnote numbering, pinpoint page/clause ranges where required, and clean separation between primary authorities and secondary references.

## 2. Required Output Format
Every audit report MUST deliver:
1. **Issue Table**: `Location | Rule / Evidence Violated | Severity (Blocker / Major / Minor) | Concrete Rewrite`
2. **Red-Team Counter-Example**: At least **1 steel-manned opposing argument or distinguishing precedent** that could undermine the draft's main conclusion.
3. **Oral Defense / Partner Review Drill**: **1–2 sharp cross-examination questions** probing the draft's weakest evidentiary or doctrinal assumption.
