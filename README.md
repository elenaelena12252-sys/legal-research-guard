# legal-research-guard

**An anti-hallucination, citation-verified AI Agent Skill suite & deterministic Python auditor for legal research, regulatory compliance memos, and case-law matrices.**

[中文文档 (README_CN.md)](./README_CN.md) · [Anti-Hallucination Architecture](./docs/anti-hallucination-architecture.md) · [Workspace Protocol (`AGENTS.md`)](./AGENTS.md)

---

## Why Generic AI Prompts Fail in Legal & Compliance Work

Using general-purpose AI chat for legal research, regulatory analysis, or legal writing fails along four predictable fault lines:

1. **Citation Hallucination & Abstract-Only Misquoting**: LLMs routinely invent plausible clauses or treat a 3-sentence article abstract as verified full-text authority.
2. **Temporal Statutory Drift**: Quoting amended or repealed provisions from pre-training memory without checking official current wording or applicability at the time of the dispute.
3. **One-Sided Case Cherry-Picking & Circular Reasoning**: Retrieving only liability cases, mixing party allegations with judicial findings, double-counting multi-instance rulings, or inferring legal duty backward from a damages split.
4. **Epistemic Blur**: Blending statutory text, contested scholarship, and AI speculation into one smooth paragraph that hides weak evidentiary links.

**`legal-research-guard` turns legal verification into an enforceable Agent workflow + deterministic pre-submission gate.**

---

## Architecture (Verification Pipeline & Hard Gates)

```mermaid
flowchart LR
    Q["Legal Issue / Compliance Matter"] --> S1["1. source-verification Skill"]
    S1 --> L{"T0–T3 Citation Ladder"}
    L -->|"T0 Lead / T1 Abstract"| BLK["Blocked From Final Draft"]
    L -->|"T3 Pinpoint Verified"| S2["2. case-matrix-review Skill"]
    S2 --> C["Multi-Instance Chain + Control / Non-Liability Cases"]
    C --> D["Draft With 4-Layer Tags: FACT / DOCTRINE / INFERENCE / POSITION"]
    D --> S3["3. memo-rigor-audit Skill + Python Auditor"]
    S3 --> G{"audit_legal_citations.py --strict"}
    G -->|"FAIL (T0/T1 Leak or Dup Docket)"| FIX["Fix Gaps & Re-Verify"]
    G -->|"PASS"| OUT["Partner-Ready Memo + Red-Team Counter-Argument"]
```

| Core Component | Purpose |
| :--- | :--- |
| **`AGENTS.md`** | Workspace-level discipline: 4-layer epistemic separation (`FACT` / `DOCTRINE` / `INFERENCE` / `POSITION`), zero fabricated authorities, and docket-based deduplication across sequential or multi-agent runs. |
| **`skills/source-verification/SKILL.md`** | Dual temporal validity check (current vs. dispute-time wording), exact-match publication screening, and strict **T0–T3 citation ladder** forbidding abstract-only quotes. |
| **`skills/case-matrix-review/SKILL.md`** | Multi-instance case chaining, explicit **Party Allegation vs. Court Finding** split, anti-circularity guardrail, and mandatory **Control / Non-Liability** counter-examples. |
| **`skills/memo-rigor-audit/SKILL.md`** | Pre-submission structural review producing a severity-ranked edit table, 1 steel-manned opposing precedent, and oral cross-examination questions. |
| **`scripts/audit_legal_citations.py`** | Zero-dependency Python 3 deterministic gate that catches `T0`/`T1`/undefined citation leaks, duplicate docket numbers, and missing control cases (`--strict` CI exit code + `--json`). |

---

## Quick Start

### 1. Install the Skills in Your Desktop AI Agent
Copy `AGENTS.md` into your legal research or compliance workspace root, and copy the three modular skills from [`skills/`](./skills/) into your platform's skills directory:
- **Antigravity**: `~/.gemini/config/skills/` (or `<workspace>/.agents/skills/`)
- **Codex**: `<workspace>/.agents/skills/` (or `~/.codex/skills/`)
- **Claude Code**: `~/.claude/skills/`

### 2. Initialize Your Matter Logs
Copy the starter logs from [`templates/`](./templates/) into your local matter directory:
- `statutes_log.md` — Official statutory wording, temporal validity, elements & exceptions
- `literature_log.md` — Secondary literature tracked strictly by `T0`–`T3` verification tiers
- `case_matrix.md` — Multi-instance case table with mandatory `Control / Non-Liability` precedents

### 3. Run the Deterministic Citation Auditor (Live Demo)
Run the auditor directly on the bundled sample templates to see it catch an unverified `T1` abstract-only citation (`[L02]`) and a pending-pinpoint `T2` statute (`[S02]`):

```bash
python scripts/audit_legal_citations.py --dir ./templates
```

Actual output on `./templates`:
```text
=== Legal Research Guard Audit [FAIL] ===
Logged Sources    : 7 (T3=4, T2=1, T1=1, T0=1)
Case Matrix       : 2 case(s) | Control/Non-Liability=1 | Duplicate Dockets=0
Drafts Audited    : 1

[BLOCKERS - 1] Must resolve before submission:
  x sample_memo_draft.md cites UNVERIFIED source [L02] (tier=T1; T0/T1 strictly forbidden in drafts)

[WARNINGS - 1] Pending verification / hygiene items:
  ! sample_memo_draft.md cites working-draft source [S02] (tier=T2; upgrade to T3 pinpoint verification before final submission)
```

Use `--strict` (exits with status `1` on blockers) or `--json` for automated checks:
```bash
python scripts/audit_legal_citations.py --dir ./templates --strict --json
```

---

## Repository Structure

```text
legal-research-guard/
├── AGENTS.md                                  # Workspace epistemic & deduplication protocol
├── skills/
│   ├── source-verification/SKILL.md           # Statutory temporal validity & T0–T3 citation ladder
│   ├── case-matrix-review/SKILL.md            # Multi-instance case chain & counter-example audit
│   └── memo-rigor-audit/SKILL.md              # Pre-submission rubric & red-team cross-examination
├── templates/
│   ├── statutes_log.md                        # Anonymized statutory verification log template
│   ├── literature_log.md                      # Anonymized T0–T3 literature tracker template
│   ├── case_matrix.md                         # Anonymized case matrix with control precedent
│   └── sample_memo_draft.md                   # Demo draft triggering T1 blocker & T2 warning
├── scripts/
│   └── audit_legal_citations.py               # Zero-dependency Python deterministic citation auditor
└── docs/
    └── anti-hallucination-architecture.md     # Engineering notes on 4 legal-AI failure modes
```

---

## License

MIT
