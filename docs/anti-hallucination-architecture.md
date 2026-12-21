# Anti-Hallucination Architecture for Legal & Compliance AI Agents

Standard LLM prompting fails systematically in legal research, regulatory compliance, and academic legal writing because generative models optimize for **plausible fluency**, whereas legal work requires **falsifiable primary-source traceability**.

This document explains the four engineering failure modes `legal-research-guard` is designed to block.

---

## Failure Mode 1: Citation Hallucination & Abstract-Only Misquoting
- **What goes wrong**: When asked to support a legal argument, models frequently synthesize realistic-looking statute clauses, invent docket numbers, or cite an article's abstract as if it proved a nuanced doctrinal rule.
- **Architectural fix (T0–T3 Verification Ladder + Deterministic Gate)**:
  - Separate *discovery* (`T0` leads, `T1` abstracts) from *citation eligibility* (`T3` official full text + pinpoint pages/clauses).
  - Enforce the boundary programmatically via `scripts/audit_legal_citations.py`: any draft containing `[L02]` while `[L02]` is still `T0` or `T1` triggers a hard `FAIL` blocker.

## Failure Mode 2: Temporal Statutory Drift
- **What goes wrong**: Statutes and regulatory guidelines are amended frequently. Models regularly apply post-amendment wording to historical facts or quote repealed provisions from pre-training data.
- **Architectural fix (Dual Temporal Validity Check)**:
  - Every statutory record requires BOTH current validity (`In Force` / `Amended` / `Repealed`) AND temporal applicability to the target event date, verified against official legislative databases.

## Failure Mode 3: Confirmation Bias & Outcome-to-Duty Circularity
- **What goes wrong**: Prompting an agent to "find cases supporting liability" produces a biased case table where every precedent favors one side, media summaries are treated as judicial holdings, and a 20% equitable damages split is misread as proof of primary legal duty.
- **Architectural fix (Control-Group Mandate + Anti-Circularity + Docket Deduplication)**:
  - Case matrices require an explicit **Party Allegation vs. Court Finding** split so disputed pleadings never masquerade as proven facts.
  - At least one **Control / Non-Liability** case is required (audited automatically by the Python script) to force boundary testing.
  - Multi-instance rulings (first instance -> appeal -> retrial) are chained under canonical docket numbers so one dispute is never double-counted as multiple independent precedents.

## Failure Mode 4: Epistemic Blur (Facts vs. Doctrine vs. Inference)
- **What goes wrong**: Polished legal prose blends statutory text, one scholar's contested proposal, and the agent's own inference into one smooth paragraph—making review slow and hiding weak links.
- **Architectural fix (4-Layer Epistemic Separation + Red-Team Gate)**:
  - Working drafts tag `[FACT]`, `[DOCTRINE]`, `[INFERENCE]`, and `[POSITION]` explicitly.
  - Before final delivery, `memo-rigor-audit` forces a steel-manned opposing argument and 1–2 oral cross-examination questions targeting the draft's weakest assumption.
