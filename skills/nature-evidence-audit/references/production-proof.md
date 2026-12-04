# Production proof check

Use this mode for a paper in publisher production, an Author Query request, or
verification of a returned proof. The [Production Proof Integrity Gate](../../shared-references/production-proof-integrity-gate.md)
defines evidence, correction classes and acceptance. Default to `READ_ONLY_AUDIT`.
For authorized corrections also use the [revision granularity gate](../../shared-references/manuscript-revision-granularity-gate.md).

## Compare the accepted source and the proof

1. Identify the exact accepted version, current proof, relevant supplement and
   official query list. Record their locators and hashes. For a portal proof
   use a local copy or an authorized export. If an input is missing, continue
   the checks that have evidence and hold the affected acceptance decision.
2. For a DOCX/PDF accepted source and a PDF proof, run the local candidate
   comparator from the skill directory when `pdfplumber` 0.11 or later is available.
   A fresh output directory receives `proof_candidates.json` and, on request,
   a subdirectory of proof page images.

   ```powershell
   python -B scripts/proof_compare.py --accepted accepted.docx --proof proof.pdf --output-dir qa/proof_v1 --render-pages
   ```

   Whitespace, soft hyphens and common typographic ligatures are normalized.
   Hard hyphens, punctuation, numeric values and explicit script markers are
   retained. Candidates show DOCX paragraph/table-cell locations and PDF page
   bounds in points from the top-left. If the default order interleaves columns, try
   `--proof-text-flow` in a fresh output directory and verify the order against
   the page. `--accepted-text-flow` does the same for an accepted PDF. Verify
   hard line-end hyphens, running headers, floats and large reorders in context.
   A zero candidate count cannot clear a failed extraction or an unchecked surface.
3. Review material candidates using both artifacts. Check equation typography,
   OMML and structure via the equation gate. Reconcile table headings, per-cell
   values, notes and merged cells against rendered tables. Confirm caption-to-figure,
   citation-to-reference and supplement links. For a full proof audit, run
   [citation-to-reference correspondence](../../nature-academic-search/references/citation-parser.md#citation-to-reference-correspondence)
   on the proof's own visible citations and reference list. Use the accepted
   source to trace changes and recover the intended entry. The script compares extractable
   text, including table and caption text. Formula semantics, structural table
   parity, graphics and layout need separate checks. Baseline-raised PDF glyphs
   can extract as ordinary text. Check scanned pages, drawings, notes and unresolved
   reading order against the original. For LaTeX/HTML or unsupported extraction,
   use an authorized, traceable export or manual comparison and record coverage.
4. Use `nature-paper-format` for visual QA of the exact publisher artifact.
   The optional PNGs are inspection inputs. Record the proof hash, pages actually
   inspected and findings. Use `nature-polishing` only for identified local copyedits
   after scientific meaning is established.

## Handle publisher Author Queries

Start with the official query list or portal export. Reconcile it with inline
flags, annotations and the comparator's candidates. Preserve the publisher's ID,
transcribe the exact prompt and link duplicate occurrences to one row. Classify
by wording. IDs such as AQ1 and AQ2 are local to a proof. Marker detection alone
cannot establish complete query coverage or resolution.

| Query type | Evidence to check | English reply pattern once verified |
|---|---|---|
| Author names, affiliations, ORCID or corresponding author | Accepted title page and authoritative author/submission record. Check given/family-name tagging, diacritics and order. Escalate conflicting identity or authorship records. | “The author names and their given-name/family-name tagging are correct as shown.” Or “Please change [exact field] from [proof value] to [verified value].” |
| Regular Issue / Special Issue | Submission record, explicit journal correspondence or author-confirmed placement. For a Special Issue, confirm the exact title. | “Please publish this article in a regular issue.” Or “Please assign this article to the Special Issue ‘[verified title]’.” |
| Missing/uncited reference or metadata | Accepted text and bibliography plus full reference identity. Confirm intended citation placement. | “Please [insert/correct] [verified citation or entry] at [proof locator].” |
| Funding, conflict, ethics, availability or technical content | Author-owned disclosure, funder record, repository record or scientific evidence as applicable. | State the exact verified value or requested action specific to the query. |

Each row needs `query ID`, `proof locator`, `verbatim query`, `type`, `evidence
and locator`, `reply draft`, `author approval/status` and any `linked correction`.
Keep a confirmation or correction at `VERIFIED_DRAFT` until the author approves
it. Use `NEEDS_AUTHOR_CONFIRMATION` or `NEEDS_EVIDENCE` when unresolved. Leave the
publisher reply blank in those rows and tell the author what is needed. Record
`AUTHOR_APPROVED` when the author accepts the draft, and `ANSWERED` only from
author- or publisher-confirmed submission evidence. A
query-only request can deliver the AQ table without a full comparison.

## Verify the returned proof

Keep the candidate diff, adjudicated correction list and AQ replies available
for author review. Approval of individual corrections is separate from proof
submission. Check the returned proof against the accepted source and the approved
corrections. Compare with the prior proof to isolate newly introduced differences.
Recheck affected pages, cross-references and outstanding queries. Apply
`READY_TO_APPROVE` or `HOLD_PROOF` under the shared gate. Record unperformed
checks as `UNVERIFIED`.
