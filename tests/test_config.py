"""Settings. These tests never read a real key."""

import pytest

from brainharness import config
from brainharness.models import get_model, provider_for


def test_key_status_reports_only_whether_a_key_is_set(monkeypatch):
    for name in config.KEY_NAMES:
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("OPENROUTER_API_KEY", "not-a-real-key")
    status = config.key_status()
    assert status["OPENROUTER_API_KEY"] is True
    assert status["OPENAI_API_KEY"] is False
    assert all(isinstance(v, bool) for v in status.values())


def test_a_name_with_a_slash_goes_to_openrouter():
    assert provider_for("vendor/model") == "openrouter"
    assert provider_for("model") == "openai"


def test_a_missing_model_name_is_a_clear_error(monkeypatch):
    monkeypatch.setattr(config, "load_env", lambda path=None: None)
    monkeypatch.setattr("brainharness.models.load_env", lambda path=None: None)
    monkeypatch.delenv("MODEL_REASON", raising=False)
    with pytest.raises(config.ConfigError):
        get_model("reason")


def test_an_unknown_role_is_refused():
    with pytest.raises(config.ConfigError):
        config.model_for("manager")


def test_a_timeout_is_in_seconds_for_every_provider(monkeypatch):
    # found with a real key: OpenRouter's client counts in milliseconds, so 40 meant 40 ms and every call timed out
    monkeypatch.setenv("OPENROUTER_API_KEY", "not-a-real-key")
    from brainharness.models import make_model

    assert make_model("vendor/model", timeout=40, max_retries=0).request_timeout == 40_000


def test_the_openrouter_models_share_one_cap(tmp_path):
    import json

    from brainharness.harness.budget import spent

    for i, (name, usd) in enumerate([("gpt-6-luna", 1.0), ("qwen/a", 0.2), ("nvidia/b", 0.3)]):
        folder = tmp_path / f"run{i}"
        folder.mkdir()
        (folder / "record.json").write_text(json.dumps({"setting": {"models": {"reason": name}}, "cost": {"usd": usd}}))
    assert spent(tmp_path, "gpt-6-luna") == 1.0 and spent(tmp_path, "qwen/a") == 0.2
    assert spent(tmp_path, "qwen/a", every_routed_model=True) == 0.5


def test_one_model_under_two_names_shares_one_cap(tmp_path):
    """OpenAI's gpt-6.2-sol and OpenRouter's openai/gpt-6.2-sol are one model with one cap."""
    import json

    from brainharness.harness.budget import spent

    for i, name in enumerate(("openai/gpt-6.2-sol", "gpt-6.2-sol", "gpt-6-luna")):
        d = tmp_path / str(i)
        d.mkdir()
        (d / "record.json").write_text(json.dumps({"setting": {"models": {"build": name}}, "cost": {"usd": 1.0}}))
    assert spent(tmp_path, "gpt-6.2-sol") == 2.0 and spent(tmp_path, "openai/gpt-6.2-sol") == 2.0
    assert spent(tmp_path, "gpt-6-luna") == 1.0
