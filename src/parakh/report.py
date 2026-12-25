"""Turn a run folder into tables and charts:  python -m parakh.report results/runs/<run-id>"""

import csv
import json
import sys
from pathlib import Path

import yaml

from parakh.score import item_rows, summarise, triage

ROOT = Path(__file__).resolve().parents[2]


def load_truth(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return {(r["page"], int(r["q"])): {"answer": r["answer"], "mark": int(r["mark"])} for r in csv.DictReader(f)}


def pct(x):
    return "n/a" if x is None else f"{100 * x:.1f}%"


def main(run_dir):
    run = Path(run_dir)
    quizzes = yaml.safe_load((ROOT / "configs/quizzes.yaml").read_text(encoding="utf-8"))
    truth = load_truth(ROOT / "data/truth.csv")
    timing = json.loads((run / "timing.json").read_text(encoding="utf-8"))
    rows, table = [], []
    for t in timing:
        if t["error"]:
            table.append({"model": t["model"], "error": t["error"]})
            continue
        recs = [json.loads(x) for x in (run / f"{t['model']}.jsonl").read_text(encoding="utf-8").splitlines()]
        mine = [r for rec in recs for r in item_rows(rec, quizzes[rec["quiz"]], truth)]
        rows += mine
        orig = [r for r in mine if r["variant"] == "original"]
        s_page = (t["prep_s"] + t["infer_s"]) / t["requests"]
        entry = {"model": t["model"], "error": None, "gpu": t["gpu"], "seconds_per_page": s_page,
                 "usd_per_1000_pages": 1000 * s_page * t["usd_per_second"], **triage(orig)}
        for mode in ("direct", "read"):
            sel = [r for r in orig if r["mode"] == mode]
            entry[mode] = summarise(sel)
            for quiz in ("math", "urdu"):
                entry[f"{mode}_{quiz}"] = summarise([r for r in sel if r["quiz"] == quiz])
            for v in ("tilted", "dim_blur"):
                entry[f"{mode}_{v}"] = summarise([r for r in mine if r["mode"] == mode and r["variant"] == v])
        table.append(entry)

    good = sorted((e for e in table if not e["error"]),
                  key=lambda e: -max(e["direct"]["mark_accuracy"], e["read"]["mark_accuracy"]))
    lines = ["# Results", "", f"Run `{run.name}`. Original photos only, unless a column says otherwise.", "",
             "| Model | Direct | Read, then rules | Maths (direct) | Urdu (direct) | Wrong answers passed (direct) "
             "| Mean total error (direct, marks) | CER (read) | s per page | USD per 1,000 pages |",
             "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for e in good:
        d, r = e["direct"], e["read"]
        lines.append(
            f"| {e['model']} | {d['correct_marks']}/{d['items']} ({pct(d['mark_accuracy'])}) "
            f"| {r['correct_marks']}/{r['items']} ({pct(r['mark_accuracy'])}) "
            f"| {pct(e['direct_math']['mark_accuracy'])} | {pct(e['direct_urdu']['mark_accuracy'])} "
            f"| {pct(d['wrong_answers_passed'])} | {d['total_mark_error']:.2f} | {r['cer']:.3f} "
            f"| {e['seconds_per_page']:.2f} | {e['usd_per_1000_pages']:.3f} |")
    lines += ["", "## Same model, both ways: accept only when they agree", "",
              "| Model | Sent to a teacher | Accuracy when both agree |", "| --- | --- | --- |"]
    lines += [f"| {e['model']} | {pct(e['to_teacher'])} | {pct(e['accuracy_when_agreed'])} |" for e in good]
    lines += ["", "## Photo quality (direct, mark accuracy)", "", "| Model | Original | Tilted | Dim and blurred |",
              "| --- | --- | --- | --- |"]
    lines += [f"| {e['model']} | {pct(e['direct']['mark_accuracy'])} | {pct(e['direct_tilted']['mark_accuracy'])} "
              f"| {pct(e['direct_dim_blur']['mark_accuracy'])} |" for e in good]
    failed = [e for e in table if e["error"]]
    if failed:
        lines += ["", "## Did not run", ""] + [f"- {e['model']}: {e['error']}" for e in failed]
    (run / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (run / "summary.json").write_text(json.dumps(table, indent=2), encoding="utf-8")
    if rows:
        with open(run / "items.csv", "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
        charts(run, good)
    print("\n".join(lines))


def charts(run, good):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    names = [e["model"] for e in good][::-1]
    y = range(len(names))
    blue, orange, grey = "#2563EB", "#EA580C", "#6B7280"

    def clean(ax):
        ax.spines[["top", "right"]].set_visible(False)

    fig, ax = plt.subplots(figsize=(10, 1.6 + 0.62 * len(names)))
    for off, mode, colour, label in ((0.2, "direct", blue, "Model marks with the key"),
                                     (-0.2, "read", orange, "Model reads, rules mark")):
        vals = [100 * e[mode]["mark_accuracy"] for e in good][::-1]
        bars = ax.barh([i + off for i in y], vals, 0.36, color=colour, label=label)
        ax.bar_label(bars, fmt="%.0f", padding=3, fontsize=9)
    ax.set_yticks(list(y), names)
    ax.set_xlim(0, 109)
    ax.set_xlabel("Marks that match the human marks (%)")
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2, frameon=False)
    clean(ax)
    fig.tight_layout()
    fig.savefig(run / "accuracy.png", dpi=200)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(10, 1.6 + 0.5 * len(names)))
    grid = [[100 * (e[k]["mark_accuracy"] or 0) for k in ("direct_math", "direct_urdu", "read_math", "read_urdu")]
            for e in good]
    ax.imshow(grid, cmap="Blues", vmin=0, vmax=100, aspect="auto")
    ax.set_xticks(range(4), ["Maths, direct", "Urdu, direct", "Maths, read", "Urdu, read"])
    ax.set_yticks(range(len(good)), [e["model"] for e in good])
    for i, line in enumerate(grid):
        for j, v in enumerate(line):
            ax.text(j, i, f"{v:.0f}", ha="center", va="center", color="white" if v > 60 else "black")
    fig.tight_layout()
    fig.savefig(run / "by_subject.png", dpi=200)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(10, 1.6 + 0.42 * len(names)))
    bars = ax.barh(list(y), [e["usd_per_1000_pages"] for e in good][::-1], color=grey)
    ax.bar_label(bars, fmt="$%.3f", padding=3, fontsize=9)
    ax.set_yticks(list(y), names)
    ax.margins(x=0.15)
    ax.set_xlabel("GPU cost per 1,000 pages in the small benchmark batch (USD)")
    clean(ax)
    fig.tight_layout()
    fig.savefig(run / "cost.png", dpi=200)
    plt.close(fig)


if __name__ == "__main__":
    main(sys.argv[1])
