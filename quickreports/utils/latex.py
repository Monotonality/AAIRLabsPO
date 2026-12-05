from __future__ import annotations

import shutil
import subprocess
from pathlib import Path


def find_latex_compiler() -> str | None:
    for candidate in ("latexmk", "pdflatex"):
        if shutil.which(candidate):
            return candidate
    return None


def _run(command: list[str], workdir: Path, timeout: int) -> subprocess.CompletedProcess:
    return subprocess.run(
        command,
        cwd=workdir,
        capture_output=True,
        text=True,
        timeout=timeout,
        check=False,
    )


def compile_latex(tex_path: Path | str, timeout: int = 180) -> Path | None:
    """Compile a .tex file to PDF when a LaTeX toolchain is available.

    Returns the PDF path on success and ``None`` when LaTeX is missing or the
    compilation fails. Failures are reported on stdout rather than raised so the
    pipeline can still deliver the .tex source.
    """

    tex_path = Path(tex_path)
    if not tex_path.exists():
        return None

    compiler = find_latex_compiler()
    if compiler is None:
        print(
            "! No LaTeX compiler found (latexmk/pdflatex). "
            "Skipping PDF compilation; the .tex source is still available."
        )
        return None

    workdir = tex_path.parent
    try:
        if compiler == "latexmk":
            result = _run(
                [
                    "latexmk",
                    "-pdf",
                    "-interaction=nonstopmode",
                    "-halt-on-error",
                    tex_path.name,
                ],
                workdir,
                timeout,
            )
        else:
            result = _run(
                ["pdflatex", "-interaction=nonstopmode", "-halt-on-error", tex_path.name],
                workdir,
                timeout,
            )
            if (workdir / "references.bib").exists():
                _run(["bibtex", tex_path.stem], workdir, timeout)
            result = _run(
                ["pdflatex", "-interaction=nonstopmode", "-halt-on-error", tex_path.name],
                workdir,
                timeout,
            )
            _run(
                ["pdflatex", "-interaction=nonstopmode", "-halt-on-error", tex_path.name],
                workdir,
                timeout,
            )
    except (OSError, subprocess.TimeoutExpired) as exc:
        print(f"! LaTeX compilation failed to start: {exc}")
        return None

    pdf_path = tex_path.with_suffix(".pdf")
    if result.returncode != 0 or not pdf_path.exists():
        tail = (result.stdout or "")[-1500:]
        print(f"! LaTeX compilation failed. Last output:\n{tail}")
        return None
    return pdf_path
