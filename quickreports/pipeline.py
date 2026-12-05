from __future__ import annotations

import logging
import shutil
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any

from quickreports import __version__
from quickreports.agents.literature import LiteratureAgent, LiteratureResult
from quickreports.agents.outline import OutlineAgent
from quickreports.agents.plotting import PlottingAgent
from quickreports.agents.refinement import RefinementAgent, RefinementResult
from quickreports.agents.section_writing import SectionWritingAgent
from quickreports.config import (
    DEFAULT_PLOTTING_MODEL,
    DEFAULT_REFLECTION_MODEL,
    DEFAULT_WRITER_MODEL,
    Settings,
)
from quickreports.formats import DEFAULT_FORMAT, get_format
from quickreports.llm.client import LLMClient
from quickreports.metadata import ReportMetadata, load_metadata
from quickreports.naming import ReportId, build_report_id
from quickreports.utils.files import copy_tree, ensure_dir, write_json
from quickreports.utils.latex import find_latex_compiler


class PipelineError(RuntimeError):
    pass


@dataclass
class PipelineConfig:
    raw_materials_dir: Path
    template_dir: Path
    output_dir: Path
    idea_filename: str = "idea.md"
    experimental_log_filename: str = "experimental_log.md"
    writer_model: str = DEFAULT_WRITER_MODEL
    reflection_model: str = DEFAULT_REFLECTION_MODEL
    plotting_model: str = DEFAULT_PLOTTING_MODEL
    image_model: str = ""
    research_cutoff: str | None = None
    use_plotting: bool = False
    max_reflections: int = 3
    compile_pdf: bool = True
    dry_run: bool = False
    report_format: str = DEFAULT_FORMAT
    report_date: str | None = None
    report_type: str | None = None
    report_subtype: str | None = None
    access: str | None = "P"
    report_slug: str | None = None
    report_sequence: int | None = None
    metadata_filename: str = "metadata.json"

    def __post_init__(self) -> None:
        self.raw_materials_dir = Path(self.raw_materials_dir).expanduser()
        self.template_dir = Path(self.template_dir).expanduser()
        self.output_dir = Path(self.output_dir).expanduser()

    @property
    def idea_path(self) -> Path:
        return self.raw_materials_dir / self.idea_filename

    @property
    def experimental_log_path(self) -> Path:
        return self.raw_materials_dir / self.experimental_log_filename

    @property
    def template_tex_path(self) -> Path:
        return self.template_dir / "template.tex"

    @property
    def guidelines_path(self) -> Path:
        return self.template_dir / "guidelines.md"


@dataclass
class PipelineResult:
    output_dir: Path
    outline_path: Path
    literature: LiteratureResult
    refinement: RefinementResult
    summary_path: Path
    report_id: ReportId | None = None


@dataclass
class _Context:
    base_dir: Path
    raw_materials_dir: Path
    latex_writeup_dir: Path
    idea_path: Path
    experimental_log_path: Path
    template_tex_path: Path
    guidelines_path: Path
    research_cutoff: str
    figures: list[dict[str, Any]] = field(default_factory=list)


class Pipeline:
    def __init__(
        self,
        config: PipelineConfig,
        settings: Settings | None = None,
        logger: logging.Logger | None = None,
    ):
        self.config = config
        self.settings = settings or Settings.from_env()
        self.logger = logger or logging.getLogger("quickreports.pipeline")

    def validate(self) -> list[str]:
        config = self.config
        errors: list[str] = []
        if not config.raw_materials_dir.is_dir():
            errors.append(f"Raw materials directory not found: {config.raw_materials_dir}")
        if not config.idea_path.is_file():
            errors.append(f"Idea file not found: {config.idea_path}")
        if not config.experimental_log_path.is_file():
            errors.append(f"Experimental log not found: {config.experimental_log_path}")
        if not config.template_dir.is_dir():
            errors.append(f"Template directory not found: {config.template_dir}")
        if not config.template_tex_path.is_file():
            errors.append(f"LaTeX template not found: {config.template_tex_path}")
        if not config.guidelines_path.is_file():
            errors.append(f"Guidelines file not found: {config.guidelines_path}")
        try:
            get_format(config.report_format)
        except ValueError as exc:
            errors.append(str(exc))
        try:
            self.resolve_report_id()
        except ValueError as exc:
            errors.append(str(exc))
        return errors

    def load_metadata(self) -> ReportMetadata:
        return load_metadata(self.config.raw_materials_dir / self.config.metadata_filename)

    def resolve_report_id(self, *, title: str | None = None) -> ReportId:
        meta = self.load_metadata()
        return build_report_id(
            report_type=self.config.report_type or meta.report_type,
            report_subtype=self.config.report_subtype or meta.report_subtype,
            access=self.config.access or meta.access or "P",
            report_date=self.config.report_date or meta.report_date,
            sequence=self.config.report_sequence or meta.sequence,
            slug=self.config.report_slug or meta.slug,
            title=title or meta.title,
            outputs_dir=Path.cwd() / "outputs",
        )

    def plan(self) -> str:
        errors = self.validate()
        if errors:
            raise PipelineError("\n".join(errors))

        cutoff = self.config.research_cutoff or datetime.now().strftime("%Y-%m")
        report_format = get_format(self.config.report_format)
        compiler = find_latex_compiler() or "not found (PDF will be skipped)"
        report_id = self.resolve_report_id()
        meta = self.load_metadata()
        author_names = ", ".join(author.name for author in meta.authors) or "(lab attribution)"
        return "\n".join(
            [
                "ActriantQuickReports plan",
                f"  version        : {__version__}",
                f"  raw materials  : {self.config.raw_materials_dir}",
                f"  idea           : {self.config.idea_path}",
                f"  experimental   : {self.config.experimental_log_path}",
                f"  template       : {self.config.template_dir}",
                f"  output         : {self.config.output_dir}",
                f"  report id      : {report_id.stem}",
                f"  authors        : {author_names}",
                f"  writer model   : {self.config.writer_model}",
                f"  reflection     : {self.config.reflection_model}",
                f"  research cutoff: {cutoff}",
                f"  format         : {report_format.label} "
                f"({', '.join(report_format.sections)})",
                f"  plotting       : {'on' if self.config.use_plotting else 'off'}",
                f"  latex          : {compiler}",
                "  stages         : outline -> literature -> plotting -> "
                "section writing -> refinement",
            ]
        )

    def run(self) -> PipelineResult:
        if self.config.dry_run:
            raise PipelineError("Pipeline.run() cannot be used in dry-run mode")

        errors = self.validate()
        if errors:
            raise PipelineError("\n".join(errors))

        context = self._prepare()
        report_format = get_format(self.config.report_format)
        meta = self.load_metadata()
        report_date = self.config.report_date or meta.report_date

        llm = LLMClient(self.settings)

        outline_agent = OutlineAgent(llm, self.logger)
        outline_path = context.base_dir / "outline.json"
        outline = outline_agent.run(
            idea_path=context.idea_path,
            experimental_log_path=context.experimental_log_path,
            template_path=context.template_tex_path,
            guidelines_path=context.guidelines_path,
            output_path=outline_path,
            model=self.config.writer_model,
            report_format=report_format,
        )
        report_id = self.resolve_report_id(title=str(outline.get("title") or meta.title or ""))

        literature_agent = LiteratureAgent(
            llm,
            scholar_api_key=self.settings.semantic_scholar_api_key,
            logger=self.logger,
        )
        sources_path = context.raw_materials_dir / "sources.json"
        literature = literature_agent.run(
            idea_path=context.idea_path,
            outline=outline,
            output_dir=context.base_dir / "literature_agent_output",
            research_cutoff=context.research_cutoff,
            model=self.config.writer_model,
            sources_path=sources_path if sources_path.is_file() else None,
        )
        shutil.copy2(literature.references_path, context.latex_writeup_dir / "references.bib")

        plotting_agent = PlottingAgent(llm, self.logger)
        context.figures = plotting_agent.run(
            raw_materials_dir=context.raw_materials_dir,
            latex_writeup_dir=context.latex_writeup_dir,
            model=self.config.plotting_model,
            render_plots=self.config.use_plotting,
        )

        writing_agent = SectionWritingAgent(llm, self.logger)
        raw_draft_path = context.latex_writeup_dir / "raw_draft_paper.tex"
        writing_agent.run(
            outline=outline,
            idea_path=context.idea_path,
            experimental_log_path=context.experimental_log_path,
            template_path=context.latex_writeup_dir / "template.tex",
            guidelines_path=context.latex_writeup_dir / "guidelines.md",
            citation_map_path=literature.citation_map_path,
            figures_info_path=context.latex_writeup_dir / "figures" / "info.json",
            output_path=raw_draft_path,
            model=self.config.writer_model,
            report_format=report_format,
            report_date=report_date,
            authors=meta.authors,
            report_id=report_id,
            release_date=meta.release_date or report_date,
            release_status=meta.release_status,
        )

        refinement_workdir = context.base_dir / "content_refinement_workdir"
        if refinement_workdir.exists():
            shutil.rmtree(refinement_workdir)
        copy_tree(context.latex_writeup_dir, refinement_workdir)

        refinement_agent = RefinementAgent(llm, self.logger)
        refinement = refinement_agent.run(
            tex_path=raw_draft_path,
            experimental_log_path=context.experimental_log_path,
            citation_map_path=literature.citation_map_path,
            guidelines_path=context.guidelines_path,
            work_dir=refinement_workdir,
            model=self.config.reflection_model,
            report_format=report_format,
            max_reflections=self.config.max_reflections,
            compile_pdf=self.config.compile_pdf,
        )

        final_tex = context.base_dir / "final_paper.tex"
        shutil.copy2(refinement.final_tex, final_tex)
        named_tex = context.base_dir / report_id.tex_name
        shutil.copy2(refinement.final_tex, named_tex)

        final_pdf: Path | None = None
        named_pdf: Path | None = None
        if refinement.pdf and refinement.pdf.exists():
            final_pdf = context.base_dir / "final_paper.pdf"
            shutil.copy2(refinement.pdf, final_pdf)
            named_pdf = context.base_dir / report_id.pdf_name
            shutil.copy2(refinement.pdf, named_pdf)

        summary_path = context.base_dir / "run_summary.json"
        write_json(
            summary_path,
            {
                "version": __version__,
                "generated_at": datetime.now().isoformat(timespec="seconds"),
                "report_id": report_id.to_dict(),
                "config": {
                    "raw_materials_dir": str(self.config.raw_materials_dir),
                    "template_dir": str(self.config.template_dir),
                    "writer_model": self.config.writer_model,
                    "reflection_model": self.config.reflection_model,
                    "research_cutoff": context.research_cutoff,
                    "report_format": report_format.key,
                    "report_date": report_date,
                    "release_date": meta.release_date or report_date,
                    "release_status": meta.release_status or "released",
                    "use_plotting": self.config.use_plotting,
                    "max_reflections": self.config.max_reflections,
                },
                "title": outline.get("title", ""),
                "authors": [
                    {"name": author.name, "title": author.title, "email": author.email}
                    for author in meta.authors
                ],
                "citations": literature.count,
                "figures": len(context.figures),
                "reflection_rounds": refinement.rounds,
                "best_score": refinement.best_score,
                "final_pdf": str(named_pdf or final_pdf) if (named_pdf or final_pdf) else None,
                "final_tex": str(named_tex),
            },
        )

        return PipelineResult(
            output_dir=context.base_dir,
            outline_path=outline_path,
            literature=literature,
            refinement=refinement,
            summary_path=summary_path,
            report_id=report_id,
        )

    def _prepare(self) -> _Context:
        config = self.config
        base_dir = ensure_dir(config.output_dir)

        target_materials = base_dir / "raw_materials"
        if target_materials.resolve() != config.raw_materials_dir.resolve():
            if target_materials.exists():
                shutil.rmtree(target_materials)
            copy_tree(config.raw_materials_dir, target_materials)

        latex_writeup_dir = ensure_dir(base_dir / "latex_writeup")
        copy_tree(config.template_dir, latex_writeup_dir)

        figures_dir = latex_writeup_dir / "figures"
        raw_figures = target_materials / "figures"
        if raw_figures.is_dir():
            ensure_dir(figures_dir)
            for item in raw_figures.iterdir():
                if item.is_file():
                    shutil.copy2(item, figures_dir / item.name)

        cutoff = config.research_cutoff or datetime.now().strftime("%Y-%m")
        self.logger.info("Output directory: %s", base_dir)

        return _Context(
            base_dir=base_dir,
            raw_materials_dir=target_materials,
            latex_writeup_dir=latex_writeup_dir,
            idea_path=target_materials / config.idea_filename,
            experimental_log_path=target_materials / config.experimental_log_filename,
            template_tex_path=latex_writeup_dir / "template.tex",
            guidelines_path=latex_writeup_dir / "guidelines.md",
            research_cutoff=cutoff,
        )
