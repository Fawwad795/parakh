"""Turn run folders into tables and charts:  python -m parakh.report results/runs/<run-id> [<another run>]

Several folders make one table, saved in the first folder. Muse needs this, because it runs on its own."""

import csv
import json
import sys
from pathlib import Path

import yaml

from parakh.score import item_rows, mean, rank_key, summarise, triage

ROOT = Path(__file__).resolve().parents[2]


def load_truth(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return {(r["page"], int(r["q"])): {"answer": r["answer"], "mark": int(r["mark"])} for r in csv.DictReader(f)}


def pct(x):
    return "n/a" if x is None else f"{100 * x:.1f}%"


def load_timing(runs):
    """One row per model. Runs with other images, prompts or limits are not comparable, so stop."""
    timing = [{**t, "dir": r} for r in runs for t in json.loads((r / "timing.json").read_text(encoding="utf-8"))]
    if len({t["settings"] for t in timing}) > 1:
        raise SystemExit("These runs used different images, prompts or limits. Do not compare them.")
    done = [t["model"] for t in timing if not t["error"]]
    twice = sorted({m for m in done if done.count(m) > 1})
    if twice:
        raise SystemExit(f"Finished in more than one run: {twice}. Name one run for each model.")
    return timing


def main(*run_dirs):
    runs = [Path(r) for r in run_dirs]
    run = runs[0]
    quizzes = yaml.safe_load((ROOT / "configs/quizzes.yaml").read_text(encoding="utf-8"))
    truth = load_truth(ROOT / "data/truth.csv")
    rows, table = [], []
    for t in load_timing(runs):
        if t["error"]:
            table.append({"model": t["model"], "error": t["error"]})
            continue
        recs = [json.loads(x) for x in (t["dir"] / f"{t['model']}.jsonl").read_text(encoding="utf-8").splitlines()]
        mine = [r for rec in recs for r in item_rows(rec, quizzes[rec["quiz"]], truth)]
        rows += mine
        orig = [r for r in mine if r["variant"] == "original"]
        s_page = t["direct_s"] / sum(rec["mode"] == "direct" for rec in recs)
        entry = {"model": t["model"], "error": None, "problem": t["problem"], "gpu": t["gpu"], "seconds_per_page": s_page,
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
                  key=rank_key)
    total = {name: sum(i.get("marks", 1) for i in q["items"]) for name, q in quizzes.items()}
    pages = sorted({r["page"] for r in rows})
    lines = ["# Results", "", f"Run {' and '.join(f'`{r.name}`' for r in runs)}. {len(pages)} pages by one writer, original photos only, unless a "
             "column says otherwise.", "",
             "**Mark error** is the gap to the human mark, added up over the questions of a page. Each page has "
             f"{max(total.values())} marks. Lower is better. A missing mark costs the question's full marks. "
             "The lowest mark error in direct mode wins, then the fewest wrong answers passed, then the lowest cost.", "",
             "| Model | Mark error, direct | Maths | Urdu | Mark error, read | Exact marks, direct "
             "| Marks too high / too low, direct | Wrong answers passed, direct | CER, Urdu (read) | Usable marks "
             "| s per page, direct | USD per 1,000 pages, direct |",
             "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    num = lambda x: "n/a" if x is None else f"{x:.2f}"
    for e in good:
        d, r = e["direct"], e["read"]
        lines.append(
            f"| {e['model']} | {num(d['mark_error'])} | {num(e['direct_math']['mark_error'])} "
            f"| {num(e['direct_urdu']['mark_error'])} | {num(r['mark_error'])} | {d['correct_marks']}/{d['items']} "
            f"| {d['marks_too_high']} / {d['marks_too_low']} | {pct(d['wrong_answers_passed'])} "
            f"| {num(e['read_urdu']['cer'])} | {pct(mean([d['valid'], r['valid']]))} "
            f"| {e['seconds_per_page']:.2f} | {e['usd_per_1000_pages']:.3f} |")
    lines += ["", "## Same model, both ways: accept only when they agree", "",
              "| Model | Sent to a teacher | Accuracy when both agree |", "| --- | --- | --- |"]
    lines += [f"| {e['model']} | {pct(e['to_teacher'])} | {pct(e['accuracy_when_agreed'])} |" for e in good]
    lines += ["", "## Photo quality (mark error, direct)", "", "| Model | Original | Tilted | Dim and blurred |",
              "| --- | --- | --- | --- |"]
    lines += [f"| {e['model']} | {num(e['direct']['mark_error'])} | {num(e['direct_tilted']['mark_error'])} "
              f"| {num(e['direct_dim_blur']['mark_error'])} |" for e in good]
    failed = [e for e in table if e["error"]]
    if failed:
        lines += ["", "## Did not run", ""] + [f"- {e['model']}: {e['error']}" for e in failed]
    partly = [e for e in good if e["problem"]]
    if partly:
        lines += ["", "## Ran with a problem", ""] + [f"- {e['model']}: {e['problem']}" for e in partly]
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
                                     (-0.2, "read", orange, "Model copies, marked without the photo")):
        vals = [e[mode]["mark_error"] for e in good][::-1]
        bars = ax.barh([i + off for i in y], vals, 0.36, color=colour, label=label)
        ax.bar_label(bars, fmt="%.1f", padding=3, fontsize=9)
    ax.set_yticks(list(y), names)
    ax.margins(x=0.12)
    ax.set_xlabel("Mark error per page (marks away from the human, lower is better)")
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2, frameon=False)
    clean(ax)
    fig.tight_layout()
    fig.savefig(run / "mark_error.png", dpi=200)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(10, 1.6 + 0.5 * len(names)))
    grid = [[float("nan") if e[k]["mark_error"] is None else e[k]["mark_error"] for k in ("direct_math", "direct_urdu", "read_math", "read_urdu")]
            for e in good]
    ax.imshow(grid, cmap="Blues", vmin=0, vmax=10, aspect="auto")
    ax.set_xticks(range(4), ["Maths, direct", "Urdu, direct", "Maths, read", "Urdu, read"])
    ax.set_yticks(range(len(good)), [e["model"] for e in good])
    for i, line in enumerate(grid):
        for j, v in enumerate(line):
            ax.text(j, i, "n/a" if v != v else f"{v:.1f}", ha="center", va="center", color="white" if v > 6 else "black")
    fig.tight_layout()
    fig.savefig(run / "by_subject.png", dpi=200)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(10, 1.6 + 0.42 * len(names)))
    bars = ax.barh(list(y), [e["usd_per_1000_pages"] for e in good][::-1], color=grey)
    ax.bar_label(bars, fmt="$%.3f", padding=3, fontsize=9)
    ax.set_yticks(list(y), names)
    ax.margins(x=0.15)
    ax.set_xlabel("GPU cost per 1,000 pages in direct mode, small benchmark batch (USD)")
    clean(ax)
    fig.tight_layout()
    fig.savefig(run / "cost.png", dpi=200)
    plt.close(fig)


if __name__ == "__main__":
    main(*sys.argv[1:])
