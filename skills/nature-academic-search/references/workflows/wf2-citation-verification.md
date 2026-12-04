# Workflow 2: Citation Verification

**Purpose:** Check a manuscript's citation-to-reference correspondence and
verify the requested bibliographic metadata.

**Uses:**
- [Citation Parser](../citation-parser.md) — extraction strategies per source format.
- [Dedup Engine](../dedup-engine.md) — collapse duplicate candidate matches before classification.

## Procedure

1. **Bind the input and the check.** For whole-manuscript checks, follow
   [citation-to-reference correspondence](../citation-parser.md#citation-to-reference-correspondence)
   on the exact artifact. Read the body, captions, tables and applicable notes
   independently of the reference list. A request about one citation uses only
   the relevant occurrence, entry and source.
2. **Resolve each citation:**
   - DOI → `search_crossref` or `get_paper_by_doi`
   - PMID → `pubmed_fetch_articles`
   - arXiv ID → `search_arxiv`
   - Title + first author → `pubmed_search_articles` or `search_crossref`
3. **Compare** retrieved metadata vs. document metadata (title, authors/order, journal, year, volume/issue, pages or article number, DOI). If sources disagree on author order, check the original published byline and any correction before changing the citation or bibliography. Load [field-level verification](../reference-verification/guide.md) for batch discrepancies, mismatched DOI/title, early-access changes or correction requests. Reuse these lookup records; do not repeat the search as a second owner pass.
4. **Classify** into: `verified` | `mismatch` | `not_found` | `suspicious` | `manual_needed`.
   See [Citation Parser: Classification Labels](../citation-parser.md#classification-labels) for criteria.
5. **Generate report:**
   - Record the audited version and coverage. Report citation matching separately
     from metadata verification and resolve or disclose remaining discrepancies.
   - Detail table: each reference with status, DOI/PMID, resolution notes.

## Error Modes

- **Unsupported document format:** report and request .docx, .tex, or .txt.
- **All references manual_needed:** document may lack identifiers; suggest adding DOIs or PMIDs to the manuscript.
- **MCP tools partially unavailable:** flag affected references as `manual_needed`.
