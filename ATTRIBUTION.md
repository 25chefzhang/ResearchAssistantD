# Attribution

This project is a **fork and substantial rewrite** of the Research Paper Synthesizer submitted to the AG2 Hackathon (score: 6/25).

## Source

- **Repository:** https://github.com/azhao18/AG2_Hackathon/tree/kevin
- **Original Author:** kevin (kevinhui98@gmail.com)
- **Hackathon Submission:** AG2 Hackathon — Research Paper Synthesizer

## What Was Reused

The following concepts and components were carried forward from the original:

| Component | Original File | Reused As | Notes |
|-----------|--------------|-----------|-------|
| PDF text extraction | `hackathon.py` (PyMuPDF) | `tools/pdf_tools.py` | Rewritten with error handling, metadata extraction |
| AG2 agent pattern | `hackathon.py` (`autogen.beta.Agent` + `@tool`) | `agents/extractor_agent.py` | Same pattern, expanded prompt, DeepSeek backend |
| System prompt structure | `hackathon.py` (5-field prompt) | `prompts/extraction.py` | Expanded from 5 to 10 fields with JSON output format |

## What Was Rewritten / Added

The following are entirely new in this version:

| Component | Description |
|-----------|-------------|
| **Reviewer Agent** | Second AG2 agent that validates extraction accuracy, assigns quality scores, and flags hallucinations |
| **Two-Agent Pipeline** | Orchestrator that chains Extractor → Reviewer, saves structured output |
| **DeepSeek Integration** | Replaced Gemini/OpenRouter with DeepSeek API (OpenAI-compatible) |
| **Config Management** | `.env` + `python-dotenv` — no more hardcoded API keys |
| **CLI Interface** | `main.py` with Rich-formatted tables, multi-file batch processing |
| **Web UI** | `webui.py` — Gradio interface with drag-and-drop PDF upload and real-time Markdown reports |
| **Project Structure** | Modular `agents/`, `tools/`, `prompts/` layout with proper dependency management |
| **Output Format** | Strict JSON schema with 10 structured fields + review metadata |
| **Documentation** | README with 5-minute setup guide, architecture diagram, usage examples |

## Prompt Modules Reused

The following prompt blocks draw from the original system prompt design:

- Extractor Agent system prompt (`prompts/extraction.py`) — expands the original 5-element extraction (research question, key findings, assumptions, hypothesis, general findings) into a 10-field structured JSON schema
- The instruction "If any element is not explicitly stated, respond 'Not specified.' Do not invent information." is preserved from the original
