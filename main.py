#!/usr/bin/env python3
"""Research Paper Synthesizer — CLI entry point.

Usage:
    python main.py paper.pdf                # Process a single paper
    python main.py paper1.pdf paper2.pdf    # Process multiple papers
    python main.py paper.pdf --json         # Raw JSON output
    python main.py paper.pdf --no-review    # Skip reviewer agent
"""

import json
import sys
import argparse
from pathlib import Path
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text

from config import validate_config
from pipeline import run_pipeline

console = Console()


def display_result(result: dict):
    """Pretty-print extraction + review results using Rich."""
    extraction = result["extraction"]
    review = result.get("review", {})

    # Header
    title = extraction.get("title") or extraction.get("pdf_metadata", {}).get("title", "Unknown Paper")
    console.print()
    console.print(Panel(Text(title, style="bold cyan"), expand=False))

    # Extraction table
    table = Table(title="Structured Extraction", show_header=True, header_style="bold white")
    table.add_column("Field", style="dim cyan", width=22)
    table.add_column("Value", style="white", max_width=80)

    fields = [
        ("research_question", "Research Question"),
        ("hypothesis", "Hypothesis"),
        ("methodology", "Methodology"),
        ("key_findings", "Key Findings"),
        ("assumptions", "Assumptions"),
        ("limitations", "Limitations"),
        ("contributions", "Contributions"),
        ("theoretical_framework", "Framework"),
        ("data_sources", "Data Sources"),
        ("keywords", "Keywords"),
        ("confidence_self_assessment", "Confidence"),
    ]

    for key, label in fields:
        value = extraction.get(key, "N/A")
        if isinstance(value, list):
            value = ", ".join(value)
        if len(str(value)) > 300:
            value = str(value)[:300] + "..."
        table.add_row(label, str(value))

    console.print(table)

    # Review summary
    if review and not review.get("parse_error"):
        console.print()
        review_table = Table(title="Review Assessment", show_header=True, header_style="bold yellow")
        review_table.add_column("Metric", style="dim")
        review_table.add_column("Score", justify="center", style="bold")

        for key, label in [
            ("completeness_score", "Completeness"),
            ("accuracy_score", "Accuracy"),
            ("overall_quality", "Overall Quality"),
        ]:
            if key in review:
                score = review[key]
                color = "green" if score >= 7 else "yellow" if score >= 4 else "red"
                review_table.add_row(label, f"[{color}]{score}/10[/{color}]")

        console.print(review_table)

        issues = review.get("issues", [])
        if issues:
            console.print("\n[bold red]Issues Found:[/bold red]")
            for issue in issues:
                console.print(f"  [red]•[/red] {issue}")

        notes = review.get("reviewer_notes", "")
        if notes:
            console.print(f"\n[dim]Reviewer: {notes}[/dim]")

    # Output location
    pdf_stem = Path(result["source_pdf"]).stem
    console.print(f"\n[dim]Saved: output/{pdf_stem}_analysis.json[/dim]")


def main():
    parser = argparse.ArgumentParser(
        description="Research Paper Synthesizer — Extract structured analysis from academic PDFs"
    )
    parser.add_argument(
        "pdf", nargs="+", help="One or more PDF files to process"
    )
    parser.add_argument(
        "--output", "-o", default="output",
        help="Output directory (default: output/)"
    )
    parser.add_argument(
        "--json", "-j", action="store_true",
        help="Output raw JSON instead of formatted view"
    )
    parser.add_argument(
        "--no-review", action="store_true",
        help="Skip the reviewer agent (faster, less validation)"
    )

    args = parser.parse_args()

    # Validate config before anything else
    try:
        validate_config()
    except RuntimeError as e:
        console.print(f"[red]{e}[/red]")
        sys.exit(1)

    for i, pdf_path in enumerate(args.pdf):
        if not Path(pdf_path).exists():
            console.print(f"[red]Error: '{pdf_path}' not found[/red]")
            continue

        if i > 0:
            console.print("\n" + "─" * 60)

        console.print(f"[bold]Processing:[/bold] {pdf_path}")
        result = run_pipeline(pdf_path, args.output)

        if args.json:
            print(json.dumps(result, indent=2, ensure_ascii=False, default=str))
        else:
            display_result(result)


if __name__ == "__main__":
    main()
