"""The setup wizard must never print a full API key."""

from __future__ import annotations

import pytest

from etoro_tui import config, setup_wizard

PK = "public-key-0123456789"
UK = "user-key-9876543210"


@pytest.mark.parametrize(
    ("existing", "answers"),
    [
        (None, ["", PK, UK, "c", "n"]),  # new keys, pasted
        ((PK, UK), ["1", "c", "n"]),  # keep the stored keys
    ],
)
def test_print_option_shows_placeholders_not_keys(monkeypatch, capsys, existing, answers):
    def credentials():
        if existing is None:
            raise config.AuthMissingError("no credentials")
        return existing

    replies = iter(answers)
    monkeypatch.setattr(config, "get_credentials", credentials)
    monkeypatch.setattr(config, "get_credentials_source", lambda: "env")
    monkeypatch.setattr(config, "keyring_available", lambda: False)
    monkeypatch.setattr("builtins.input", lambda _prompt="": next(replies))

    assert setup_wizard.run_setup() == 0

    out = capsys.readouterr().out
    assert PK not in out
    assert UK not in out
    assert 'export ETORO_PUBLIC_KEY="<your public key>"' in out
    assert 'export ETORO_USER_KEY="<your user key>"' in out
