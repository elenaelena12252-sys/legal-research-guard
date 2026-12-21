---
name: source-verification
description: >-
  Verifies statutory provisions, regulatory rules, and legal/compliance literature
  against primary official sources with a strict 4-tier verification ladder (T0–T3).
  Activate when verifying statutes, checking temporal validity, screening journals/sources,
  or auditing legal citations before drafting.
---

# Source Verification Skill (Statutes & Legal Literature)

Use this skill to eliminate citation hallucinations, outdated statutory quotes, and abstract-only misquotations.

## 1. Statutory & Regulatory Verification Protocol
For every statute, regulation, or judicial interpretation cited:
1. **Official Primary Text Only**: Verify wording against the official legislative or agency database (never copy from unverified blog summaries).
2. **Dual Temporal Check**:
   - Record **current validity status** (`In Force` / `Amended` / `Repealed`).
   - Record **effective version at the time of the underlying events** (`Temporal Applicability`) to avoid applying post-amendment rules retroactively.
3. **Structured Entry**: Log canonical citation, official source URL, effective date, core legal elements, burden-of-proof allocation, and exact statutory exceptions in `statutes_log.md`.

## 2. Four-Tier Verification Ladder (T0–T3)
Assign EVERY literature or secondary source entry an explicit status tier:

| Tier | Status | Definition | Allowed Usage |
| :--- | :--- | :--- | :--- |
| `T0` | Unverified Lead | Search hit or secondary footnote mention only | Tracking queue only — **FORBIDDEN in drafts** |
| `T1` | Metadata / Abstract Only | Title, author, and abstract checked; full text unread | Background orientation only — **FORBIDDEN as cited authority** |
| `T2` | Full Text Read | Full text verified, but pinpoint page/clause or publication registry not yet locked | Working draft with `[PENDING PINPOINT]` flag |
| `T3` | Pinpoint Verified | Official full text verified + exact page/paragraph range + publication metadata + opposing views noted | **APPROVED for final citation** |

## 3. Source Hygiene & Exact-Match Screening
- **Exact-Match Publication Screening**: When checking against institutional exclusion lists or quality registries, match the **exact full publication title, ISSN/CN number, publisher, and publication year** — never exclude legitimate journals via naive substring matching.
- **Disagreement Capture**: For each `T2`/`T3` article, record not only the author's main claim, but also its **scope conditions** and at least one **competing scholarly view**.
- **Cross-Check Gate**: Flag any secondary citation ("cited in...") as `T0` until the original primary source is directly inspected.
