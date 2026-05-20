"""Gradio web interface for Research Paper Synthesizer.

Launch with: python webui.py

Opens a browser tab where you can drag-and-drop a PDF to get
instant structured analysis.
"""

import json
import tempfile
import shutil
from pathlib import Path

import gradio as gr
from config import validate_config
from pipeline import process_paper


def analyze_pdf(pdf_file) -> tuple:
    """Process uploaded PDF and return Markdown report + JSON.

    Args:
        pdf_file: Gradio uploaded file object.

    Returns:
        (markdown_report, json_output) tuple for Gradio outputs.
    """
    if pdf_file is None:
        return "*Upload a PDF to see results...*", ""

    # Gradio gives a tempfile; copy to a stable path with original name
    src_path = Path(pdf_file.name)
    dst_path = Path(tempfile.gettempdir()) / f"rps_{src_path.name}"
    shutil.copy(src_path, dst_path)

    try:
        import asyncio
        result = asyncio.run(process_paper(str(dst_path)))

        extraction = result.get("extraction", {})
        review = result.get("review", {})

        # Build Markdown report
        lines = []
        title = extraction.get("title") or extraction.get("pdf_metadata", {}).get("title", "Unknown")
        lines.append(f"# {title}")
        lines.append("")

        pdf_meta = extraction.get("pdf_metadata", {})
        if pdf_meta:
            author = pdf_meta.get("author", "Unknown")
            pages = pdf_meta.get("page_count", "?")
            lines.append(f"*Author: {author} · Pages: {pages}*")
            lines.append("")

        fields = [
            ("Research Question", "research_question"),
            ("Hypothesis", "hypothesis"),
            ("Methodology", "methodology"),
            ("Key Findings", "key_findings"),
            ("Assumptions", "assumptions"),
            ("Limitations", "limitations"),
            ("Contributions", "contributions"),
            ("Theoretical Framework", "theoretical_framework"),
            ("Data Sources", "data_sources"),
        ]

        for label, key in fields:
            value = extraction.get(key, "N/A")
            lines.append(f"## {label}")
            lines.append(str(value))
            lines.append("")

        keywords = extraction.get("keywords", [])
        if keywords:
            kw_str = ", ".join(keywords)
            lines.append(f"**Keywords:** {kw_str}")
            lines.append("")

        lines.append(
            f"**Self-Assessed Confidence:** {extraction.get('confidence_self_assessment', 'N/A')}"
        )

        # Review section
        if review and not review.get("parse_error"):
            lines.append("---")
            lines.append("##  Review Assessment")
            completeness = review.get("completeness_score", "?")
            accuracy = review.get("accuracy_score", "?")
            overall = review.get("overall_quality", "?")
            lines.append(f"| Completeness | Accuracy | Overall |")
            lines.append(f"|-------------|----------|---------|")
            lines.append(f"| {completeness}/10 | {accuracy}/10 | {overall}/10 |")
            lines.append("")

            issues = review.get("issues", [])
            if issues:
                lines.append("### Issues")
                for issue in issues:
                    lines.append(f"- {issue}")
                lines.append("")

            notes = review.get("reviewer_notes", "")
            if notes:
                lines.append(f"> {notes}")

        markdown = "\n".join(lines)
        json_str = json.dumps(result, indent=2, ensure_ascii=False, default=str)

        return markdown, json_str

    except Exception as e:
        import traceback
        return f"**Error:** {str(e)}\n\n```\n{traceback.format_exc()}\n```", ""
    finally:
        dst_path.unlink(missing_ok=True)


def create_ui():
    """Build the Gradio interface."""
    with gr.Blocks(
        title="Research Paper Synthesizer",
        theme=gr.themes.Soft(),
    ) as demo:
        gr.Markdown("""
        # 📄 Research Paper Synthesizer
        **Upload a research paper PDF** to extract structured analysis — research question,
        methodology, findings, assumptions, limitations, and more.

        Powered by **DeepSeek** + **AG2 multi-agent pipeline** (Extractor → Reviewer).
        """)

        with gr.Row():
            with gr.Column(scale=1):
                pdf_input = gr.File(
                    label="Upload Research Paper (PDF)",
                    file_types=[".pdf"],
                    type="filepath",
                )
                submit_btn = gr.Button(
                    "🔬 Analyze Paper",
                    variant="primary",
                    size="lg",
                )

            with gr.Column(scale=2):
                output_md = gr.Markdown(
                    value="*Upload a PDF and click Analyze to see the structured report...*",
                )

        with gr.Accordion("Raw JSON Output", open=False):
            output_json = gr.Code(
                language="json",
                label="Structured JSON",
                lines=20,
            )

        submit_btn.click(
            fn=analyze_pdf,
            inputs=[pdf_input],
            outputs=[output_md, output_json],
        )

    return demo


if __name__ == "__main__":
    validate_config()
    print("Starting Research Paper Synthesizer Web UI...")
    print("Open http://localhost:7860 in your browser")
    demo = create_ui()
    demo.launch(server_name="0.0.0.0", server_port=7860, share=False)
