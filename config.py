"""Configuration for Research Paper Synthesizer.

Loads settings from .env file. Uses DeepSeek API (OpenAI-compatible).
"""

import os
from dotenv import load_dotenv

load_dotenv()

DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")
DEEPSEEK_BASE_URL = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
DEEPSEEK_MODEL = os.getenv("DEEPSEEK_MODEL", "deepseek-chat")


def validate_config():
    """Ensure required environment variables are set."""
    if not DEEPSEEK_API_KEY:
        raise RuntimeError(
            "DEEPSEEK_API_KEY not set.\n"
            "  1. Copy .env.example to .env\n"
            "  2. Fill in your DeepSeek API key\n"
            "  3. Get a key at: https://platform.deepseek.com/api_keys"
        )


def get_deepseek_config(temperature: float = 0.1, max_tokens: int = 4096):
    """Build an AG2 OpenAIConfig for DeepSeek."""
    from autogen.beta.config import OpenAIConfig

    validate_config()
    return OpenAIConfig(
        model=DEEPSEEK_MODEL,
        api_key=DEEPSEEK_API_KEY,
        base_url=DEEPSEEK_BASE_URL,
        temperature=temperature,
        max_completion_tokens=max_tokens,
    )
