import json
from pathlib import Path

from parakh.plan import estimate, interval, measured

ROOT = Path(__file__).parents[1]
M = {"start_s": 60, "load_s": 200, "pages_per_s": 0.5, "usd_per_s": 0.001, "start_usd": 0.03}


def test_estimate_by_hand():
    assert estimate(1000, 1, 1, M) == {"pages": 1000, "gpus": 1, "minutes": 37.7, "usd": 2.23}
    assert estimate(1000, 10, 2, M) == {"pages": 1000, "gpus": 10, "minutes": 11.0, "usd": 6.3}


def test_small_samples_give_a_wide_range():
    low, high = interval(1, 12)
    assert 0.01 < low < 0.02 and 0.35 < high < 0.36


def test_document_shows_the_saved_estimates():
    plan = json.loads((ROOT / "results/volume-plan.json").read_text(encoding="utf-8"))
    text = (ROOT / "docs/volume-plan.md").read_text(encoding="utf-8")
    assert plan["measured"] == measured()
    for row in plan["key_only"] + plan["both_ways"] + [plan["pilot"], plan["one_lost_shard"]]:
        assert f"{row['usd']:.2f} USD" in text
    for row in plan["key_only"] + plan["both_ways"]:
        h, m = divmod(round(row["minutes"]), 60)
        assert (f"{h} h {m} min" if h else f"{m} min") in text
