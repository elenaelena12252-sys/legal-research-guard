---
name: case-matrix-review
description: >-
  Builds structured, multi-instance judicial and enforcement case comparison matrices
  with mandatory counter-example / non-liability control cases and anti-circularity checks.
  Activate when comparing court precedents, regulatory enforcement cases, or building
  fact-pattern analogies.
---

# Case Matrix & Counter-Example Review Skill

Use this skill to prevent cherry-picking favorable precedents, confusing media reports with court judgments, or reverse-engineering legal standards from outcome numbers.

## 1. Mandatory Case Record Schema
Every case logged in `case_matrix.md` MUST capture:
- `Case ID` (e.g., `C01`, or `C03-CTRL` for control-group / non-liability cases)
- `Docket Number` (canonical case number used for deduplication)
- `Court & Instance` (`First Instance` / `Appeal` / `Retrial` / `Enforcement Order`)
- `Finality & Date` (judgment/decision date + whether legally effective)
- `Verification Tier` (`T0`–`T3`; distinguish official judgment text from press summaries)
- `Chain Link` (if multi-instance, link prior/subsequent docket numbers into one case chain rather than counting the same dispute twice)
- `Party Allegation vs. Court Finding` (explicitly separate what parties claimed from what the tribunal actually found proven)
- `Core Legal Elements & Evidence` (fact-specific control, notice, duty, causation, and evidentiary gaps)
- `Outcome & Statutory Basis`
- `Comparability Boundary` (why this case does or does not generalize to the target scenario)

## 2. Three Anti-Bias Guardrails
1. **Mandatory Counter-Example / Control Group**: Never deliver a case matrix containing only liability or violation outcomes. Actively retrieve and log at least one **non-liability / dismissal / no-violation control case** (tagged `Outcome Type: Control / Non-Liability`) and report honestly if none could be verified in primary sources.
2. **Anti-Circularity Rule**: Never infer legal status, duty of care, or fault backward from a damages split or settlement percentage (e.g., a 20% equitable apportionment does NOT automatically prove primary legal duty). Always test the threshold legal elements first.
3. **Deduplication & Divergence Check**: When consolidating cases across searches or subagents, deduplicate strictly by **docket number** and chain multi-instance rulings under one dispute record. Flag factual or doctrinal divergences explicitly instead of smoothing them over.
