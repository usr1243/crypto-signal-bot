"""
Tests fuer notify._actions_enabled() / send_signal_message() -- die
Freischaltung der Telegram-Buttons [Ausfuehren][Ignorieren][Spaeter]
(2026-09-07). send_telegram_with_actions() selbst (echter HTTP-Call) wird
hier bewusst NICHT erneut getestet -- nur, dass send_signal_message anhand
von _actions_enabled() korrekt zwischen ihr und dem reinen send_telegram()
umschaltet, und dass _actions_enabled() die richtigen Env-Variablen liest.

Jeder Test raeumt die drei relevanten Env-Variablen zuerst weg (delenv,
raising=False) -- sonst wuerde eine echte lokale .env mit gesetzten Keys
diese Tests unbemerkt verfaelschen.
"""

from __future__ import annotations

from src import notify

ENV_VARS = ("TELEGRAM_ACTIONS_ENABLED", "EXCHANGE_API_KEY", "EXCHANGE_API_SECRET")


def _clear_env(monkeypatch):
    for var in ENV_VARS:
        monkeypatch.delenv(var, raising=False)


def test_actions_disabled_by_default(monkeypatch):
    _clear_env(monkeypatch)
    assert notify._actions_enabled() is False


def test_actions_enabled_via_explicit_test_flag(monkeypatch):
    _clear_env(monkeypatch)
    monkeypatch.setenv("TELEGRAM_ACTIONS_ENABLED", "true")
    assert notify._actions_enabled() is True


def test_actions_enabled_when_exchange_account_connected(monkeypatch):
    _clear_env(monkeypatch)
    monkeypatch.setenv("EXCHANGE_API_KEY", "key123")
    monkeypatch.setenv("EXCHANGE_API_SECRET", "secret456")
    assert notify._actions_enabled() is True


def test_actions_disabled_when_only_key_set_without_secret(monkeypatch):
    """Halb konfiguriert (nur der Key, kein Secret) zaehlt NICHT als
    verbundenes Konto -- sonst koennte ein Button-Klick spaeter unerwartet
    gegen eine kaputte Exchange-Verbindung laufen."""
    _clear_env(monkeypatch)
    monkeypatch.setenv("EXCHANGE_API_KEY", "key123")
    assert notify._actions_enabled() is False


def test_actions_disabled_when_only_secret_set_without_key(monkeypatch):
    _clear_env(monkeypatch)
    monkeypatch.setenv("EXCHANGE_API_SECRET", "secret456")
    assert notify._actions_enabled() is False


def test_actions_enabled_treats_flag_case_insensitively(monkeypatch):
    _clear_env(monkeypatch)
    monkeypatch.setenv("TELEGRAM_ACTIONS_ENABLED", "TRUE")
    assert notify._actions_enabled() is True


def test_send_signal_message_uses_buttons_when_actions_enabled(monkeypatch):
    monkeypatch.setattr(notify, "_actions_enabled", lambda: True)
    calls = []
    monkeypatch.setattr(notify, "send_telegram_with_actions", lambda text, signal_id: calls.append((text, signal_id)) or True)
    monkeypatch.setattr(notify, "send_telegram", lambda text: (_ for _ in ()).throw(AssertionError("send_telegram haette nicht aufgerufen werden duerfen")))

    result = notify.send_signal_message("Testnachricht", 42)

    assert result is True
    assert calls == [("Testnachricht", 42)]


def test_send_signal_message_uses_plain_text_when_actions_disabled(monkeypatch):
    monkeypatch.setattr(notify, "_actions_enabled", lambda: False)
    calls = []
    monkeypatch.setattr(notify, "send_telegram", lambda text: calls.append(text) or True)
    monkeypatch.setattr(notify, "send_telegram_with_actions", lambda text, signal_id: (_ for _ in ()).throw(AssertionError("send_telegram_with_actions haette nicht aufgerufen werden duerfen")))

    result = notify.send_signal_message("Testnachricht", 42)

    assert result is True
    assert calls == ["Testnachricht"]
