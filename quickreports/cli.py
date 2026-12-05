from __future__ import annotations

import argparse
import logging
import sys
from datetime import datetime
from pathlib import Path

from quickreports import __version__
from quickreports.config import Settings
from quickreports.llm.client import LLMError
from quickreports.pipeline import Pipeline, PipelineConfig, PipelineError
from quickreports.utils.scholar import ScholarError

DEFAULT_TEMPLATE_DIR = Path(__file__).resolve().parent / "templates" / "generic"


def build_parser(settings: Settings) -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="quickreports",
        description=(
            "Turn raw materials (idea + experimental log) into a finished LaTeX "
            "report using a multi-agent pipeline."
        ),
    )
    parser.add_argument(
        "--raw-materials-dir",
        required=True,
        help="Directory containing the idea, experimental log, and optional figures.",
    )
    parser.add_argument(
        "--template-dir",
        default=str(DEFAULT_TEMPLATE_DIR),
        help="LaTeX template directory (defaults to the bundled generic template).",
    )
    parser.add_argument(
        "--output-dir",
        default=None,
        help="Where to write the report (defaults to outputs/report-<timestamp>).",
    )
    parser.add_argument(
        "--idea-filename",
        default="idea.md",
        help="Idea/brief filename inside the raw materials directory.",
    )
    parser.add_argument(
        "--experimental-log-filename",
        default="experimental_log.md",
        help="Experimental log filename inside the raw materials directory.",
    )
    parser.add_argument(
        "--writer-model-name",
        default=settings.writer_model,
        help="LLM for the outline, literature, and writing agents.",
    )
    parser.add_argument(
        "--reflection-model-name",
        default=settings.reflection_model,
        help="LLM for the refinement agent.",
    )
    parser.add_argument(
        "--plotting-model-name",
        default=settings.plotting_model,
        help="LLM reserved for future plotting extensions.",
    )
    parser.add_argument(
        "--image-model-name",
        default=settings.image_model,
        help="Image model reserved for future diagram generation.",
    )
    parser.add_argument(
        "--research-cutoff",
        default=None,
        help="Year-Month cutoff for literature (e.g. 2024-11). Defaults to now.",
    )
    parser.add_argument(
        "--use-plotting",
        action="store_true",
        help="Render declarative plots.json specs with matplotlib.",
    )
    parser.add_argument(
        "--client",
        default="",
        help="Optional client name shown on the cover page.",
    )
    parser.add_argument(
        "--classification",
        default="Confidential",
        help="Classification label shown on the cover and footer.",
    )
    parser.add_argument(
        "--report-date",
        default=None,
        help="Override the cover date, e.g. '5 December 2026'.",
    )
    parser.add_argument(
        "--max-reflections",
        type=int,
        default=3,
        help="Maximum refinement rounds (default: 3).",
    )
    parser.add_argument(
        "--no-compile",
        action="store_true",
        help="Skip PDF compilation even when LaTeX is installed.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate inputs and print the plan without calling any model.",
    )
    parser.add_argument("--quiet", action="store_true", help="Only show warnings/errors.")
    parser.add_argument("--version", action="version", version=__version__)
    return parser


def main(argv: list[str] | None = None) -> int:
    settings = Settings.from_env()
    parser = build_parser(settings)
    args = parser.parse_args(argv)

    logging.basicConfig(
        level=logging.WARNING if args.quiet else logging.INFO,
        format="%(message)s",
    )
    logger = logging.getLogger("quickreports.pipeline")

    output_dir = args.output_dir
    if not output_dir:
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        output_dir = str(Path.cwd() / "outputs" / f"report-{stamp}")

    config = PipelineConfig(
        raw_materials_dir=Path(args.raw_materials_dir),
        template_dir=Path(args.template_dir),
        output_dir=Path(output_dir),
        idea_filename=args.idea_filename,
        experimental_log_filename=args.experimental_log_filename,
        writer_model=args.writer_model_name,
        reflection_model=args.reflection_model_name,
        plotting_model=args.plotting_model_name,
        image_model=args.image_model_name,
        research_cutoff=args.research_cutoff,
        use_plotting=args.use_plotting,
        max_reflections=max(0, args.max_reflections),
        compile_pdf=not args.no_compile,
        dry_run=args.dry_run,
        client=args.client,
        classification=args.classification,
        report_date=args.report_date,
    )

    pipeline = Pipeline(config, settings, logger)

    try:
        if args.dry_run:
            print(pipeline.plan())
            return 0

        result = pipeline.run()
    except (PipelineError, LLMError, ScholarError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("Interrupted.", file=sys.stderr)
        return 130

    print("\nReport complete")
    print(f"  output       : {result.output_dir}")
    print(f"  citations    : {result.literature.count}")
    print(f"  rounds       : {result.refinement.rounds}")
    print(f"  final .tex   : {result.refinement.final_tex}")
    if result.refinement.pdf:
        print(f"  final .pdf   : {result.refinement.pdf}")
    else:
        print("  final .pdf   : not produced (LaTeX unavailable or compilation failed)")
    return 0
