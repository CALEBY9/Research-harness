# `nature-polishing` Skill

[中文说明](README.md)

`nature-polishing` polishes, translates, or shortens existing academic text within its established argument, evidence boundaries, and citation intent. Follow the requested output language.

## What To Use It For

- Translate Chinese academic paragraphs into submission-ready English.
- Shorten long sentences and clarify the existing argument and paragraph connections.
- Adjust abstracts, introductions, results, discussions, or titles using Nature / Nature Communications / Nature Machine Intelligence article patterns.
- Route NMI separately to check its 3,500-word main text, 150-word abstract, six-display budget, code-review duties, and substantial conference-paper extension without importing flagship Nature numbers.
- For flagship Nature, Nature Communications, NMI, and other Nature Portfolio titles, preserve claim escalation, evidence-bound local interpretation, and cross-Results synthesis, distinguishing a necessary recap from redundant re-demonstration.
- For every Nature / Nature Portfolio target, apply a fast problem funnel, exact gap, literature tension, question-first novelty, and Introduction–Results alignment.
- For every Nature / Nature Portfolio target, keep one main discovery, one or two decisive supports or boundaries, only necessary core numbers, and a bounded payoff in the abstract. These three defaults were initially distilled from published NMI papers, with the Results–Discussion guidance further reinforced by flagship Nature comparisons, and generalized as Nature-style guidance; they are not official policy.
- Distinguish research-paper and methods-paper writing priorities.
- Check exaggerated claims, excessive causal language, defensive phrasing, and unnatural collocations (for standalone de-AI-fication, run `academic-humanizer` or `lieflat-less-ai-tone` separately).
- Sweep full or repeatedly revised manuscripts for terminology, unit, numeric-precision, and internal-claim drift.
- Audit Results for main-text necessity: separate core discovery and necessary support from robustness, heterogeneity, and alternative inference; allocate material across main text, captions, and SI; and make every addition trigger a deletion or replacement check.

## Method Sources

- Writing strategy: hourglass structure, reader workflow, and section roles from academic-writing course notes.
- Published article patterns: section moves from selected Nature and Nature Communications papers.
- Phrase support: expression families from Academic Phrasebank.

## Typical Requests

- "Translate this Chinese Results paragraph into Nature-style English, keeping it conservative."
- "Polish this abstract without changing facts or citation intent."
- "This introduction feels stilted and overly defensive; tighten its academic flow and phrasing." (Run `academic-humanizer` or `lieflat-less-ai-tone` separately afterward if AI-tell cleanup is also requested.)

## What You Need To Provide

- Source text, target section, paper type, and terms that must be preserved.
- Facts, data, citations, and specialized expressions that must not change.
- Desired output: rewritten text only, or rewritten text with change notes and risk flags.

## Outputs

- Ready-to-paste English rewrite or Chinese-English paired version.
- Key change notes: logic reordering, tone tightening, terminology alignment, and claim boundaries.
- A manuscript-wide consistency risk list, with mechanical warnings inspected in context before revision.
- For main-text compression, an optional result-allocation table, deletion record, statistics-location record, and claim-repetition map.
- Facts or citation intent that require author confirmation.

## Boundaries

- The skill does not add results, mechanisms, statistical significance, or citations not provided by the author.
- It does not exaggerate novelty, causality, or generality to sound more like Nature.
- Use `nature-writing` for new drafting or changed argument, paragraph architecture or evidence use; use `nature-paper-format` for layout-only work.

## Related Skills

- `academic-humanizer`: standalone post-writing/post-polishing English/bilingual academic de-AI-fication.
- `lieflat-less-ai-tone`: standalone strict Chinese whitelist de-AI cleanup (no opportunistic polishing).
- `humanizer-zh`: general Chinese de-templating.
- `nature-writing`: section-level drafting and argument rebuilding.
- `nature-response`: reviewer response and cover-letter language.
- `nature-statistics`: statistical text, figure legends, and statistical reviewer responses.
