"""Reviewer Agent: validates Extractor output against original paper.

Second cooperating agent in the two-agent pipeline. Checks completeness,
accuracy, and flags hallucinations in the extracted structured data.
"""

import json
import asyncio
from autogen.beta import Agent, tool, Context

from config import get_deepseek_config
from tools.pdf_tools import extract_text_from_pdf
from prompts.review import REVIEWER_SYSTEM_PROMPT, REVIEWER_USER_PROMPT


@tool
async def read_paper_for_review(pdf_path: str, context: Context) -> str:
    """Read the full paper text for validation purposes.

    Args:
        pdf_path: Path to the PDF.

    Returns:
        Full text, truncated if needed.
    """
    text = extract_text_from_pdf(pdf_path)
    max_chars = 40000
    if len(text) > max_chars:
        text = text[:max_chars] + "\n\n[Text truncated]"
    return text


async def review_extraction(pdf_path: str, extraction: dict) -> dict:
    """Run Reviewer Agent to validate an extraction.

    Args:
        pdf_path: Path to the original paper PDF.
        extraction: Dict output from the Extractor Agent.

    Returns:
        Review dict with scores, issues, and corrected fields.
    """
    config = get_deepseek_config(temperature=0.1)

    # Get paper text (truncate for context; reviewer doesn't need full text)
    paper_text = extract_text_from_pdf(pdf_path)
    if len(paper_text) > 25000:
        paper_text = paper_text[:25000]

    # Strip pdf_metadata from extraction before sending to reviewer
    # (it's not part of the LLM output)
    extraction_clean = {k: v for k, v in extraction.items() if k != "pdf_metadata"}
    extraction_json = json.dumps(extraction_clean, indent=2, ensure_ascii=False)

    reviewer = Agent(
        config=config,
        name="paper_reviewer",
        prompt=REVIEWER_SYSTEM_PROMPT,
        tools=[read_paper_for_review],
    )

    prompt = REVIEWER_USER_PROMPT.format(
        paper_text=paper_text,
        extraction_json=extraction_json,
    )

    response = await reviewer.ask(
        f"Please review the extraction from '{pdf_path}' for accuracy and completeness."
    )

    raw_output = response.body if hasattr(response, "body") else str(response)
    review = _parse_json_response(raw_output)
    return review


def _parse_json_response(raw: str) -> dict:
    """Parse JSON from LLM output, handling common formatting issues."""
    cleaned = raw.strip()
    if cleaned.startswith("```"):
        first_newline = cleaned.find("\n")
        if first_newline != -1:
            cleaned = cleaned[first_newline + 1:]
        if cleaned.endswith("```"):
            cleaned = cleaned[:-3]
        cleaned = cleaned.strip()

    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        start = raw.find("{")
        end = raw.rfind("}") + 1
        if start != -1 and end > start:
            try:
                return json.loads(raw[start:end])
            except json.JSONDecodeError:
                pass
        return {"raw_output": raw, "parse_error": True}
