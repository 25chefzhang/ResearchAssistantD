"""Extractor Agent: parses a research paper PDF into structured JSON.

Uses AG2's autogen.beta.Agent with a DeepSeek backend. The agent has one tool:
read_pdf() — extracts text from the paper. The system prompt instructs it to
output a 10-field structured JSON.
"""

import json
import asyncio
from autogen.beta import Agent, tool, Context

from config import get_deepseek_config
from tools.pdf_tools import extract_text_from_pdf, get_pdf_metadata
from prompts.extraction import EXTRACTOR_SYSTEM_PROMPT


@tool
async def read_pdf(pdf_path: str, context: Context) -> str:
    """Read and return the full text of a PDF paper at the given path.

    Args:
        pdf_path: Absolute or relative path to the PDF file.

    Returns:
        Full text content of the paper, truncated to ~40000 chars to stay
        within context limits.
    """
    text = extract_text_from_pdf(pdf_path)
    max_chars = 40000
    if len(text) > max_chars:
        text = text[:max_chars] + "\n\n[Text truncated due to length; "
        "the most relevant sections are included.]"
    return text


async def extract_paper(pdf_path: str, temperature: float = 0.1) -> dict:
    """Run the Extractor Agent on a single paper.

    Args:
        pdf_path: Path to the research paper PDF.
        temperature: LLM temperature (lower = more consistent).

    Returns:
        Dict with structured extraction fields plus pdf_metadata.
    """
    config = get_deepseek_config(temperature=temperature)

    extractor = Agent(
        config=config,
        name="paper_extractor",
        prompt=EXTRACTOR_SYSTEM_PROMPT,
        tools=[read_pdf],
    )

    # Get metadata without LLM (PyMuPDF is deterministic)
    metadata = get_pdf_metadata(pdf_path)

    response = await extractor.ask(
        f"Please read the PDF at '{pdf_path}' and extract all structured "
        f"fields as specified in your instructions."
    )

    raw_output = response.body if hasattr(response, "body") else str(response)

    # Parse JSON — handle possible markdown fences from the model
    result = _parse_json_response(raw_output)

    # Merge PDF metadata
    result["pdf_metadata"] = metadata
    return result


def _parse_json_response(raw: str) -> dict:
    """Parse JSON from LLM output, handling common formatting issues."""
    # Strip markdown code fences if present
    cleaned = raw.strip()
    if cleaned.startswith("```"):
        # Remove opening fence (```json or ```)
        first_newline = cleaned.find("\n")
        if first_newline != -1:
            cleaned = cleaned[first_newline + 1:]
        # Remove closing fence
        if cleaned.endswith("```"):
            cleaned = cleaned[:-3]
        cleaned = cleaned.strip()

    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        # Last resort: try to find JSON object between { and }
        start = raw.find("{")
        end = raw.rfind("}") + 1
        if start != -1 and end > start:
            try:
                return json.loads(raw[start:end])
            except json.JSONDecodeError:
                pass
        return {"raw_output": raw, "parse_error": True}
