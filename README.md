# 📄 Research Paper Synthesizer

Extract structured analysis from academic PDFs using a two-agent AI pipeline.

**How it works:** Upload a research paper PDF → Extractor Agent reads and parses 10 structured fields → Reviewer Agent validates accuracy → You get a formatted report with quality scores.

Powered by **DeepSeek** + **AG2** (autogen.beta multi-agent framework).

## ⚡ 5-Minute Setup

```bash
# 1. Clone the repo
git clone <your-repo-url>
cd research-paper-synthesizer

# 2. Create virtual environment
python3 -m venv .venv
source .venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure API key
cp .env.example .env
# Edit .env and add your DeepSeek API key
# Get one at: https://platform.deepseek.com/api_keys

# 5. Run!
python main.py your-paper.pdf          # CLI with Rich tables
python webui.py                        # Gradio web interface
```

## 🚀 Usage

### CLI Mode

```bash
# Single paper
python main.py paper.pdf

# Multiple papers
python main.py paper1.pdf paper2.pdf

# Raw JSON output
python main.py paper.pdf --json

# Skip reviewer (faster)
python main.py paper.pdf --no-review
```

### Web UI

```bash
python webui.py
# Open http://localhost:7860 — drag & drop PDF, get instant report
```

## 🧠 Architecture

```
                   ┌──────────────────────┐
                   │   PDF Upload         │
                   └──────────┬───────────┘
                              │
                              ▼
                   ┌──────────────────────┐
                   │  Extractor Agent      │
                   │  (DeepSeek + AG2)     │
                   │                       │
                   │  • Reads PDF text     │
                   │  • Extracts 10 fields │
                   │  • Outputs JSON       │
                   └──────────┬───────────┘
                              │
                              ▼
                   ┌──────────────────────┐
                   │  Reviewer Agent       │
                   │  (DeepSeek + AG2)     │
                   │                       │
                   │  • Validates accuracy │
                   │  • Scores quality     │
                   │  • Flags issues       │
                   └──────────┬───────────┘
                              │
                              ▼
                   ┌──────────────────────┐
                   │  Structured Report    │
                   │  (JSON + Markdown)    │
                   └──────────────────────┘
```

## 📋 Extracted Fields

| Field | Description |
|-------|-------------|
| Research Question | Central question/objective |
| Hypothesis | Tested hypotheses |
| Methodology | Design, methods, sample, analysis |
| Key Findings | Results with effect sizes |
| Assumptions | Explicit/implicit assumptions |
| Limitations | Author-acknowledged limits |
| Contributions | New knowledge contributed |
| Theoretical Framework | Guiding theory/model |
| Data Sources | Data origin and type |
| Keywords | 5-10 key terms |

## 📁 Project Structure

```
research-paper-synthesizer/
├── agents/
│   ├── extractor_agent.py   # AG2 agent: PDF → structured JSON
│   └── reviewer_agent.py    # AG2 agent: validate extraction
├── tools/
│   └── pdf_tools.py         # PyMuPDF: text extraction + metadata
├── prompts/
│   ├── extraction.py        # Extractor system/user prompts
│   └── review.py            # Reviewer system/user prompts
├── config.py                # DeepSeek API config (.env based)
├── pipeline.py              # Two-agent orchestrator
├── main.py                  # CLI entry point (Rich tables)
├── webui.py                 # Gradio web interface
├── output/                  # Saved JSON reports
└── requirements.txt
```

## 🔧 Configuration

All settings via `.env`:

```bash
DEEPSEEK_API_KEY=sk-...              # Required
DEEPSEEK_BASE_URL=https://api.deepseek.com   # Default
DEEPSEEK_MODEL=deepseek-chat         # Default
```

## 📝 License

MIT

---

*Originally forked from [AG2_Hackathon](https://github.com/azhao18/AG2_Hackathon/tree/kevin) — substantially rewritten with two-agent architecture, DeepSeek integration, and polished UX.*
