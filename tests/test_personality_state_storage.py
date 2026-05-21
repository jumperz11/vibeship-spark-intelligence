from pathlib import Path

from lib import aha_tracker, spark_voice


def test_spark_voice_uses_home_spark_dir():
    expected_dir = Path.home() / ".spark"

    assert spark_voice.SPARK_DIR == expected_dir
    assert spark_voice.VOICE_FILE == expected_dir / "voice.json"
    assert Path(__file__).resolve().parents[1] not in spark_voice.VOICE_FILE.parents


def test_aha_tracker_uses_home_spark_dir():
    expected_dir = Path.home() / ".spark"

    assert aha_tracker.SPARK_DIR == expected_dir
    assert aha_tracker.AHA_FILE == expected_dir / "aha_moments.json"
    assert Path(__file__).resolve().parents[1] not in aha_tracker.AHA_FILE.parents
