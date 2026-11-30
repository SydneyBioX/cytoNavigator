"""Presets for open-weight models served through an OpenAI-compatible endpoint.

Built-in presets target a local Ollama server. Users can override them or add
new ones, without code changes, in ``~/.cytonavigator/models.toml`` (or the file
named by ``CYTONAV_MODELS_FILE``)::

    [presets.qwen3-32b]                 # override a built-in, e.g. to use vLLM
    base_url = "http://localhost:8000/v1"
    model = "Qwen/Qwen3-32B"

    [presets.deepseek-api]              # add a hosted model
    label = "DeepSeek API"
    base_url = "https://api.deepseek.com"
    model = "deepseek-chat"
    api_key_env = "DEEPSEEK_API_KEY"
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

if sys.version_info >= (3, 11):
    import tomllib
else:  # pragma: no cover
    import tomli as tomllib

OLLAMA_URL = "http://localhost:11434/v1"
# Commented template users can copy (``cytonavigator init-models``) and extend.
TEMPLATE_PATH = Path(__file__).parent / "models.toml"

BUILTIN_PRESETS: dict[str, dict[str, str]] = {
    "qwen3-32b": {"label": "Qwen3 32B", "base_url": OLLAMA_URL, "model": "qwen3:32b"},
    "qwen3-30b-a3b": {
        "label": "Qwen3 30B-A3B",
        "base_url": OLLAMA_URL,
        "model": "qwen3:30b-a3b",
    },
    "gpt-oss-20b": {"label": "gpt-oss 20B", "base_url": OLLAMA_URL, "model": "gpt-oss:20b"},
    "mistral-small3.2-24b": {
        "label": "Mistral Small 3.2 24B",
        "base_url": OLLAMA_URL,
        "model": "mistral-small3.2:24b",
    },
}


def user_presets_path() -> Path:
    default = Path.home() / ".cytonavigator" / "models.toml"
    return Path(os.environ.get("CYTONAV_MODELS_FILE", default)).expanduser()


def load_presets(path: Path | str | None = None) -> dict[str, dict[str, str]]:
    """Return built-in presets merged with the user's presets file, if present."""
    presets = {name: dict(entry) for name, entry in BUILTIN_PRESETS.items()}
    path = Path(path) if path else user_presets_path()
    if not path.is_file():
        return presets
    with path.open("rb") as handle:
        user = tomllib.load(handle).get("presets", {})
    for name, entry in user.items():
        merged = {**presets.get(name, {}), **entry}
        missing = {"base_url", "model"} - merged.keys()
        if missing:
            raise ValueError(f"Preset {name!r} in {path} is missing {sorted(missing)}")
        merged.setdefault("label", name)
        presets[name] = merged
    return presets


def preset_settings(
    presets: dict[str, dict[str, str]], name: str, api_key: str | None = None
) -> dict:
    """Turn a preset into the settings consumed by ``build_agent``."""
    if name not in presets:
        raise ValueError(f"Unknown model preset {name!r}. Available: {', '.join(presets)}")
    preset = presets[name]
    env_name = preset.get("api_key_env")
    return {
        "provider": "openai_compatible",
        "model": preset["model"],
        "base_url": preset["base_url"],
        "api_key": api_key or (os.environ.get(env_name) if env_name else None),
    }
