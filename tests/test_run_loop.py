"""Tests fuer run_loop.py: Heartbeat/Totmann-Schalter (PLAN Stufe A3) und dass
Job-Fehler nicht nur in stdout verschwinden, sondern per Telegram gemeldet
werden -- der reale 18h-Netzausfall am 04.09. blieb genau deshalb unbemerkt."""

from __future__ import annotations

from src import db, paper_trading, run_loop
from src.main import SignalRun


class _FakeSignal:
    """Minimal-Double fuer TechnicalSignal -- signal_job braucht hier nur
    .candidate, format_signal_message() selbst wird in diesen Tests gemockt."""
    def __init__(self, candidate: str) -> None:
        self.candidate = candidate
        self.symbol = "BTC/USD"


def _patch_signal_job_plumbing(monkeypatch, result: SignalRun) -> None:
    """Alles rund um signal_job stumm schalten, damit nur die
    Nachrichten-Weiche (send_signal_message vs. send_telegram) uebrig bleibt --
    kein echtes SQLite, kein echter Exchange-Call noetig."""
    monkeypatch.setattr(db, "connect_with_retry", lambda path: None)
    monkeypatch.setattr(db, "is_paused", lambda conn: False)
    monkeypatch.setattr(paper_trading, "check_circuit_breakers", lambda conn: (False, ""))
    monkeypatch.setattr(run_loop, "generate_signal", lambda *a, **kw: result)
    monkeypatch.setattr(run_loop, "format_signal_message", lambda *a, **kw: "MSG")


def test_signal_job_sends_via_send_signal_message_not_plain_telegram(monkeypatch):
    """Kernstueck der Buttons-Freischaltung (2026-09-07): signal_job muss die
    Nachricht ueber send_signal_message() verschicken (die dann selbst je
    nach notify._actions_enabled() entscheidet), NIE direkt ueber
    send_telegram() -- sonst kaeme die Signal-Nachricht nie mit Buttons an,
    egal wie _actions_enabled() steht."""
    result = SignalRun(signal=_FakeSignal("LONG"), proposal=None, macro=None, signal_id=42)
    _patch_signal_job_plumbing(monkeypatch, result)

    calls = []
    monkeypatch.setattr(run_loop, "send_signal_message", lambda text, signal_id: calls.append((text, signal_id)) or True)
    monkeypatch.setattr(run_loop, "send_telegram", lambda text: (_ for _ in ()).throw(
        AssertionError("send_telegram haette fuer ein Signal nicht direkt aufgerufen werden duerfen")))

    run_loop.signal_job("BTC/USD", "1h", "kraken", False, "mock")

    assert calls == [("MSG", 42)]


def test_signal_job_sends_nothing_when_no_candidate(monkeypatch):
    result = SignalRun(signal=_FakeSignal("NONE"), proposal=None, macro=None, signal_id=7)
    _patch_signal_job_plumbing(monkeypatch, result)

    calls = []
    monkeypatch.setattr(run_loop, "send_signal_message", lambda text, signal_id: calls.append((text, signal_id)) or True)

    run_loop.signal_job("BTC/USD", "1h", "kraken", False, "mock")

    assert calls == []


def test_heartbeat_sends_message_and_resets_counters(monkeypatch):
    sent = []
    monkeypatch.setattr(run_loop, "send_telegram", lambda text: sent.append(text) or True)

    run_loop._heartbeat_stats["checks"] = 7
    run_loop._heartbeat_stats["candidates"] = 2

    run_loop.heartbeat_job()

    assert len(sent) == 1
    assert "7 Signal-Check" in sent[0]
    assert "2 Kandidat" in sent[0]
    assert run_loop._heartbeat_stats == {"checks": 0, "candidates": 0}


def test_heartbeat_survives_telegram_failure(monkeypatch, capsys):
    def boom(text):
        raise RuntimeError("Netz weg")
    monkeypatch.setattr(run_loop, "send_telegram", boom)

    run_loop.heartbeat_job()  # darf nicht werfen

    captured = capsys.readouterr()
    assert "FEHLER in heartbeat_job" in captured.out


def test_alert_error_sends_telegram_message(monkeypatch):
    sent = []
    monkeypatch.setattr(run_loop, "send_telegram", lambda text: sent.append(text) or True)

    run_loop._alert_error("signal_job", ValueError("kaputt"))

    assert len(sent) == 1
    assert "signal_job" in sent[0]
    assert "kaputt" in sent[0]


def test_alert_error_does_not_raise_when_telegram_itself_fails(monkeypatch, capsys):
    def boom(text):
        raise RuntimeError("Netz weg")
    monkeypatch.setattr(run_loop, "send_telegram", boom)

    run_loop._alert_error("signal_job", ValueError("kaputt"))  # darf nicht werfen

    captured = capsys.readouterr()
    assert "FEHLER in signal_job" in captured.out
    assert "Telegram-Alarm selbst fehlgeschlagen" in captured.out
