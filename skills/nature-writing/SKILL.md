---
name: nature-writing
description: Draft or substantively reconstruct Chinese or English manuscripts, thesis chapters and first-submission materials from author evidence. Use for 论文正文、毕业论文、摘要、引言、Results、讨论 and submission. Substantive Methods drafting uses nature-methods. Language edits use nature-polishing, standalone de-AI uses academic-humanizer/lieflat-less-ai-tone, and formatting uses nature-paper-format.
---

# Nature-Style Scientific Writing — Router

## Internal Research Agent capability

Within Research Agent, this skill is an internal drafting module; reuse the task, evidence, and allocation already selected by Research Agent.
When invoked directly, follow [the collaboration policy](../nature-shared/core/model-collaboration.md): by default the active authorized host drafts, revises, and fact-checks manuscript prose directly without blocking on another agent. Only dispatch to another agent (e.g., `antigravity` for submission-grade drafting/polishing, or `codex` for independent fact/evidence verification; do not dispatch core manuscript prose or substantive scientific review to `zcode`/GLM) via Orca (`orchestration` / `orca-cli`) when the user explicitly requests cross-agent drafting or review in an Orca-managed session and the task exceeds the net-gain threshold in the collaboration policy—keep localized edits in the active host, and pass only compact pointers (accepted argument, section role, and authoritative evidence file paths).


Use [`nature-methods`](../nature-methods/SKILL.md) for substantive Methods logic, drafting or reconstruction, including thesis chapters. For a whole manuscript, integrate the Methods produced under that skill with the Results, terminology and journal structure. Reuse the author's outline and authoritative evidence for the other sections.

This skill is split into two layers:

- A **static layer** under `static/` that holds versioned, reusable content fragments (core stance + workflow, paper-type playbooks, per-section drafting guidance, initial-submission guidance, language-specific rules, per-journal style).
- A **dynamic layer** (this file plus `manifest.yaml`) that detects the request's axes and loads only the fragments needed for the current job.

Load only the fragments and references relevant to the current section/deliverable on demand (for example `references/environmental-paper-cards.md`, `references/environmental-manuscript-patterns.md`, or `templates/submission/*.tex`); do not force sequential loading of all 15–20 static/core files before drafting a single passage.

## Routing protocol

For a new task, resolve the relevant routes below. For follow-up edits, reuse established choices and loaded guidance; read additional fragments when the task changes.

### 1. Load only what this drafting task needs

Consult [manifest.yaml](manifest.yaml) to locate the fragments matching this request (`task`, `paper_type`, `section`, `language`, `journal`). Read `static/core/stance.md` and `static/core/workflow.md` for full-manuscript or multi-section drafting; for a focused single-section or paragraph draft, load only the matching section, journal, and language fragments plus `../nature-shared/core/evidence-authority.md` when claims/versions are at issue instead of preloading every `always_load` and shared doc. Use bounded reads where needed.

### 2. Detect the axis values for this request

For each axis in the manifest, decide the value using the manifest's `detect:` hint and the user's input:

- `task` — manuscript / thesis / submission-package. Use `thesis` for graduation-thesis or dissertation content and chapter architecture. Use `submission-package` for first-submission materials, never for revision correspondence.
- `paper_type` — research / methods / hypothesis / algorithmic / review. Default: research.
- `section` — abstract / intro / related-work / method / experiments / discussion / conclusion / title. May be multiple. Ask the user if it is ambiguous and matters for the draft.
- `language` — zh / en / zh-to-en. Follow the requested output language; use `zh` for Chinese drafting and `zh-to-en` only when English output is requested from Chinese notes. Chinese input alone is not a translation request.
- `journal` — nature / nature-family / nat-comms / nat-mach-intell / generic.
  Default: generic. Use `nature` only for the flagship journal Nature,
  `nat-comms` for Nature Communications, `nat-mach-intell` for Nature Machine
  Intelligence (NMI), and `nature-family` for other Nature Portfolio titles or
  an unspecified Nature-family request.

Keep the detected axis values internal by default. Surface only a material
ambiguity that would change the deliverable, scientific framing, or target
journal; do not expose routine router metadata.

### Polishing boundary

If the user supplies an existing abstract, introduction, or other passage and
asks only for language polishing, translation, concision, or a same-argument
wording rewrite, route to `nature-polishing`. Do not run this skill's full
planning, confirmation, or claim-evidence workflow for that request.
Apply the relevant section owner when drafting or changing its architecture,
argument, evidence use or claim strength. This skill owns initial submission materials.

### 3. Load the matching fragments

For each axis value, Read the file mapped in the manifest. Skip the `section` axis when the task is `submission-package` or when the user explicitly asks for a free-floating argument paragraph with no section context.

For `task=thesis`, load the thesis task and matching language fragments. Use the
author's chapter plan. The thesis fragment owns chapter-level adaptations.
Load article-specific templates only for a requested article-format component.

Do **not** read every fragment in `static/`. Load only what step 2 selected.

### 4. Draft using the loaded material

Apply the loaded fragments in this priority order:

1. Core stance + intake (`static/core/stance.md`) — surface missing claim / evidence / boundary before drafting.
2. Paper-type playbook — argument chain, drafting order.
3. Section-specific drafting rules and structure.
4. Task-specific submission rules when `task=submission-package`.
5. Journal-specific framing and constraints.
6. Language-specific sentence and paragraph rules (apply last).

For multi-section drafting, use `static/core/workflow.md` after the polishing-boundary check. For a focused passage, consult the relevant part only when the argument or supporting evidence needs it. Reuse an already settled argument, outline, and
terminology rather than reconfirming them; apply the thesis fragment's
adaptations for chapter work.

When the author asks to compare scientific mainlines, or the contribution is
genuinely unsettled, read `references/scientific-positioning.md`. Use it to
compare added knowledge and discriminating observations, not to reopen a
confirmed question for every Introduction or language edit.

For literature-dependent drafting or substantive reconstruction, consult
`nature-literature-kb` first and reuse already verified local sources. Before
drafting, automatically execute its context-reading route and follow needed
continuations; recovering the source context is part of writing, not a command
for the author to run. Apply the reading choices in `static/core/workflow.md`.
Use the adapter's unified `research_papers` route with useful English query
variants; extraction batches are internal storage details. Keep notes and
design references separate from verified scientific support.
Select relevant published exemplars from the local corpus or existing
source-linked references; environmental work uses
`references/environmental-manuscript-patterns.md`. Prioritize the author's
Nature/Science/Cell and field-leading examples when article type, evidence and
section match. Learn the whole manuscript's scientific story, with Abstract,
Introduction and Discussion as the priority: how the paper selects its central
contribution, makes the question matter, progresses through findings, and changes
the reader's understanding. Read those sections together and inspect the
supporting Results/figures, or reuse a sufficient source-linked distillation.
Study titles, design, methods, analyses, visuals and other useful features as
the task needs them. Apply the narrative-learning step in
static/core/workflow.md; the present study supplies its own facts and claims.
Expand externally for a concrete gap; do not wait for a separate learning request.

When developing the present manuscript from several original studies, resolve
the installed `research-agent` through the available skill catalogue and read
its `references/source-grounded-synthesis.md`. It supplies evidence reasoning,
not another writing owner. Use the actual installed path: local support skills
and Nature skills may reside under different installation roots.

For any Discussion drafting or substantive restructuring, read
`../nature-shared/core/discussion-argument-language.md`. It distinguishes
integrated interpretation, literature positioning, claim-specific boundaries
and useful next tests. It is writing guidance, not journal policy.

For `task=manuscript`, when drafting or restructuring Results or compressing its
main text, also load `../nature-shared/core/main-text-discipline.md` before building
the paragraph map. Classify every result by function, allocate it across main
text, captions, Methods/source data, and SI, then draft the shortest sufficient
evidence chain. Do not equate a complete analysis record with a complete main
text.

For `task=manuscript`, when the target is flagship Nature, Nature Communications,
Nature Machine Intelligence, or another Nature Portfolio title, load the matching shared
Nature-style corpus guidance for the section being drafted:

- Results or Discussion →
  `../nature-shared/core/nature-results-discussion.md`
- Introduction or whole-manuscript narrative →
  `../nature-shared/core/nature-introduction.md`
- Abstract → `../nature-shared/core/nature-abstract.md`

Use these files for claim escalation, question-chain alignment,
discovery-centred compression, and synthesis. They were initially distilled
from published NMI papers and generalized as Nature-style defaults; do not
present them as official policy, and let the target journal's current rules
override them.

For `task=submission-package`, follow `static/fragments/task/submission-package.md` and `references/submission-package.md` instead. Build the deliverable matrix and readiness audit; do not force manuscript paragraph architecture onto administrative submission materials.

If essential evidence or boundary is missing, report the issue separately and
hold the affected prose rather than inventing content. Use placeholders only
when the author requests a scaffold; follow `static/core/output-format.md`.

For claim-bearing drafting, manuscript version rebasing, or any submission-
readiness statement, also load
`../nature-shared/core/evidence-authority.md`. Separate evidence availability
from claim support before prose is written. Missing or unchecked support is
`HOLD_FOR_EVIDENCE`; direct contradiction is `REJECT_OR_REMOVE`; only admitted
or explicitly bounded claims may enter the clean draft. The author retains the
decision over the research question, dominant claim, rivals, falsifier,
negative-result interpretation, and any story rebase.

### 5. Reach for references only when needed

The files under `references/` are deep references and the example library, not defaults. Open them on demand per the `references.on_demand` table in the manifest. Typical triggers:

- The user asks for a concrete example or template → `references/examples/index.md`.
- A section's draft has structural problems that the section fragment alone does not explain → the matching `references/<section>.md`.
- The user needs a broad-audience `Nature` abstract opening or asks about a `summary paragraph` → `references/nature-summary-paragraph.md`.
- The user asks "does this paragraph flow?" → `references/paragraph-flow.md`.
- The user asks for a self-review or rejection-risk audit → `references/paper-review.md`.
- The user asks what belongs in the main text, captions, or SI; wants a shorter
  Results section; or is adding reviewer-driven explanation →
  `../nature-shared/core/main-text-discipline.md`.
- The user requests a complete first-submission package, templates, or a submission-readiness audit → `references/submission-package.md`.
- The target is the flagship journal Nature and exact submission or formatting
  requirements matter → `../nature-shared/journal-formats/nature.md`.
- The target is Nature Machine Intelligence and exact content-type, submission,
  data/code or production requirements matter →
  `../nature-shared/journal-formats/nature-machine-intelligence.md`.
- Any Nature / Nature Portfolio target needs Results claim progression,
  evidence-bound interpretation, robustness placement, or Discussion synthesis
  → `../nature-shared/core/nature-results-discussion.md`.
- Any Nature / Nature Portfolio target needs an Introduction funnel, exact gap,
  literature logic, question-first novelty, study roadmap, or alignment with
  Results → `../nature-shared/core/nature-introduction.md`.
- Any Nature / Nature Portfolio target needs abstract evidence-chain,
  main/supporting-claim, numeric-result, or final-payoff decisions →
  `../nature-shared/core/nature-abstract.md`.
- The work involves regulated or specialist research compliance →
  `../nature-shared/core/research-compliance.md`.

## Submission boundary

- `nature-writing` owns **initial submission** materials prepared before peer review.
- `nature-response` owns revision cover letters, rebuttals, point-by-point responses, marked manuscripts, appeals, and other post-decision correspondence.
- Route graphical abstracts and TOC graphics to `nature-figure`; route simulated pre-submission peer review to `nature-reviewer`.

## Why this split

- The static layer is versioned and reviewable. Adding a new journal style, paper type, or section is one new file plus one manifest line.
- The dynamic layer keeps each invocation cheap: only the fragments relevant to this draft enter context, instead of the full multi-thousand-line reference set.
- The router itself is short on purpose. Update fragments, not this file, when adding scope.
- This structure mirrors `nature-polishing` so shared content can later be lifted into a `nature-shared/` layer used by both skills.
