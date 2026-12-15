# Kill Argument Report — The Oracle Comes First: A Pre-Registered Audit of CLIP-Based Labels for Chinese Ornaments

**Date**: 2026-12-14
**Reviewer model**: gpt-6-astra (reasoning effort: ultra) — fresh threads, no codex-reply
**Attack thread**: 01a27458-e062-78c1-9e06-534d6d504256
**Adjudicator thread**: 01a2745e-c461-7bf3-8175-a18ae053d4fb
**Verdict**: FAIL (`reason_code: unresolved_critical`)

## Net assessment

**No — the paper would not survive this attack as a validated diagnostic of code-purity reliability.** Its evidence supports the narrower finding that two configurations failed a declared crop-level agreement rule. The current text recognizes permutation invariance and the absence of patch-level ground truth, yet still presents gate failure as establishing that purity cannot be interpreted as a property of the codes. The four partial answers reflect substantive caveats and intentional scope choices, not resolution of the headline objection. An operational decision to abstain is defensible; its effectiveness at identifying misleading purity remains undemonstrated.

## Attack memo (verbatim)

> The central contribution is an unvalidated diagnostic: the paper never establishes that its agreement gate detects errors in the code-purity measurement it is supposed to protect. Purity is defined over activation patches as the maximum within-code concept frequency (sections/3_method.tex:14), whereas the gate evaluates named-concept agreement on whole crops (sections/3_method.tex:26). Nevertheless, gate failure is presented as grounds for declaring the resulting purity uninterpretable as a property of the codes (sections/4_experiments.tex:97). The missing connection is fundamental: a fixed permutation of concept names can reduce agreement to zero while preserving every code's purity exactly. Thus, failure of label identity does not establish distortion of semantic concentration. The empirical analysis supplies no calibration of this relationship. Its human reference propagates each crop's entire label set to every patch, leaving the actual patch-level concepts unobserved (sections/4_experiments.tex:102). It therefore cannot determine whether the gate rejects accurate purity measurements or successfully identifies misleading ones. Observing 10/27 and 13/27 agreements below a chosen cutoff establishes that a stopping rule fired; it does not validate that rule as a diagnostic of measurement reliability. Preregistration fixes the decision in advance but supplies none of this missing evidence. The paper consequently offers no demonstrated connection between its principal experimental finding and the codebook-semantics measurement that motivates its claimed contribution.

## Adjudication (per-point)

### Point P_1: Crop-level agreement does not validate patch-level purity

**Attack claim**: The gate evaluates named-concept agreement on whole crops, while purity measures concept concentration within activation patches; no demonstrated relationship connects these two measurement units.

**Verdict**: still_unresolved

**Evidence (or lack of)**: sections/3_method.tex:14–17 defines patch-level purity; sections/3_method.tex:26–29 specifies crop-level agreement. No assumption, bound, or experiment establishes transfer between them. sections/4_experiments.tex:104 expressly acknowledges the absence of a validated shared patch-level target. Calling the gate lenient does not supply this connection.

**Severity if unresolved**: critical

**If unresolved, recommended fix**: Evaluate the oracle on independently annotated activation regions and test whether crop-level agreement predicts errors in the corresponding patch-level purity.

### Point P_2: Label-identity failure need not distort purity

**Attack claim**: A fixed permutation of concept names can destroy agreement while preserving every code's purity, so gate failure alone cannot establish distortion of semantic concentration.

**Verdict**: partially_answered

**Evidence (or lack of)**: sections/4_experiments.tex:109–111 explicitly acknowledges permutation invariance and reframes the gate as supporting a stop decision. Nevertheless, sections/4_experiments.tex:97 still infers that purity cannot describe the codes. The intentional abstention policy is sustainable; treating its failure as evidence of unreliable numerical purity is not. Disclaiming proof that codes lack semantics answers a different objection.

**Severity if unresolved**: critical

**If unresolved, recommended fix**: State consistently that failed named-label validation triggers a chosen abstention policy without establishing purity distortion, and include a fixed-name-permutation control in diagnostic validation.

### Point P_3: The human recomputation is not a patch-level reference

**Attack claim**: Propagating each crop's complete human label set to every patch leaves the actual patch concepts unobserved, preventing the recomputation from establishing whether CLIP purity is accurate.

**Verdict**: partially_answered

**Evidence (or lack of)**: sections/4_experiments.tex:102–105 confirms propagation, rejects directional calibration from the resulting gap, and limits the finding to crop-label/code-histogram association. sections/6_conclusion.tex:18 explicitly requires independent activation-region annotations. This intentional restriction is sustainable for the association statistic, but it leaves the attack's missing-reference objection intact.

**Severity if unresolved**: major

**If unresolved, recommended fix**: Collect independent activation-region annotations, including background, and recompute human and CLIP purity on identical regions with the same concept-assignment convention.

### Point P_4: Gate failures do not demonstrate diagnostic performance

**Attack claim**: Observing 10/27 and 13/27 agreement below the cutoff establishes rule execution, but does not show whether the gate rejects accurate purity or detects misleading purity.

**Verdict**: partially_answered

**Evidence (or lack of)**: sections/4_experiments.tex:18–20 correctly limits the result to a rule firing on this sample; sections/3_method.tex:29 intentionally calls 50% an operational minimum. However, no analysis relates gate outcomes to independently measured purity error. Annotator robustness and permutation-null results cannot provide that calibration. The descriptive scope is sustainable; the claimed measurement diagnostic remains unvalidated.

**Severity if unresolved**: critical

**If unresolved, recommended fix**: Measure gate decisions against independently established purity error across labelers or controlled error mechanisms, including name permutations and class collapse, and report both false rejections and missed errors.

### Point P_5: Preregistration does not establish measurement validity

**Attack claim**: Fixing the threshold and stopping rule in advance prevents post-hoc choice but supplies no evidence that the rule diagnoses the purity-measurement failures motivating the claimed contribution.

**Verdict**: partially_answered

**Evidence (or lack of)**: sections/3_method.tex:35–37 intentionally positions the contribution as an operational implementation. sections/5_discussion.tex:15 correctly identifies preregistration's protection against post-hoc tuning. Yet sections/5_discussion.tex:9–11 still says the gate resolves the ambiguity and establishes untrustworthiness for this measurement. The procedural contribution is sustainable; those stronger validity claims are not.

**Severity if unresolved**: major

**If unresolved, recommended fix**: Separate preregistration's procedural benefit from diagnostic validation and frame the contribution consistently as a reproducible crop-label acceptance audit unless purity-error calibration is supplied.

## Summary

Total rejection points: 5
- answered_by_current_text: 0
- partially_answered: 4
- still_unresolved: 1

## Top action items

1. **Establish a common measurement target:** obtain independent activation-region labels, including background, and compute comparable human and oracle purity on the same units.
2. **Validate the diagnostic relationship:** measure how agreement and the proposed cutoff relate to actual purity error, explicitly testing purity-preserving name permutations and concentration-distorting errors.
3. **Align every headline claim with the evidence:** until that validation exists, describe the gate as a preregistered abstention policy and remove claims that its failure establishes numerical purity unreliability.

## Recommendation

The single still-unresolved point (P_1) is research-level, not purely writing-level: the paper needs an independent activation-region annotation to establish that crop-level agreement tracks patch-level purity error — a measurement-validity experiment, not a wording change. The four partial answers already reflect the Route-A scope retraction, but four of them carry critical/major severity because the text still asserts (at sections/4_experiments.tex:97 and sections/5_discussion.tex:9–11) that gate failure *establishes* purity unreliability, rather than merely *triggering an abstention policy*. The cheapest convergence step is the writing half of action item 3: replace those "gate failure ⇒ purity cannot be a code property" sentences with "gate failure ⇒ we decline to interpret purity", which converts the critical/major partials toward minor or resolved; the residual P_1 then becomes an explicit open problem to log in the conclusion/limitations.
