import pytest

from cytonavigator.presets import BUILTIN_PRESETS, load_presets, preset_settings


def test_builtin_presets_cover_the_supported_open_weight_models(tmp_path):
    presets = load_presets(tmp_path / "missing.toml")
    assert set(presets) == {
        "qwen3-32b",
        "qwen3-30b-a3b",
        "gpt-oss-20b",
        "mistral-small3.2-24b",
    }


def test_user_file_overrides_and_adds_presets(tmp_path):
    path = tmp_path / "models.toml"
    path.write_text(
        '[presets.qwen3-32b]\nbase_url = "http://localhost:8000/v1"\nmodel = "Qwen/Qwen3-32B"\n\n'
        '[presets.deepseek-api]\nbase_url = "https://api.deepseek.com"\nmodel = "deepseek-chat"\n'
        'api_key_env = "DEEPSEEK_API_KEY"\n'
    )
    presets = load_presets(path)
    assert presets["qwen3-32b"]["base_url"] == "http://localhost:8000/v1"
    assert presets["qwen3-32b"]["label"] == BUILTIN_PRESETS["qwen3-32b"]["label"]
    assert presets["deepseek-api"]["label"] == "deepseek-api"
    assert BUILTIN_PRESETS["qwen3-32b"]["base_url"].endswith(":11434/v1")


def test_incomplete_user_preset_is_rejected(tmp_path):
    path = tmp_path / "models.toml"
    path.write_text('[presets.broken]\nmodel = "x"\n')
    with pytest.raises(ValueError, match="base_url"):
        load_presets(path)


def test_preset_settings_reads_key_from_named_env(monkeypatch):
    monkeypatch.setenv("MY_KEY", "secret")
    presets = {"hosted": {"base_url": "https://x/v1", "model": "m", "api_key_env": "MY_KEY"}}
    settings = preset_settings(presets, "hosted")
    assert settings == {
        "provider": "openai_compatible",
        "model": "m",
        "base_url": "https://x/v1",
        "api_key": "secret",
    }
    assert preset_settings(presets, "hosted", api_key="typed")["api_key"] == "typed"


def test_unknown_preset_lists_available_names():
    with pytest.raises(ValueError, match="qwen3-32b"):
        preset_settings(load_presets(), "nope")


def test_agent_builds_with_openai_compatible_provider(tmp_path):
    from cytonavigator.agent import build_agent
    from cytonavigator.models import SessionWorkspace
    from cytonavigator.services import WorkspaceService

    service = WorkspaceService(SessionWorkspace(root=tmp_path))
    graph = build_agent(
        service, "openai_compatible", "qwen3:32b", None, "http://localhost:11434/v1"
    )
    assert graph is not None


def test_packaged_template_is_valid_and_adds_hosted_presets():
    from cytonavigator.presets import TEMPLATE_PATH

    presets = load_presets(TEMPLATE_PATH)
    assert "deepseek-api" in presets
    assert presets["qwen3-32b"]["base_url"].endswith(":11434/v1")


def test_init_models_copies_template_once(tmp_path, monkeypatch):
    from cytonavigator.cli import init_models

    target = tmp_path / "config" / "models.toml"
    monkeypatch.setenv("CYTONAV_MODELS_FILE", str(target))
    assert init_models() == 0
    assert "deepseek-api" in load_presets(target)
    assert init_models() == 1
