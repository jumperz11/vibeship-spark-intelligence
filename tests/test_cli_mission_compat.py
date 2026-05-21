import sys

import spark.cli as spark_cli


def run_cli(monkeypatch, capsys, *args):
    monkeypatch.setattr(sys, "argv", ["spark", *args])
    spark_cli.main()
    return capsys.readouterr().out


def test_smoke_first_run_points_to_current_readiness_commands(monkeypatch, capsys):
    out = run_cli(monkeypatch, capsys, "smoke", "first-run")

    assert "Spark Compete mission compatibility command" in out
    assert "spark health" in out
    assert "spark status" in out
    assert "spark services" in out


def test_providers_status_points_to_advisory_doctor(monkeypatch, capsys):
    out = run_cli(monkeypatch, capsys, "providers", "status")

    assert "Spark Compete mission compatibility command" in out
    assert "spark advisory doctor" in out
    assert "do not paste provider keys" in out


def test_live_status_points_to_services(monkeypatch, capsys):
    out = run_cli(monkeypatch, capsys, "live", "status")

    assert "Spark Compete mission compatibility command" in out
    assert "spark services" in out
    assert "spark status" in out


def test_security_audit_is_read_only_guidance(monkeypatch, capsys):
    out = run_cli(monkeypatch, capsys, "security", "audit")

    assert "Spark Compete mission compatibility command" in out
    assert "No destructive action" in out
    assert "bounded/redacted" in out


def test_update_is_safe_guidance_only(monkeypatch, capsys):
    out = run_cli(monkeypatch, capsys, "update")

    assert "Spark Compete mission compatibility command" in out
    assert "does not run an automatic updater" in out
    assert "rollback path" in out
