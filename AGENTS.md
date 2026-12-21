# Legal Research & Compliance Workspace Protocol (`AGENTS.md`)

This workspace enforces **anti-hallucination, traceable legal citation, and adversarial rigor** for legal research, compliance memos, case-law matrices, and academic legal writing.

## 1. Non-Negotiable Epistemic Rules
1. **Four-Layer Separation**: Every research note and memo MUST explicitly distinguish:
   - `[FACT]` — Verified statutory text, official agency releases, or court-found facts (never mix a party's allegation with a judicial finding).
   - `[DOCTRINE]` — Attributable scholarly or authoritative commentary (with pinpoint source).
   - `[INFERENCE]` — Structured legal reasoning applying rules to facts.
   - `[POSITION]` — The author's own recommendation or thesis claim.
2. **Zero Fabricated Authorities**: Never invent statutory clauses, docket numbers, journal page ranges, or statistical figures. When primary text is unavailable, mark the gap explicitly instead of interpolating from memory.
3. **No Abstract-Only Quoting**: Never cite an article's holding or quote text based solely on search snippets, titles, or abstracts. Only `T3` (Pinpoint Verified) entries may enter a final deliverable.
4. **Mandatory Counter-Examples & Sample Limits**: Actively search for opposing precedents, non-liability / no-violation control cases, and statutory exceptions. Always disclose sample limitations instead of over-generalizing.
5. **Preserve Originals**: Never overwrite signed directives, official source snapshots, or prior review versions; save revisions separately and append an audit log entry after every substantive milestone.

## 2. Modular Skill Routing
Load ONLY the Skill matching the current task stage:
- **Statute & Literature Verification** -> `skills/source-verification/SKILL.md`
- **Precedent Matrix & Counter-Example Audit** -> `skills/case-matrix-review/SKILL.md`
- **Deliverable Rigor & Red-Team Review** -> `skills/memo-rigor-audit/SKILL.md`

## 3. Execution Mode & Deduplication
- **Default**: Execute sequentially (`Statute Check -> Literature Verification -> Case Matrix -> Independent Counter-Argument & Citation Audit -> Oral Defense Drill`).
- **Multi-Agent Parallelism**: Trigger parallel subagents ONLY when explicitly requested by the user. When merging parallel outputs, deduplicate strictly by **case docket number** / **canonical citation ID** and resolve conflicting interpretations before writing to disk.
- **Deterministic Pre-Submission Gate**: Run `python scripts/audit_legal_citations.py --dir <workspace_dir>` before treating any draft as submission-ready.
- **Human Decision Boundary**: Final filing, formal submission, and external communication remain strictly the human author's decision.
