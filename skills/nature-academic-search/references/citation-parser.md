# Citation Parser

Strategy reference for extracting citations from documents. Used by Workflow 2 (Citation Verification).

## Citation-to-reference correspondence

Record the exact path and hash for a whole-manuscript audit. Inventory visible
citations from body text, captions, tables and applicable notes before comparing
them with the bibliography. Use the artifact's visible field results. Keep
embedded citation-manager metadata as a separate source when resolving a
discrepancy. For every citation check for one matching entry and for each entry
check for a citation or a documented reason it is listed. Verify keys with
suffixes, identical first-author/year combinations and institutional authors in
context. Record missing entries, mismatched keys, uncited entries and unresolved
coverage with locators. Use DOI and title to establish identity when a citation
key changed.

For author–year DOCX with one entry per paragraph, the read-only
[candidate scanner](../scripts/citation_closure.py) extracts both sets separately:

```text
python -B scripts/citation_closure.py "final manuscript.docx"
```

Confirm its bibliography boundaries. Use `--heading` for a different heading or
`--end-paragraph` for an explicit last paragraph. Locations are 1-based visible
Word XML paragraphs, including table cells. Review unmatched and ambiguous keys,
unparsed bibliography paragraphs, uncovered years, and flagged surfaces. Check
corporate aliases, multi-author collisions and bibliography styles outside the
script's coverage in the document. The script reads visible main-document text.
For PDF/HTML proof, numbered references, separate bibliography files or
unsupported DOCX layouts, extract both sets using the appropriate format and
inspect unresolved locations. An empty candidate list or a failed extraction
cannot certify complete correspondence.

## Extraction by Source Format

### .docx

**Method:** Use python-docx to iterate paragraphs. For each paragraph, apply regex patterns below in order.

**Preprocessing:** Read displayed field results and surrounding text. When
extracting DOCX XML, ignore field instructions and tracked deletions while
preserving the visible citation. Strip inline Zotero markers such as
`{citation:1}` from identifier searches and flag a placeholder without a
displayed citation for review.

**Regex patterns** (apply to cleaned text):

| Pattern | Target | Example |
|---------|--------|---------|
| `10\.\d{4,}/[^\s]+` | DOI | `10.1038/nature14539` |
| `PMID:?\s*\d{7,8}` | PMID | `PMID: 28344011` |
| `PMCID:?\s*PMC\d+` | PMCID | `PMCID: PMC5390525` |
| `arXiv:\s*\d{4}\.\d{4,}(v\d+)?` | arXiv ID | `arXiv: 1706.03762v7` |

### .tex / .bib

**Method:** Read file as text. Apply patterns:

| Pattern | Target |
|---------|--------|
| `\\cite\{([^}]+)\}` | Citation keys (comma-separated) |
| `\\bibitem\{([^}]+)\}` | Bibitem keys |
| `@article\{([^,]+),` | BibTeX entry keys |
| `doi\s*=\s*\{([^}]+)\}` | DOI in BibTeX |
| `pmid\s*=\s*\{([^}]+)\}` | PMID in BibTeX |

**Resolution:** Citation keys → resolve via .bib file `@article` entries. If standalone .tex without .bib, flag as `manual_needed`.

**natbib/biblatex:** `\\citep`, `\\citet`, `\\textcite` all reduce to `\\cite` semantics for key extraction.

### .txt

**Method:** Line-by-line scan. Apply the same DOI/PMID/arXiv regex patterns as .docx.

**Edge cases:**
- Paste-imported references may have line-wrapping that splits DOIs. Before scanning, join lines where the previous line ends mid-DOI pattern (no terminal punctuation, next line starts with alphanumeric).
- References without identifiers: extract first line as candidate title, mark for title+author resolution via MCP search.

## Resolution Priority

For each extracted reference:
1. DOI → `get_paper_by_doi` or `search_crossref`
2. PMID → `pubmed_fetch_articles`
3. arXiv ID → `search_arxiv`
4. Title + first author → `pubmed_search_articles` or `search_crossref`
5. Citation key only (unresolvable from .bib) → `manual_needed`

## Classification Labels

| Label | Condition |
|-------|-----------|
| `verified` | Retrieved metadata matches document metadata (title + journal + year all match) |
| `mismatch` | Retrieved metadata exists but conflicts with document |
| `not_found` | No match found in any database |
| `suspicious` | Match found but metadata incomplete (e.g., missing DOI, only partial title match) |
| `manual_needed` | Cannot resolve to a database query (no DOI/PMID, title too generic) |
