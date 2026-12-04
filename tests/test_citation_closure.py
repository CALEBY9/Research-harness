import importlib.util
from pathlib import Path
import tempfile
import unittest
from xml.sax.saxutils import escape
from zipfile import ZipFile


SCRIPT = Path(__file__).resolve().parents[1] / "skills/nature-academic-search/scripts/citation_closure.py"
SPEC = importlib.util.spec_from_file_location("citation_closure", SCRIPT)
closure = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(closure)


def paragraph(text):
    return f"<w:p><w:r><w:t>{escape(text)}</w:t></w:r></w:p>"


class CitationClosureTests(unittest.TestCase):
    def scan(self, paragraphs):
        document = '<w:document xmlns:w="' + closure.WORD[1:-1] + '"><w:body>'
        document += "".join(paragraphs) + "</w:body></w:document>"
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "test.docx"
            with ZipFile(path, "w") as docx:
                docx.writestr("word/document.xml", document)
            return closure.scan(path)

    def test_new_version_with_removed_entry_and_changed_first_author(self):
        body = [
            paragraph("Recent work (Example et al., 2011) updated the model."),
            paragraph("Park et al. (2025) extended it."),
            paragraph("References"),
        ]
        old = self.scan(body + [
            paragraph("Example, A., Miller, J., 2011. A model."),
            paragraph("Park, B., Miller, J., 2025. A second model."),
        ])
        revised = self.scan(body + [paragraph("Miller, J., Example, A., 2011. A model.")])
        self.assertEqual(old["unmatched_citation_candidates"], [])
        self.assertEqual(old["uncited_reference_candidates"], [])
        self.assertNotEqual(old["sha256"], revised["sha256"])
        self.assertEqual(
            [(item["first_author"], item["year"]) for item in revised["unmatched_citation_candidates"]],
            [("example", "2011"), ("park", "2025")],
        )
        self.assertEqual(revised["uncited_reference_candidates"][0]["first_author"], "miller")

    def test_visible_field_results_group_authors_suffix_and_caption(self):
        report = self.scan([
            paragraph("Indicator 7(Regional Research Council, 2021)."),
            '<w:p><w:r><w:instrText>ADDIN EN.CITE</w:instrText></w:r>'
            '<w:r><w:t>(Rivera et al., 2020a, 2020b)</w:t></w:r>'
            '<w:del><w:r><w:delText>(Deleted et al., 2020)</w:delText></w:r></w:del></w:p>',
            paragraph("References"),
            paragraph("Regional Research Council, 2021. Indicators."),
            paragraph("Rivera, S., Nguyen, V., 2020a. Water."),
            paragraph("Rivera, S., Nguyen, V., 2020b. Soil."),
            paragraph("UN Organization and IPU, 2024. Study."),
            paragraph("Figure 1. Based on UN Organization and IPU (2024)."),
        ])
        self.assertEqual(report["reference_entries_parsed"], 4)
        self.assertEqual(report["citation_occurrences_parsed"], 4)
        self.assertEqual(report["unmatched_citation_candidates"], [])
        self.assertEqual(report["uncited_reference_candidates"], [])
        self.assertEqual(report["uncovered_years_or_dates"], [])

    def test_missing_reference_section_fails(self):
        with self.assertRaisesRegex(ValueError, "Expected one bibliography heading"):
            self.scan([paragraph("Study (Rivera et al., 2020).")])
