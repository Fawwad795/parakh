"""Time and cost for many pages, worked out from measured runs:  python -m parakh.plan

Reads the speed test, the benchmark and Modal's bill in results/, and writes results/volume-plan.json.
"""

import csv
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SPEED = "volume-20261225-125426-gemma-4-31b-500"
BENCH = "20261225-123509"
PAGES, QUESTIONS, SHARD, PILOT = 10_000, 6, 250, 100


def interval(k, n, z=1.96):
    """Wilson 95% range for a share of k in n. It stays honest when n is small."""
    p, d = k / n, 1 + z * z / n
    mid, half = (p + z * z / (2 * n)) / d, z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return mid - half, mid + half


def estimate(pages, gpus, work, m):
    """work: 1 for the key only, more when each page is graded both ways."""
    seconds = m["start_s"] + m["load_s"] + pages * work / (gpus * m["pages_per_s"])
    usd = gpus * ((seconds - m["start_s"]) * m["usd_per_s"] + m["start_usd"])
    return {"pages": pages, "gpus": gpus, "minutes": round(seconds / 60, 1), "usd": round(usd, 2)}


def measured():
    def read(name):
        return json.loads((ROOT / "results" / name).read_text(encoding="utf-8"))

    v = read(f"{SPEED}.json")
    t = next(x for x in read(f"runs/{BENCH}/timing.json") if x["model"] == v["model"])
    billed = read("modal-cost.json")["runs"][SPEED]
    with open(ROOT / f"results/runs/{BENCH}/items.csv", encoding="utf-8-sig", newline="") as f:
        marks = {(r["page"], r["q"], r["mode"]): r["mark"] for r in csv.DictReader(f)
                 if r["model"] == v["model"] and r["variant"] == "original"}
    asked = {k[:2] for k in marks}
    return {
        "model": v["model"], "gpu": v["gpu"], "pages_per_s": v["pages_per_s_per_gpu"], "load_s": v["load_s_mean"],
        "usd_per_s": t["usd_per_second"],
        "start_s": round(v["wall_s"] - v["container_s"] / v["containers"], 1),
        "start_usd": round((billed - v["usd_measured"]) / v["containers"], 4),
        "both_ways_work": round(1 + t["read_s"] / t["direct_s"], 3),
        "questions": len(asked), "disagreed": sum(marks[(*k, "direct")] != marks[(*k, "read")] for k in asked),
    }


def main():
    m = measured()
    low, high = interval(m["disagreed"], m["questions"])
    total = PAGES * QUESTIONS
    out = {
        "note": "Estimates. Only the values under 'measured' come straight from runs.",
        "measured": m,
        "key_only": [estimate(PAGES, g, 1, m) for g in (1, 5, 10)],
        "both_ways": [estimate(PAGES, g, m["both_ways_work"], m) for g in (1, 5, 10)],
        "teacher_questions": {"of": total, "expected": round(total * m["disagreed"] / m["questions"]),
                              "low": round(total * low), "high": round(total * high)},
        "pilot": estimate(PILOT, 1, m["both_ways_work"], m),
        "one_lost_shard": {"pages": SHARD, **{k: v for k, v in estimate(SHARD, 1, m["both_ways_work"], m).items()
                                              if k in ("minutes", "usd")}},
    }
    (ROOT / "results/volume-plan.json").write_text(json.dumps(out, indent=2), encoding="utf-8", newline="\n")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
