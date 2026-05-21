from pathlib import Path

from lib import growth_tracker


def test_growth_tracker_uses_home_spark_dir():
    expected = Path.home() / ".spark" / "growth.json"

    assert growth_tracker.GrowthTracker.GROWTH_FILE == expected
    assert ".spark/growth.json" in str(growth_tracker.GrowthTracker.GROWTH_FILE)
    assert Path(__file__).resolve().parents[1] not in growth_tracker.GrowthTracker.GROWTH_FILE.parents
