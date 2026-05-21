import lib.service_control as service_control


def test_format_status_lines_does_not_advertise_missing_pulse_app(monkeypatch, tmp_path):
    pulse_dir = tmp_path / "missing-pulse"
    monkeypatch.setattr(service_control, "SPARK_PULSE_DIR", pulse_dir)

    lines = service_control.format_status_lines(
        {
            "mind": {"running": True, "healthy": True},
            "sparkd": {"running": True, "healthy": True},
            "pulse": {"running": False, "healthy": False},
            "bridge_worker": {"running": False, "heartbeat_age_s": None},
            "scheduler": {"running": False, "heartbeat_age_s": None},
            "watchdog": {"running": False},
        }
    )

    assert f"[spark] pulse_dir: {pulse_dir} (app.py missing)" in lines
    assert "Spark Pulse: unavailable (app.py missing)" in lines
    assert f"Spark Pulse: {service_control.PULSE_URL}" not in lines
