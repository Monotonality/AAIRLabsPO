from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from quickreports.agents.plotting import PlottingAgent
from quickreports.agents.section_writing import fill_template
from quickreports.branding import BRAND_ORANGE, SERIES
from quickreports.cli import DEFAULT_TEMPLATE_DIR
from quickreports.config import Settings
from quickreports.llm.client import extract_json
from quickreports.pipeline import Pipeline, PipelineConfig, PipelineError
from quickreports.utils.files import slugify
from quickreports.utils.scholar import Paper, collect_citations, to_bibtex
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


class BrandingTests(unittest.TestCase):
    def test_palette_matches_protocol(self) -> None:
        self.assertEqual(BRAND_ORANGE.upper(), "#E8873A")
        self.assertIn("#000000", SERIES)
        self.assertIn("#666666", SERIES)

    def test_brand_assets_exist(self) -> None:
        assets = DEFAULT_TEMPLATE_DIR / "assets"
        for name in (
            "actriant-mark.png",
            "actriant-wordmark.png",
            "actriant-wordmark-white.png",
            "actriant-mark.svg",
            "actriant-wordmark.svg",
        ):
            self.assertTrue((assets / name).is_file(), name)

    def test_shell_template_markers(self) -> None:
        template = (DEFAULT_TEMPLATE_DIR / "template.tex").read_text(encoding="utf-8")
        for marker in (
            "<<TITLE>>",
            "<<ABSTRACT>>",
            "<<BODY>>",
            "<<BIBLIOGRAPHY>>",
            "actriant-wordmark",
        ):
            self.assertIn(marker, template)

    def test_fill_template(self) -> None:
        result = fill_template(
            "title=<<TITLE>> body=<<BODY>>",
            {"<<TITLE>>": "Report", "<<BODY>>": "\\section{Intro}"},
        )
        self.assertIn("title=Report", result)
        self.assertIn("\\section{Intro}", result)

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
