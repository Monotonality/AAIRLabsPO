from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from quickreports.agents.plotting import PlottingAgent
from quickreports.agents.section_writing import _parse_delimited_shell, fill_template
from quickreports.authors import Author, pdf_author_string, render_author_block
from quickreports.branding import INK, MUTED, SERIES
from quickreports.cli import DEFAULT_TEMPLATE_DIR
from quickreports.config import Settings
from quickreports.formats import FORMATS, get_format
from quickreports.llm.client import extract_json
from quickreports.naming import build_report_id, parse_report_date_to_yymm
from quickreports.pipeline import Pipeline, PipelineConfig, PipelineError
from quickreports.utils.files import slugify
from quickreports.utils.scholar import (
    OpenAlexClient,
    Paper,
    _abstract_from_inverted_index,
    _paper_from_openalex,
    clean_author_names,
    collect_citations,
    default_literature_client,
    latinize_for_bibtex,
    load_manual_sources,
    to_bibtex,
)
from quickreports.utils.text import escape_latex, strip_code_fences


class JsonExtractionTests(unittest.TestCase):
    def test_plain_json(self) -> None:
        self.assertEqual(extract_json('{"a": 1}'), {"a": 1})

    def test_fenced_json(self) -> None:
        self.assertEqual(extract_json('```json\n{"a": 2}\n```'), {"a": 2})

    def test_json_with_chatter(self) -> None:
        text = 'Here is the answer:\n{"title": "x", "n": [1, 2]}\nThanks.'
        self.assertEqual(extract_json(text), {"title": "x", "n": [1, 2]})

    def test_invalid_json_raises(self) -> None:
        with self.assertRaises(Exception):
            extract_json("not json at all")


class TextUtilityTests(unittest.TestCase):
    def test_slugify(self) -> None:
        self.assertEqual(slugify("Hello, World!"), "hello-world")
        self.assertEqual(slugify("   "), "report")

    def test_escape_latex(self) -> None:
        self.assertEqual(escape_latex("a_b & 50%"), r"a\_b \& 50\%")

    def test_strip_code_fences(self) -> None:
        self.assertEqual(strip_code_fences("```latex\n\\documentclass{x}\n```"), "\\documentclass{x}")


class CitationTests(unittest.TestCase):
    def test_bibtex_and_unique_keys(self) -> None:
        paper = Paper(
            paper_id="p1",
            title="A Study of Things",
            year=2024,
            authors=["Ada Lovelace", "Alan Turing"],
            venue="Journal of Tests",
            url="https://example.com/p1",
        )
        entries = collect_citations([paper, paper])
        self.assertEqual(len(entries), 1)
        bibtex = to_bibtex(entries[0].paper, entries[0].key)
        self.assertIn("@article{", bibtex)
        self.assertIn("Ada Lovelace and Alan Turing", bibtex)
        self.assertIn("2024", bibtex)

    def test_openalex_mapping_and_default_client(self) -> None:
        paper = _paper_from_openalex(
            {
                "id": "https://openalex.org/W123",
                "display_name": "Open Jewelry Ops",
                "publication_year": 2024,
                "authorships": [{"author": {"display_name": "Ada Lovelace"}}],
                "primary_location": {
                    "source": {"display_name": "Open Journal"},
                    "landing_page_url": "https://example.com/w123",
                },
                "doi": "https://doi.org/10.1000/test",
                "cited_by_count": 3,
                "abstract_inverted_index": {"Hello": [0], "world": [1]},
            }
        )
        self.assertIsNotNone(paper)
        assert paper is not None
        self.assertEqual(paper.paper_id, "W123")
        self.assertEqual(paper.authors, ["Ada Lovelace"])
        self.assertEqual(paper.doi, "10.1000/test")
        self.assertEqual(paper.abstract, "Hello world")
        self.assertEqual(_abstract_from_inverted_index(None), "")
        self.assertIsInstance(default_literature_client(None), OpenAlexClient)

    def test_load_manual_sources(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "sources.json"
            path.write_text(
                '[{"title": "Census Note", "authors": ["U.S. Census Bureau"],'
                ' "year": 2023, "entry_type": "misc",'
                ' "url": "https://example.com/census"}]',
                encoding="utf-8",
            )
            papers = load_manual_sources(path)
            self.assertEqual(len(papers), 1)
            bibtex = to_bibtex(papers[0], "census-2023-note")
            self.assertIn("@misc{", bibtex)
            self.assertIn("Census Note", bibtex)

    def test_drops_institutional_and_latinizes_authors(self) -> None:
        authors = clean_author_names(
            [
                'ВНЗ "Університет економіки та права "КРОК"',
                "Bohdan Kolesnyk",
                "Iuliia Kostynets",
                "Національна Академія Управління",
                "Åsa Horzella",
                "Wolfgang Thomas Göderle",
            ]
        )
        self.assertEqual(
            authors,
            ["Bohdan Kolesnyk", "Iuliia Kostynets", "Asa Horzella", "Wolfgang Thomas Goderle"],
        )
        self.assertEqual(latinize_for_bibtex("Metsämuuronen"), "Metsamuuronen")
        bibtex = to_bibtex(
            Paper(
                paper_id="p2",
                title="Managing Monetization",
                year=2025,
                authors=[
                    'ВНЗ "Університет економіки та права "КРОК"',
                    "Bohdan Kolesnyk",
                    "Iuliia Kostynets",
                    "Національна Академія Управління",
                ],
            ),
            "2025-managing",
        )
        self.assertIn("Bohdan Kolesnyk and Iuliia Kostynets", bibtex)
        self.assertNotIn("?", bibtex)
        self.assertNotIn("Universytet", bibtex)


class PlottingTests(unittest.TestCase):
    def test_copies_provided_figures_without_matplotlib(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            raw = root / "raw"
            (raw / "figures").mkdir(parents=True)
            (raw / "figures" / "baseline_chart.png").write_bytes(b"fake image")
            latex = root / "latex"

            figures = PlottingAgent(None).run(
                raw_materials_dir=raw,
                latex_writeup_dir=latex,
                render_plots=False,
            )

            self.assertEqual(len(figures), 1)
            self.assertTrue((latex / "figures" / "baseline_chart.png").exists())
            info = json.loads((latex / "figures" / "info.json").read_text())
            self.assertEqual(info[0]["file"], "baseline_chart.png")
            self.assertEqual(info[0]["caption"], "Baseline Chart")


class NamingTests(unittest.TestCase):
    def test_build_report_id_matches_actrl_schema(self) -> None:
        report_id = build_report_id(
            report_type="market-review",
            report_subtype="vertical-saas",
            access="P",
            report_date="3 December 2026",
            sequence=1,
            slug="Jewelry-Custom-Order-OS",
        )
        self.assertEqual(report_id.stem, "ACTRL-12P-2612-01_Jewelry-Custom-Order-OS")
        self.assertEqual(report_id.pdf_name, "ACTRL-12P-2612-01_Jewelry-Custom-Order-OS.pdf")

    def test_unit_economics_applied_ai_id(self) -> None:
        report_id = build_report_id(
            report_type="unit-economics",
            report_subtype="applied-ai",
            access="I",
            report_date="5 December 2026",
            sequence=1,
            slug="Doc-Indexing-Wedge",
        )
        self.assertEqual(report_id.stem, "ACTRL-21I-2612-01_Doc-Indexing-Wedge")
        self.assertEqual(report_id.short_id, "ACTRL-21I-2612-01")

    def test_parse_report_date(self) -> None:
        self.assertEqual(parse_report_date_to_yymm("3 December 2026"), "2612")

    def test_release_block_under_date(self) -> None:
        from quickreports.naming import render_release_block

        jewelry = build_report_id(
            report_type="market-review",
            report_subtype="vertical-saas",
            access="P",
            report_date="3 December 2026",
            sequence=1,
            slug="Jewelry-Custom-Order-OS",
        )
        block = render_release_block(
            jewelry,
            release_date="5 December 2026",
            report_date="3 December 2026",
            status="released",
        )
        self.assertIn("Released 5 December 2026", block)
        self.assertIn(r"\mbox{ID \texttt{ACTRL-12P-2612-01}}", block)
        self.assertIn("Public", block)

        internal = build_report_id(
            report_type="unit-economics",
            report_subtype="applied-ai",
            access="I",
            report_date="5 December 2026",
            sequence=1,
            slug="Doc-Indexing-Wedge",
        )
        internal_block = render_release_block(
            internal,
            release_date="5 December 2026",
            status="released",
        )
        self.assertIn(r"\mbox{ID \texttt{ACTRL-21I-2612-01}}", internal_block)
        self.assertIn("Internal", internal_block)

    def test_pipeline_instruction_notes_omitted_from_bibtex(self) -> None:
        from quickreports.utils.scholar import is_pipeline_instruction_note

        self.assertTrue(
            is_pipeline_instruction_note(
                "Placeholder curated entry; OpenAlex will enrich HITL OCR / IDP literature during the literature stage."
            )
        )
        bibtex = to_bibtex(
            Paper(
                paper_id="p-note",
                title="Intelligent Document Processing: A Systematic Review",
                year=2023,
                authors=["Smith, R."],
                venue="arXiv",
                note="Placeholder curated entry; OpenAlex will enrich HITL OCR / IDP literature during the literature stage.",
            ),
            "smith-2023-intelligent",
        )
        self.assertNotIn("Placeholder", bibtex)
        self.assertNotIn("note =", bibtex)
        self.assertFalse(is_pipeline_instruction_note("Field study of HITL review accuracy."))

    def test_redundant_doi_url_omitted_from_bibtex(self) -> None:
        bibtex = to_bibtex(
            Paper(
                paper_id="p-doi",
                title="Visual Complexity of Dental Intake Forms",
                year=2025,
                authors=["Umezaki, Y."],
                venue="PLoS ONE",
                doi="https://doi.org/10.1371/journal.pone.0331615",
                url="https://doi.org/10.1371/journal.pone.0331615",
            ),
            "umezaki-2025-visual",
        )
        self.assertIn("doi = {10.1371/journal.pone.0331615}", bibtex)
        self.assertNotIn("url =", bibtex)


class ShortTitleTests(unittest.TestCase):
    def test_short_title_truncates_on_word_boundary(self) -> None:
        from quickreports.agents.section_writing import _short_title

        title = (
            "Empirical Evaluation of Mobile Human-in-the-Loop OCR Digitization "
            "for Handwritten Retail Intake: A Paired Case Study"
        )
        short = _short_title(title, limit=52)
        self.assertTrue(short.endswith("..."))
        self.assertNotIn("Digiti...", short)
        self.assertLessEqual(len(short), 52)
        # Last content character before ellipsis should end a whole word.
        self.assertFalse(short[:-3].endswith(("Digiti", "Digitiz", "Evaluatio")))


class AuthorBlockTests(unittest.TestCase):
    def test_author_block_stacks_email_under_title(self) -> None:
        block = render_author_block(
            [
                Author("Andrew Sanders", "Director of Research", "andrew.sanders@actriant.com"),
                Author("Ralph Goodwin", "Associate Market Analyst", "ralph.goodwin@actriant.com"),
            ]
        )
        self.assertIn("Andrew Sanders", block)
        self.assertIn("Director of Research", block)
        self.assertIn("andrew.sanders@actriant.com", block)
        self.assertIn("Actriant Research Lab", block)
        self.assertIn("\\begin{tabular}", block)
        self.assertEqual(
            pdf_author_string(
                [
                    Author("Andrew Sanders", "Director of Research"),
                    Author("Ralph Goodwin", "Associate Market Analyst"),
                ]
            ),
            "Andrew Sanders and Ralph Goodwin, Actriant Research Lab",
        )


class FormatTests(unittest.TestCase):
    def test_all_formats_have_sections(self) -> None:
        for key, report_format in FORMATS.items():
            self.assertEqual(report_format.key, key)
            self.assertGreaterEqual(len(report_format.sections), 4)
            self.assertTrue(report_format.guidance)

    def test_get_format_is_case_insensitive(self) -> None:
        self.assertEqual(get_format("Case-Study").label, "Case Study")
        self.assertEqual(get_format("brief-report").label, "Brief Report")

    def test_get_format_rejects_unknown(self) -> None:
        with self.assertRaises(ValueError):
            get_format("white-paper")


class BrandingTests(unittest.TestCase):
    def test_academic_palette_is_grayscale(self) -> None:
        self.assertIn(INK, SERIES)
        self.assertIn(MUTED, SERIES)
        self.assertNotIn("#E8873A", SERIES)

    def test_brand_assets_exist(self) -> None:
        assets = DEFAULT_TEMPLATE_DIR / "assets"
        for name in (
            "actriant-mark.png",
            "actriant-mark.svg",
            "actriant-wordmark-light.svg",
            "actriant-wordmark-dark.svg",
            "actriant-research-labs-wordmark-light.svg",
            "actriant-research-labs-wordmark-dark.svg",
            "WORDMARKS.md",
        ):
            self.assertTrue((assets / name).is_file(), name)

    def test_retired_wordmarks_removed(self) -> None:
        assets = DEFAULT_TEMPLATE_DIR / "assets"
        for name in (
            "actriant-wordmark.png",
            "actriant-wordmark.svg",
            "actriant-wordmark-white.png",
            "actriant-wordmark-white.svg",
        ):
            self.assertFalse((assets / name).exists(), name)
        self.assertFalse((assets / "New Wordmakrs").exists())

    def test_shell_template_markers(self) -> None:
        template = (DEFAULT_TEMPLATE_DIR / "template.tex").read_text(encoding="utf-8")
        for marker in (
            "<<TITLE>>",
            "<<SUBTITLE_BLOCK>>",
            "<<AUTHOR_BLOCK>>",
            "<<PDF_AUTHOR>>",
            "<<DATE>>",
            "<<RELEASE_BLOCK>>",
            "<<ABSTRACT>>",
            "<<KEYWORDS>>",
            "<<BODY>>",
            "<<BIBLIOGRAPHY>>",
            "Actriant Research Lab",
        ):
            self.assertIn(marker, template)
        self.assertNotIn("actriant-wordmark", template)
        self.assertNotIn("E8873A", template.upper())

    def test_fill_template(self) -> None:
        result = fill_template(
            "title=<<TITLE>> body=<<BODY>>",
            {"<<TITLE>>": "Report", "<<BODY>>": "\\section{Intro}"},
        )
        self.assertIn("title=Report", result)
        self.assertIn("\\section{Intro}", result)

    def test_parse_delimited_shell(self) -> None:
        text = (
            "<<<TITLE>>>\nDemo Title\n<<<SUBTITLE>>>\n\n<<<ABSTRACT>>>\nAbs.\n"
            "<<<KEYWORDS>>>\na; b\n<<<BODY>>>\n\\section{Introduction}\nHi\n<<<END>>>"
        )
        parsed = _parse_delimited_shell(text)
        self.assertEqual(parsed["title"], "Demo Title")
        self.assertEqual(parsed["keywords"], ["a", "b"])
        self.assertIn("\\section{Introduction}", parsed["body"])

    def test_fill_template_rejects_unresolved_markers(self) -> None:
        with self.assertRaises(ValueError):
            fill_template("<<UNKNOWN>>", {})


class PipelineTests(unittest.TestCase):
    def _make_inputs(self, root: Path) -> PipelineConfig:
        raw = root / "raw"
        raw.mkdir()
        (raw / "idea.md").write_text("# Idea\nDo a thing.\n", encoding="utf-8")
        (raw / "experimental_log.md").write_text(
            "# Log\nAccuracy improved.\n", encoding="utf-8"
        )
        template = root / "template"
        template.mkdir()
        (template / "template.tex").write_text(
            "\\documentclass{article}\\begin{document}__BODY__\\end{document}",
            encoding="utf-8",
        )
        (template / "guidelines.md").write_text("# Guidelines\nBe clear.\n", encoding="utf-8")
        return PipelineConfig(
            raw_materials_dir=raw,
            template_dir=template,
            output_dir=root / "out",
            dry_run=True,
        )

    def test_plan_contains_paths(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            config = self._make_inputs(Path(tmp))
            plan = Pipeline(config, Settings()).plan()
            self.assertIn("ActriantQuickReports plan", plan)
            self.assertIn(str(config.output_dir), plan)
            self.assertIn("format         : IMRaD", plan)

    def test_plan_reports_selected_format(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            config = self._make_inputs(Path(tmp))
            config.report_format = "case-study"
            plan = Pipeline(config, Settings()).plan()
            self.assertIn("Case Study", plan)
            self.assertIn("Case Description", plan)

    def test_invalid_format_reported(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            config = self._make_inputs(Path(tmp))
            config.report_format = "white-paper"
            errors = Pipeline(config, Settings()).validate()
            self.assertTrue(any("Unknown report format" in error for error in errors))

    def test_missing_inputs_reported(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            config = PipelineConfig(
                raw_materials_dir=Path(tmp) / "missing",
                template_dir=Path(tmp) / "missing-template",
                output_dir=Path(tmp) / "out",
            )
            errors = Pipeline(config, Settings()).validate()
            self.assertGreaterEqual(len(errors), 4)

    def test_run_rejected_in_dry_run_mode(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            config = self._make_inputs(Path(tmp))
            with self.assertRaises(PipelineError):
                Pipeline(config, Settings()).run()

    def test_bundled_template_exists(self) -> None:
        self.assertTrue((DEFAULT_TEMPLATE_DIR / "template.tex").is_file())
        self.assertTrue((DEFAULT_TEMPLATE_DIR / "guidelines.md").is_file())


if __name__ == "__main__":
    unittest.main()
