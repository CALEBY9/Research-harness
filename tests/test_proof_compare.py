"""Exercise actual DOCX and PDF extraction and rendering with synthetic content."""

import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPT = (Path(__file__).resolve().parents[1] /
          "skills/nature-evidence-audit/scripts/proof_compare.py")
DEPENDENCIES = all(importlib.util.find_spec(mod) for mod in ("docx", "pdfplumber", "reportlab"))


@unittest.skipUnless(DEPENDENCIES, "Requires python-docx, pdfplumber, and reportlab")
class ProofCompareTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.directory = Path(temporary.name)
        self.accepted = self.directory / "accepted.docx"
        self.proof = self.directory / "proof.pdf"
        self.output = self.directory / "audit"

    def docx(self, lines):
        from docx import Document

        document = Document()
        for line in lines:
            document.add_paragraph(line)
        document.save(self.accepted)
        return document

    def pdf(self, pages, annotation=None, target=None):
        from reportlab.pdfgen.canvas import Canvas

        pdf = Canvas(str(target or self.proof))
        for index, lines in enumerate(pages):
            for line_number, line in enumerate(lines):
                pdf.drawString(72, 755 - 25 * line_number, line)
            if annotation and index == len(pages) - 1:
                pdf.textAnnotation(annotation, Rect=(72, 500, 85, 514))
            pdf.showPage()
        pdf.save()

    def invoke(self, *options):
        return subprocess.run(
            [sys.executable, "-B", str(SCRIPT), "--accepted", str(self.accepted),
             "--proof", str(self.proof), "--output-dir", str(self.output), *options],
            text=True, capture_output=True, encoding="utf-8", errors="replace",
        )

    def report(self, *options):
        result = self.invoke(*options)
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads((self.output / "proof_candidates.json").read_text(encoding="utf-8"))

    def test_reflow_and_ligature_have_no_content_delta(self):
        self.docx(["The eﬃcient water manage\u00adment approach works across pages."])
        self.pdf([["The efficient water"], ["management approach", "works across pages."]])
        report = self.report()
        self.assertEqual(report["deltas"], [])
        self.assertEqual(report["coverage"]["proof"]["pages"], 2)

    def test_numeric_script_table_and_caption_changes_are_located(self):
        document = self.docx(["The sample mass was 12.5 g."])
        paragraph = document.add_paragraph("Area was 6 m")
        paragraph.add_run("2").font.superscript = True
        paragraph.add_run(".")
        document.add_table(rows=1, cols=1).cell(0, 0).text = "Value 42"
        document.add_paragraph("Figure 1. Accepted caption.")
        document.save(self.accepted)
        self.pdf([["The sample mass was 12.8 g.", "Area was 6 m³."],
                  ["Value 43", "Figure 1. Updated caption."]])
        before = {path: path.read_bytes() for path in (self.accepted, self.proof)}
        report = self.report("--render-pages")

        deltas = {entry["accepted"]["tokens"]: entry for entry in report["deltas"]}
        for key, expected, page, kind in [
            ("12.5", "12.8", 1, "paragraph"), ("^{2}", "^{3}", 1, "paragraph"),
            ("42", "43", 2, "table_cell"), ("Accepted", "Updated", 2, "caption"),
        ]:
            entry = deltas[key]
            self.assertEqual(entry["proof"]["tokens"], expected)
            self.assertEqual(entry["proof"]["locations"][0]["page"], page)
            self.assertEqual(len(entry["proof"]["locations"][0]["bbox"]), 4)
            self.assertEqual(entry["accepted"]["locations"][0]["kind"], kind)
        self.assertEqual(len(deltas), 4)
        for name, path in (("accepted", self.accepted), ("proof", self.proof)):
            self.assertEqual(path.read_bytes(), before[path])
            self.assertEqual(report["manifest"][name]["sha256"],
                             hashlib.sha256(before[path]).hexdigest())
        for page in (1, 2):
            png = self.output / report["page_images"] / f"page-{page:04}.png"
            self.assertTrue(png.read_bytes().startswith(b"\x89PNG\r\n\x1a\n"))

    def test_pdf_query_markers_in_print_and_annotations(self):
        self.docx(["Q1 journals are mentioned in the editorial note."])
        self.pdf([["Q1 journals are mentioned in the editorial note.",
                   "AQ1: Please check the author names.", "Q 3: Confirm the affiliation."]],
                 annotation="AQ2: Confirm the issue type.")
        report = self.report()
        actual = [(item["number"], item["origin"], item["status"])
                  for item in report["query_markers"]]
        self.assertEqual(actual, [("1", "printed_text", "CANDIDATE"),
                                  ("3", "printed_text", "CANDIDATE"),
                                  ("2", "annotation", "CANDIDATE")])

    def test_unextractable_pdf_stays_unverified(self):
        self.docx(["Accepted text."])
        self.pdf([[]])
        report = self.report()
        self.assertEqual(report["status"], "UNVERIFIED")
        self.assertEqual(report["deltas"], [])
        self.assertIn("PDF_NO_EXTRACTABLE_TEXT",
                      {issue["code"] for issue in report["coverage"]["proof"]["issues"]})

    def test_pdf_reproof_and_reuse_of_output_is_rejected(self):
        self.accepted = self.directory / "prior_proof.pdf"
        self.pdf([["A response was received."]], target=self.accepted)
        self.pdf([["A response was received."], ["New note."]])
        report = self.report()
        self.assertEqual(report["deltas"][0]["type"], "insert")
        self.assertEqual(report["deltas"][0]["proof"]["locations"][0]["page"], 2)
        before = (self.output / "proof_candidates.json").read_bytes()
        self.assertNotEqual(self.invoke().returncode, 0)
        self.assertEqual((self.output / "proof_candidates.json").read_bytes(), before)


if __name__ == "__main__":
    unittest.main()
