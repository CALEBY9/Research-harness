"""Create a read-only text delta inventory for an accepted DOCX/PDF and PDF proof."""

import argparse
from collections import Counter
from dataclasses import dataclass, field
from difflib import SequenceMatcher
import hashlib
import json
from pathlib import Path
import re
import unicodedata
from xml.etree import ElementTree as ET
from zipfile import ZipFile


WORD = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
MATH = "{http://schemas.openxmlformats.org/officeDocument/2006/math}"
BBOX_KEYS = ("x0", "top", "x1", "bottom")
TOKEN = re.compile(r"[_^]\{[^{}\s]\}|\d+(?:[.,]\d+)*|[^\W\d_]+|[^\s]")
CAPTION = re.compile(r"^\s*(?:fig(?:ure)?\.?|table|图|表)\s*\d+[.:\s]", re.I)
QUERY = re.compile(
    r"\b(?:AQ|Author\s+Quer(?:y|ies))\s*[:#]?\s*(\d+)\b"
    r"|^\s*Q\s*(\d+)\s*(?=[:.)–-])",
    re.I | re.M,
)
CHAR_MAP = str.maketrans({
    "\u00ad": "", "ﬀ": "ff", "ﬁ": "fi", "ﬂ": "fl", "ﬃ": "ffi", "ﬄ": "ffl",
    **{char: "_{" + value + "}" for char, value in zip("₀₁₂₃₄₅₆₇₈₉₊₋", "0123456789+-")},
    **{char: "^{" + value + "}" for char, value in zip("⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻", "0123456789+-")},
})
BLOCKS = {"tbl", "tr", "tc", "sdt", "sdtContent", "customXml", "ins", "moveTo"}


@dataclass(frozen=True)
class Token:
    text: str
    locator: str | int
    kind: str
    bbox: tuple[float, ...] = ()


@dataclass
class Extraction:
    tokens: list[Token] = field(default_factory=list)
    issues: list[dict] = field(default_factory=list)
    query_markers: list[dict] = field(default_factory=list)
    page_count: int | None = None

    def add(self, text, locator, kind, bbox=()):
        normalized = unicodedata.normalize("NFC", text).translate(CHAR_MAP)
        self.tokens.extend(Token(value, locator, kind, bbox) for value in TOKEN.findall(normalized))


def manifest(path):
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return {"path": str(path), "sha256": digest.hexdigest()}


def paragraphs(element, location="body"):
    counts = Counter()
    for child in element:
        if not child.tag.startswith(WORD):
            continue
        tag = child.tag[len(WORD):]
        counts[tag] += 1
        child_location = f"{location}/{tag}[{counts[tag]}]"
        if tag == "p":
            yield child_location, child
        elif tag in BLOCKS:
            yield from paragraphs(child, child_location)


def inline_runs(element):
    for child in element:
        if child.tag == WORD + "r":
            yield child
        elif child.tag.startswith(WORD) and child.tag not in {
            WORD + "del", WORD + "moveFrom", WORD + "txbxContent",
        }:
            yield from inline_runs(child)


def paragraph_text(paragraph):
    pieces = []
    for run in inline_runs(paragraph):
        align = run.find(f"{WORD}rPr/{WORD}vertAlign")
        script = {"superscript": "^", "subscript": "_"}.get(
            align.get(WORD + "val") if align is not None else None
        )
        for child in run:
            if child.tag == WORD + "t":
                text = child.text or ""
                if script:
                    text = "".join(script + "{" + glyph + "}" if not glyph.isspace() else glyph
                                   for glyph in unicodedata.normalize("NFC", text))
                pieces.append(text)
            elif child.tag in {WORD + "tab", WORD + "br", WORD + "cr"}:
                pieces.append(" ")
            elif child.tag == WORD + "noBreakHyphen":
                pieces.append("‑")
            elif child.tag == WORD + "softHyphen":
                pieces.append("\u00ad")
    return "".join(pieces)


def extract_docx(path):
    with ZipFile(path) as docx:
        names = set(docx.namelist())
        document = ET.fromstring(docx.read("word/document.xml"))
    body = document.find(WORD + "body")
    if body is None:
        raise ValueError("Accepted DOCX has no document body")
    result = Extraction()
    for location, paragraph in paragraphs(body):
        text = paragraph_text(paragraph)
        kind = "paragraph"
        if "/tc[" in location:
            kind = "table_cell"
        elif CAPTION.match(text):
            kind = "caption"
        result.add(text, location, kind)

    tags = {node.tag for node in document.iter()}
    for code, present in {
        "DOCX_TRACKED_REVISIONS": any(WORD + tag in tags for tag in ("ins", "del", "moveFrom", "moveTo")),
        "DOCX_EQUATION_OBJECTS": MATH + "oMath" in tags or WORD + "object" in tags,
        "DOCX_DRAWING_OR_TEXTBOX": WORD + "drawing" in tags or WORD + "pict" in tags,
        "DOCX_NOTES": bool({"word/footnotes.xml", "word/endnotes.xml"} & names),
        "DOCX_EMBEDDED_CONTENT": WORD + "altChunk" in tags,
    }.items():
        if present:
            result.issues.append({"code": code, "status": "MANUAL_REQUIRED"})
    return result


def query_markers(text, page, origin, bbox=None):
    return [
        {
            "marker": match.group(0).strip(),
            "number": match.group(1) or match.group(2),
            "page": page,
            "origin": origin,
            "excerpt": text[match.start():].split("\n", 1)[0],
            "bbox": bbox,
            "status": "CANDIDATE",
        }
        for match in QUERY.finditer(text)
    ]


def extract_pdf(pdfplumber, path, text_flow, find_queries=False):
    result = Extraction()
    with pdfplumber.open(path) as pdf:
        result.page_count = len(pdf.pages)
        for page in pdf.pages:
            page_number = page.page_number
            start = len(result.tokens)
            words = page.dedupe_chars().extract_words(use_text_flow=text_flow)
            for word in words:
                bbox = tuple(round(word[key], 2) for key in BBOX_KEYS)
                result.add(word["text"], page_number, "pdf_text", bbox)
            if start == len(result.tokens):
                result.issues.append({
                    "code": "PDF_NO_EXTRACTABLE_TEXT", "page": page_number, "status": "UNVERIFIED",
                })
            if any("(cid:" in word["text"] or "\ufffd" in word["text"] for word in words):
                result.issues.append({
                    "code": "PDF_UNMAPPED_GLYPHS", "page": page_number, "status": "UNVERIFIED",
                })
            if find_queries:
                result.query_markers.extend(query_markers(
                    page.extract_text() or "", page_number, "printed_text",
                ))
                for annotation in page.annots:
                    contents = annotation.get("contents")
                    if isinstance(contents, str):
                        bbox = [round(annotation[key], 2) for key in BBOX_KEYS]
                        result.query_markers.extend(query_markers(
                            contents, page_number, "annotation", bbox,
                        ))
    return result


def span(tokens, start, end):
    locations = {}
    for token in tokens[start:end]:
        key = token.locator
        if token.kind != "pdf_text":
            locations[key] = {"docx_xml": key, "kind": token.kind}
        elif key in locations:
            old = locations[key]["bbox"]
            left, top, right, bottom = token.bbox
            locations[key]["bbox"] = [
                min(old[0], left), min(old[1], top), max(old[2], right), max(old[3], bottom),
            ]
        else:
            locations[key] = {"page": key, "bbox": list(token.bbox)}

    result = {"tokens": " ".join(token.text for token in tokens[start:end]),
              "locations": list(locations.values())}
    if start == end:
        result["adjacent_locations"] = span(
            tokens, max(0, start - 1), min(len(tokens), end + 1)
        )["locations"]
    return result


def differences(accepted, proof):
    if not accepted or not proof:
        return []
    matcher = SequenceMatcher(a=[token.text for token in accepted],
                              b=[token.text for token in proof], autojunk=False)
    return [
        {
            "id": f"D{number:04}",
            "type": action,
            "accepted": span(accepted, left, right),
            "proof": span(proof, start, end),
        }
        for number, (action, left, right, start, end) in enumerate(
            (opcode for opcode in matcher.get_opcodes() if opcode[0] != "equal"), start=1
        )
    ]


def render_pages(pdfplumber, proof, directory):
    directory.mkdir()
    with pdfplumber.open(proof) as pdf:
        for page in pdf.pages:
            name = f"page-{page.page_number:04}.png"
            page.to_image(resolution=150, antialias=True).save(directory / name)


def compare(args, pdfplumber):
    accepted = args.accepted.resolve(strict=True)
    proof = args.proof.resolve(strict=True)
    if accepted.suffix.lower() not in {".docx", ".pdf"} or proof.suffix.lower() != ".pdf":
        raise ValueError("Expected an accepted .docx/.pdf and a publisher proof .pdf")
    if not accepted.is_file() or not proof.is_file() or accepted.samefile(proof):
        raise ValueError("Provide two distinct input files")
    if args.accepted_text_flow and accepted.suffix.lower() != ".pdf":
        raise ValueError("--accepted-text-flow requires an accepted PDF")
    out = args.output_dir.resolve()
    if out.exists():
        raise ValueError(f"Use a fresh output directory: {out}")

    versions = {"accepted": manifest(accepted), "proof": manifest(proof)}
    source = (extract_docx(accepted) if accepted.suffix.lower() == ".docx" else
              extract_pdf(pdfplumber, accepted, args.accepted_text_flow))
    production = extract_pdf(pdfplumber, proof, args.proof_text_flow, find_queries=True)
    coverage = {}
    for side, extracted in (("accepted", source), ("proof", production)):
        if not extracted.tokens:
            extracted.issues.append({"code": "NO_COMPARABLE_TEXT", "status": "UNVERIFIED"})
        coverage[side] = {
            "pages": extracted.page_count,
            "tokens": len(extracted.tokens),
            "issues": extracted.issues,
        }
    candidates = differences(source.tokens, production.tokens)
    report = {
        "status": "CANDIDATES_ONLY" if source.tokens and production.tokens else "UNVERIFIED",
        "manifest": versions,
        "coverage": coverage,
        "pdf_text_flow": {"accepted": args.accepted_text_flow, "proof": args.proof_text_flow},
        "page_images": "proof_pages" if args.render_pages else None,
        "deltas": candidates,
        "query_markers": production.query_markers,
        "manual_review": [
            "Reading order and hard hyphenation",
            "Equation semantics and visual typography",
            "Table structure, images, and omitted or nonextractable elements",
            "Full publisher query inventory and disposition",
            "Rendered pages, correction classification, and approval",
        ],
    }
    out.mkdir(parents=True, exist_ok=False)
    if args.render_pages:
        render_pages(pdfplumber, proof, out / "proof_pages")
    for side, path in (("accepted", accepted), ("proof", proof)):
        if versions[side] != manifest(path):
            raise ValueError(f"{side.capitalize()} changed while comparing; discard this run")
    target = out / "proof_candidates.json"
    with target.open("x", encoding="utf-8") as handle:
        json.dump(report, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
    print(f"{report['status']}: {len(candidates)} delta candidates; {target}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--accepted", required=True, type=Path)
    parser.add_argument("--proof", required=True, type=Path)
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--accepted-text-flow", action="store_true")
    parser.add_argument("--proof-text-flow", action="store_true")
    parser.add_argument("--render-pages", action="store_true",
                        help="Render the PDF proof to inspection PNGs at 150 DPI")
    args = parser.parse_args()
    try:
        import pdfplumber
    except ModuleNotFoundError as error:
        parser.exit(2, f"PDF dependency unavailable ({error.name}); use pdfplumber >= 0.11.\n")
    try:
        compare(args, pdfplumber)
    except (ValueError, OSError) as error:
        parser.exit(2, f"Proof comparison failed: {error}\n")


if __name__ == "__main__":
    main()
