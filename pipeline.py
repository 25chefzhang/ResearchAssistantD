"""Two-agent pipeline: Extractor → Reviewer → Structured Output.

Orchestrates the full processing flow for a single paper:
1. Extractor Agent reads PDF and produces structured JSON
2. Reviewer Agent validates the extraction for accuracy
3. Results are saved to output/ as JSON
"""

import json
import asyncio
from pathlib import Path
from datetime import datetime
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn

from agents.extractor_agent import extract_paper
from agents.reviewer_agent import review_extraction

console = Console()


async def process_paper(pdf_path: str, output_dir: str = "output") -> dict:
    """Run the full two-agent pipeline on a single paper.

    Args:
        pdf_path: Path to the research paper PDF.
        output_dir: Directory for saving output JSON.

    Returns:
        Dict with keys: extraction, review, processed_at, source_pdf.
    """
    pdf_path = str(Path(pdf_path).resolve())

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
    ) as progress:

        # Step 1: Extraction
        task1 = progress.add_task("[cyan]Extracting structured data from paper...", total=None)
        extraction = await extract_paper(pdf_path)
        progress.remove_task(task1)
        console.print("[green]  ✓ Extraction complete[/green]")

        # Step 2: Review
        task2 = progress.add_task("[cyan]Reviewing extraction quality...", total=None)
        review = await review_extraction(pdf_path, extraction)
        progress.remove_task(task2)
        console.print("[green]  ✓ Review complete[/green]")

    # Build result
    result = {
        "extraction": extraction,
        "review": review,
        "processed_at": datetime.now().isoformat(),
        "source_pdf": pdf_path,
    }

    # Save to output directory
    output_path = Path(output_dir)
    output_path.mkdir(exist_ok=True)
    pdf_stem = Path(pdf_path).stem
    json_path = output_path / f"{pdf_stem}_analysis.json"
    json_path.write_text(
        json.dumps(result, indent=2, ensure_ascii=False, default=str),
        encoding="utf-8",
    )

    return result


def run_pipeline(pdf_path: str, output_dir: str = "output") -> dict:
    """Synchronous wrapper for the async pipeline.

    Args:
        pdf_path: Path to the research paper PDF.
        output_dir: Directory for saving output JSON.

    Returns:
        Dict with extraction, review, processed_at, source_pdf.
    """
    return asyncio.run(process_paper(pdf_path, output_dir))
