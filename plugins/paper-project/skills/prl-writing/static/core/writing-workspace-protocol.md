# Managed writing workspace protocol

Use this protocol only for a selected managed workspace. Existing project conventions and the author’s requested write scope take precedence. Free-floating single-paragraph examples that the user does not want persisted may remain conversational.

## Establish readiness

Locate the selected project and its `.research/outputs/writing-<slug>/` workspace
with writing-project.yaml. Actual manuscripts, working drafts and confirmed snapshots belong there;
Bundled writing methods and templates remain in this skill. User/project supplementary material and confirmed style habits may live in project `.research/writing-materials/`.
Create only the requested draft workspace when needed; missing reusable material does not block ordinary cleanup
and does not trigger initialization or a retired zo2notes workflow. Work from the managed working draft,
never overwrite the external original or original backup. Legacy writing-library layouts require explicit setup migration.

## Per-paragraph evidence and style sequence

For every unresolved paragraph, follow this order:

1. Identify its inferential role and one to three search topics.
2. **Search material** with `scripts/writing_workspace.py` using the exact outputs workspace path: exact tags first, then title, summary, and paragraph text.
3. Select only directly relevant fragments and retain item key and source location.
4. Read active style habits applicable to the section and language.
5. **Draft the proposal** with the original paragraph as authority, material as evidence context, and confirmed habits as style constraints.

Disclose the fragments actually used. If none matches, state `No relevant material found`; absence does not block ordinary language cleanup.

## Evidence boundary

A material fragment is not permission for a silent citation, for presenting a literature result as the authors' own result, or for unsupported strengthening. Do not automatically add a citation. Report a relevant source as a citation suggestion and ask the user before changing citation content. Put missing, ambiguous, or conflicting evidence under `Evidence boundary`.

## Persistence

When the author has authorized writing, update only the designated working draft. A possible durable preference becomes a style-habit candidate; do not persist it until the user confirms it. Explicit durable instructions may be recorded immediately with disclosure. One-off content, evidence, or paragraph instructions are not habits.

When a confirmed habit replaces an active habit, retain the old record as `superseded`. Create a non-overwriting confirmed snapshot only if requested or required by the project and all paragraphs are resolved. Pending or skipped paragraphs allow only an explicitly requested `_partial` snapshot.
