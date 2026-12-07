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
