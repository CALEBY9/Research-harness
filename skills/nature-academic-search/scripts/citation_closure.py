"""Find author–year citation closure candidates in the visible text of a DOCX."""

import argparse
from collections import defaultdict
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET
from zipfile import BadZipFile, ZipFile


WORD = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
SKIP = {WORD + tag for tag in ("del", "moveFrom", "txbxContent", "altChunk")}
MANUAL_SURFACES = {WORD + tag for tag in ("footnoteReference", "endnoteReference", "txbxContent", "altChunk")}
YEAR = r"(?:(?:18|19|20)\d{2}[a-z]?|n\.d\.)"
YEARS = re.compile(rf"(?<!\w){YEAR}(?!\w)", re.I)
NAME_WORD = r"[^\W\d_]+(?:[-‑'’][^\W\d_]+)*"
NAME = rf"(?:(?i:da|de|del|della|di|dos|du|la|le|van|von)\s+)*{NAME_WORD}"
MONTHS = set("January February March April May June July August September October November December".split())
CITE = re.compile(
    rf"(?<![\w'’\-‑])(?P<author>{NAME})"
    rf"(?:\s+et\s+al\.|(?P<joint>\s*(?:\band\b|&)\s*{NAME}))?"
    rf"(?P<separator>\s*[, (]\s*|(?<=al\.)\s*)"
    rf"(?P<years>{YEAR}(?:\s*,\s*{YEAR})*)(?!\w)"
)
ENTRY = re.compile(r"^(?P<author>[^,()]+?)(?:,|\s+\()")
ENTRY_YEAR = re.compile(rf"(?:,\s*|\(\s*)(?P<year>{YEAR})(?=\s*(?:[.)]|$))", re.I)
AFTER_REFERENCES = re.compile(
    r"^(?:(?:fig(?:ure)?\.?|table)\s+\d+\s*[.:]|"
    r"(?:appendix|supplementary materials?|acknowledg(?:e)?ments?)\b)", re.I
)


def visible_nodes(element):
    for child in element:
        if child.tag not in SKIP:
            yield child
            yield from visible_nodes(child)


def document_paragraphs(document):
    body = document.find(WORD + "body")
    if body is None:
        raise ValueError("DOCX has no document body")
    paragraphs = []
    for node in visible_nodes(body):
        if node.tag == WORD + "p":
            parts = []
            for item in visible_nodes(node):
                if item.tag == WORD + "t":
                    parts.append(item.text or "")
                elif item.tag in {WORD + "tab", WORD + "br", WORD + "cr"}:
                    parts.append(" ")
                elif item.tag == WORD + "noBreakHyphen":
                    parts.append("‑")
            paragraphs.append(" ".join(unicodedata.normalize("NFC", "".join(parts)).split()))
    return paragraphs


def key(author, year):
    author = author.replace("’", "'").replace("‑", "-")
    return author.strip().casefold(), year.casefold()


def reference_range(paragraphs, heading, end_paragraph):
    headings = [i for i, text in enumerate(paragraphs) if text.casefold() == heading.casefold()]
    if len(headings) != 1:
        raise ValueError(f"Expected one bibliography heading {heading!r}, found {len(headings)}")
    first = headings[0] + 1
    inferred_end = next(
        (i for i in range(first, len(paragraphs)) if AFTER_REFERENCES.match(paragraphs[i])),
        len(paragraphs),
    )
    end = inferred_end if end_paragraph is None else end_paragraph
    if not first < end <= len(paragraphs):
        raise ValueError("Bibliography bounds include no paragraphs or exceed the DOCX")
    return first, end


def collect_references(paragraphs, first, end):
    references = defaultdict(list)
    unparsed = []
    for i in range(first, end):
        text = paragraphs[i]
        if not text:
            continue
        author = ENTRY.match(text)
        year = ENTRY_YEAR.search(text)
        location = {"paragraph": i + 1, "text": text[:160]}
        if author is None or year is None:
            unparsed.append(location)
        else:
            references[key(author["author"], year["year"])].append(location)
    return references, unparsed


def author_options(text, match):
    author = match["author"]
    joint = match["joint"] or ""
    yield author
    if joint:
        yield author + joint
    # Keep multiword names as alternatives until matching.
    for token in reversed(text[:match.start("author")].split()):
        previous = re.split(r"[([{;]", token)[-1]
        if not re.fullmatch(NAME_WORD, previous):
            break
        if previous[0].isupper():
            author = previous + " " + author
            yield author + joint
        elif previous in {"and", "for", "of", "the"}:
            author = previous + " " + author
        else:
            break
        if previous != token:
            break


def collect_citations(paragraphs, first, end):
    citations = defaultdict(list)
    uncovered = []
    for i, text in enumerate(paragraphs):
        if first <= i < end:
            continue
        covered = set()
        for match in CITE.finditer(text):
            author = match["author"]
            if not any(letter.isupper() for letter in author) or (
                author in MONTHS and not match["separator"].strip()
            ):
                continue
            options = tuple(author_options(text, match))
            name_end = match.end("joint") if match["joint"] else match.end("author")
            start = name_end - len(options[-1])
            stop = match.end()
            if "(" in match["separator"] and text[stop:stop + 1] == ")":
                stop += 1
            location = {"paragraph": i + 1, "text": text[start:stop]}
            for year in YEARS.finditer(match["years"]):
                author_keys = tuple(key(label, year[0]) for label in options)
                citations[author_keys].append(location)
                covered.add(match.start("years") + year.start())
        for year in YEARS.finditer(text):
            if year.start() not in covered:
                excerpt = text[max(0, year.start() - 32):year.end() + 32]
                uncovered.append({"paragraph": i + 1, "text": excerpt})
    return citations, uncovered


def records(items, keys):
    return [
        {"first_author": author, "year": year, "locations": items[author, year]}
        for author, year in sorted(keys)
    ]


def scan(path, heading="References", end_paragraph=None):
    raw = path.read_bytes()
    with ZipFile(BytesIO(raw)) as docx:
        document = ET.fromstring(docx.read("word/document.xml"))
    paragraphs = document_paragraphs(document)
    first, end = reference_range(paragraphs, heading, end_paragraph)
    references, unparsed = collect_references(paragraphs, first, end)
    groups, uncovered = collect_citations(paragraphs, first, end)
    if not references or not groups:
        raise ValueError("No supported reference entries or in-text author–year citations found")
    citations = defaultdict(list)
    ambiguous_labels = []
    for options, locations in groups.items():
        matching = [option for option in options if option in references]
        if len(matching) > 1:
            ambiguous_labels.append({"alternatives": matching, "locations": locations})
        selected = matching[-1] if matching else options[0]
        citations[selected].extend(locations)
    return {
        "path": str(path.resolve()),
        "sha256": sha256(raw).hexdigest(),
        "status": "CANDIDATES_FOR_REVIEW",
        "reference_paragraphs": {"heading": first, "last": end},
        "reference_entries_parsed": sum(map(len, references.values())),
        "citation_occurrences_parsed": sum(map(len, citations.values())),
        "unmatched_citation_candidates": records(citations, citations.keys() - references.keys()),
        "uncited_reference_candidates": records(references, references.keys() - citations.keys()),
        "ambiguous_reference_keys": records(references, [k for k in references if len(references[k]) > 1]),
        "ambiguous_citation_labels": ambiguous_labels,
        "unparsed_reference_paragraphs": unparsed,
        "uncovered_years_or_dates": uncovered,
        "manual_surfaces_present": sorted({
            node.tag.removeprefix(WORD)
            for node in document.iter()
            if node.tag in MANUAL_SURFACES
        }),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("docx", type=Path)
    parser.add_argument("--heading", default="References", help="Exact visible bibliography heading")
    parser.add_argument("--end-paragraph", type=int, help="Last bibliography paragraph, inclusive and 1-based")
    args = parser.parse_args()
    try:
        report = scan(args.docx, args.heading, args.end_paragraph)
    except (OSError, ValueError, KeyError, ET.ParseError, BadZipFile) as exc:
        parser.exit(2, f"Citation scan unavailable: {exc}\n")
    json.dump(report, sys.stdout, ensure_ascii=True, indent=2)
    print()


if __name__ == "__main__":
    main()
