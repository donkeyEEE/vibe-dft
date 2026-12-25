# `prl-writing` skill

[中文说明](README.md)

`prl-writing` polishes, restructures, or translates physics manuscripts using compact PRL argument logic while preserving the author's facts, evidence boundaries, and citation intent.

## Core logic

The skill reconstructs the inference before editing sentences:

`condition or question -> central claim -> decisive evidence -> boundary -> physical consequence`

It checks whether predictions are distinguished from observations, mechanism claims have discriminating controls, quantitative claims retain their operational definitions and uncertainty, model assumptions remain visible, and the main text contains every indispensable logical link.

## Outputs

- A numbered revision map before editing multi-paragraph input.
- One-paragraph-at-a-time `Original` / `Proposed` / `Why changed` review.
- Accept mixed decisions in one reply, including moves across paragraphs. Track permission to edit Markdown and Word separately.
- Show the assembled paragraph once its changes are resolved. Label incomplete previews as drafts.
- Direct polished prose and revision notes when the user explicitly requests one-shot mode.

## Boundaries

The skill does not invent data, mechanisms, statistics, citations, or novelty. Corpus-derived patterns are writing defaults rather than APS mandates; current official APS guidance controls submission requirements.

## Physical Review Introductions

`prl-writing` drafts or restructures evidence-grounded Introductions for the
Physical Review journal family. It always uses `SKILL.md` and the three
references under `references/writing/`.

The skill accepts a user draft or research material. It may retrieve literature
only with the user's explicit permission. Whole-Introduction work produces an
argument map before grounded prose; single-paragraph work may proceed directly.

For multi-paragraph input, the skill first presents a numbered `P1`, `P2`, ...
revision map. After confirmation, it reviews one paragraph at a time with the
complete original and selectable `C1`, `C2`, ... changes containing `Before`,
`After`, and `Why`. Each paragraph may be accepted, revised, kept verbatim, or
skipped before final consolidation. An explicit one-shot request bypasses the
intermediate decisions. Before generated prose is shown, a selective embedded
`$humanizer:humanizer` pass removes AI-writing patterns without changing its
supported scientific content; user originals and locked paragraphs are never
sent to that pass.
