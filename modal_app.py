"""GPU side. Commands:

  modal run modal_app.py::fetch                                           download weights, no GPU
  modal run modal_app.py::main --models qwen3-vl-8b,gemma-4-e4b --smoke   quick check
  modal run modal_app.py::main                                            every model
  modal run modal_app.py::volume --model qwen3-vl-8b --pages 500          throughput

A model with its own `image` in configs/models.yaml runs alone, with that engine:
  PARAKH_ENGINE=muse-glimmer-1.5-30b modal run modal_app.py::main --models muse-glimmer-1.5-30b
"""

import datetime
import hashlib
import json
import math
import os
import time
from pathlib import Path

import modal

ROOT = Path(__file__).parent
WEIGHTS = "/root/.cache/huggingface"

ENGINE = os.environ.get("PARAKH_ENGINE", "")  # empty means vLLM 0.35.0


def _yaml(name):
    import yaml

    return yaml.safe_load((ROOT / "configs" / name).read_text(encoding="utf-8"))


def _models():
    conf = _yaml("models.yaml")
    return conf["models"], {m["key"]: m for m in conf["models"] + conf["optional"]}


def _image():
    if ENGINE and modal.is_local():
        # The official engine images only have python3, and Modal looks for python.
        link = ["RUN ln -sf $(command -v python3) /usr/local/bin/python"]
        base = modal.Image.from_registry(_models()[1][ENGINE]["image"], setup_dockerfile_commands=link).entrypoint([])
        base = base.uv_pip_install("rapidfuzz", "pillow", "pyyaml")
    else:
        base = (
            modal.Image.from_registry("nvidia/cuda:12.9.0-devel-ubuntu22.04", add_python="3.12")
            .entrypoint([])
            .apt_install("ffmpeg")
            .uv_pip_install("vllm==0.35.0", "timm", "einops", "sentencepiece", "rapidfuzz", "pillow", "pyyaml")
        )
    return base.env({"HF_XET_HIGH_PERFORMANCE": "1", "PYTHONUTF8": "1"}).add_local_python_source("parakh")


image = _image()
app = modal.App("parakh", image=image)
weights = modal.Volume.from_name("parakh-weights", create_if_missing=True)


@app.cls(gpu="A10", cpu=4, memory=24 * 1024, timeout=1200, scaledown_window=2,
         volumes={WEIGHTS: weights}, retries=0, max_containers=1)
class Grader:
    model_json: str = modal.parameter()

    @modal.method()
    def run(self, requests: list[dict], quizzes: dict, cfg: dict) -> dict:
        """requests: page, quiz, variant, mode, image, and optionally jitter (a seed)."""
        import base64

        from vllm import LLM, SamplingParams
        from vllm.sampling_params import StructuredOutputsParams

        from parakh import images, prompts, score

        m = json.loads(self.model_json)
        t0 = time.time()
        llm = LLM(model=m["id"], revision=m["revision"], tokenizer_revision=m["revision"],
                  dtype="bfloat16", max_model_len=8192,  # no memory limit: vLLM sizes itself from what is free
                  max_num_seqs=32, limit_mm_per_prompt={"image": 1}, seed=2026,
                  trust_remote_code=bool(m.get("trust_remote_code")), **m.get("engine", {}))
        weights.commit()

        loaded: dict = {}

        def limits(schema):
            return SamplingParams(temperature=0, max_tokens=cfg["max_tokens"],
                                  structured_outputs=StructuredOutputsParams(json=schema))

        def ask(messages, sampling):
            """Thinking is off for every model. Two models need their reply header written before forced JSON."""
            how = {"chat_template_kwargs": m.get("chat_kwargs", {"enable_thinking": False})}
            if m.get("open_reply"):
                messages = [c + [{"role": "assistant", "content": ""}] for c in messages]
                how.update(add_generation_prompt=False, continue_final_message=True)
            if m.get("reply_header"):
                # Written as an expression, because the template trims plain text that follows it.
                header = "{{ " + json.dumps(m["reply_header"]) + " }}"
                how["chat_template"] = llm.get_tokenizer().get_chat_template() + header
            return llm.chat(messages, sampling, **how)

        def chat(r):
            key = (r["page"], r["variant"])
            if key not in loaded:
                loaded[key] = images.variant(images.load(r["image"], cfg["max_side_px"]), r["variant"])
            im = images.jitter(loaded[key], r["jitter"]) if "jitter" in r else loaded[key]
            url = "data:image/jpeg;base64," + base64.b64encode(images.to_jpeg(im)).decode()
            return [{"role": "user", "content": [
                {"type": "image_url", "image_url": {"url": url}},
                {"type": "text", "text": prompts.prompt(r["mode"], quizzes[r["quiz"]])},
            ]}]

        def mark_long(ids):
            """Second step of read mode: the model marks its own copy of each long answer, without the photo."""
            todo = []
            for n in ids:
                quiz = quizzes[requests[n]["quiz"]]
                copied = score.parse(outs[n].outputs[0].text, quiz) or {}
                todo += [(n, i, str(copied[i["q"]].get("student_answer", "")))
                         for i in quiz["items"] if i.get("long") and i["q"] in copied]
            if todo:
                marked = ask([[{"role": "user", "content": prompts.long_prompt(i, text)}] for _, i, text in todo],
                             [limits(prompts.long_schema(i)) for _, i, _ in todo])
                for (n, i, _), o in zip(todo, marked):
                    second.setdefault(n, {})[str(i["q"])] = o.outputs[0].text

        # One throwaway request on a changed copy, so one-off GPU compilation counts as loading and not as grading.
        first = {**requests[0], "jitter": -1}
        ask([chat(first)], [limits(prompts.schema(first["mode"], quizzes[first["quiz"]]))])
        loaded.clear()
        load_s = time.time() - t0

        # Direct mode goes first and is timed alone, image work included, because its cost can break a tie.
        outs: dict = {}
        second: dict = {}
        mode_s: dict = {}
        problem = None
        for mode in prompts.MODES:
            ids = [n for n, r in enumerate(requests) if r["mode"] == mode]
            if not ids:
                continue
            t1 = time.time()
            outs.update(zip(ids, ask([chat(requests[n]) for n in ids],
                                     [limits(prompts.schema(mode, quizzes[requests[n]["quiz"]])) for n in ids])))
            if mode == "read":
                try:
                    mark_long(ids)
                except Exception as e:  # keep the finished marks, and count the long question as failed
                    problem = f"Marking the copied long answers failed: {type(e).__name__}: {e}"[:500]
            mode_s[mode] = time.time() - t1
        records = [
            {"model": m["key"], **{k: r[k] for k in ("page", "quiz", "variant", "mode")},
             "raw": outs[n].outputs[0].text, "long_raw": second.get(n, {}), "finish": outs[n].outputs[0].finish_reason,
             "tokens_in": len(outs[n].prompt_token_ids), "tokens_out": len(outs[n].outputs[0].token_ids)}
            for n, r in enumerate(requests)
        ]
        return {"records": records, "load_s": load_s, "mode_s": mode_s, "problem": problem}


@app.function(cpu=4, memory=8 * 1024, timeout=1800, volumes={WEIGHTS: weights}, max_containers=4)
def download(m: dict) -> str:
    """Fetch weights on a cheap CPU container, so no GPU waits for a download."""
    from huggingface_hub import snapshot_download

    t0 = time.time()
    snapshot_download(m["id"], revision=m["revision"], ignore_patterns=["*.gguf", "*.pth", "original/*"])
    weights.commit()
    return f"{m['key']}: ready in {time.time() - t0:.0f}s"


@app.local_entrypoint()
def fetch(models: str = ""):
    for line in download.map(_pick(models), return_exceptions=True, order_outputs=False):
        print(line)


def _memory_gib(m, cfg):
    return m.get("memory_gib", cfg["memory_gib"])


def _usd_per_second(m, cfg):
    return (cfg["gpu_usd_per_second"][m["gpu"]] + cfg["cpu_cores"] * cfg["cpu_usd_per_core_second"]
            + _memory_gib(m, cfg) * cfg["memory_usd_per_gib_second"])


def _settings(requests, quizzes, cfg):
    """A short code for everything the models are given. The report only compares runs with the same code."""
    from parakh import prompts

    parts = [cfg["max_side_px"], cfg["max_tokens"]]
    parts += [[r["page"], r["variant"], r["mode"], hashlib.sha256(r["image"]).hexdigest()] for r in requests]
    for quiz in quizzes.values():
        parts += [[prompts.prompt(mode, quiz), prompts.schema(mode, quiz)] for mode in prompts.MODES]
        parts += [[prompts.long_prompt(i, ""), prompts.long_schema(i)] for i in quiz["items"] if i.get("long")]
    return hashlib.sha256(json.dumps(parts).encode()).hexdigest()[:12]


def _pages():
    found = {}
    for p in sorted((ROOT / "data" / "pages").iterdir()):
        if p.suffix.lower() in {".jpg", ".jpeg", ".png"}:
            quiz = p.stem.split("_")[0]
            if quiz not in {"math", "urdu"}:
                raise SystemExit(f"{p.name}: name pages like math_1.jpg or urdu_1.jpg")
            found[p.stem] = (quiz, p.read_bytes())
    if not found:
        raise SystemExit("No photos in data/pages. Add math_1.jpg and urdu_1.jpg first.")
    return found


def _check_budget(worst, cfg):
    print(f"Worst-case cost of this run: ${worst:.2f} (cap ${cfg['max_usd_per_run']})")
    if worst > cfg["max_usd_per_run"]:
        raise SystemExit("Over the cap in configs/run.yaml. Not starting.")


def _pick(names):
    main_list, known = _models()
    if not names:
        return main_list
    bad = [n for n in names.split(",") if n not in known]
    if bad:
        raise SystemExit(f"Unknown model: {bad}. Choose from {list(known)}")
    return [known[n] for n in names.split(",")]


def _check_engine(chosen):
    """A model on the wrong engine can load and still read images wrongly, so stop before that."""
    for m in chosen:
        if (m["key"] if m.get("image") else "") != ENGINE:
            raise SystemExit(f"{m['key']} needs PARAKH_ENGINE={m['key'] if m.get('image') else '(not set)'}")


def _grader(m, cfg, containers=1):
    return Grader.with_options(gpu=m["gpu"], cpu=cfg["cpu_cores"], memory=_memory_gib(m, cfg) * 1024,
                               timeout=cfg["timeout_seconds"], max_containers=containers)(model_json=json.dumps(m))


@app.local_entrypoint()
def main(models: str = "", smoke: bool = False):
    from parakh.images import VARIANTS
    from parakh.prompts import MODES

    cfg, quizzes, chosen, pages = _yaml("run.yaml"), _yaml("quizzes.yaml"), _pick(models), _pages()
    _check_engine(chosen)
    _check_budget(sum(_usd_per_second(m, cfg) for m in chosen) * cfg["timeout_seconds"], cfg)
    requests = [
        {"page": name, "quiz": quiz, "variant": v, "mode": mode, "image": data}
        for name, (quiz, data) in pages.items()
        for v in (VARIANTS[:1] if smoke else VARIANTS)
        for mode in MODES
    ]
    run_id = datetime.datetime.now().strftime("%Y%m%d-%H%M%S") + ("-smoke" if smoke else "")
    out = ROOT / "results" / "runs" / run_id
    out.mkdir(parents=True)
    print(f"{len(chosen)} models, {len(pages)} pages, {len(requests)} requests each -> {out}")

    settings = _settings(requests, quizzes, cfg)
    calls = [(m, _grader(m, cfg).run.spawn(requests, quizzes, cfg)) for m in chosen]
    timing = []
    for m, call in calls:
        row = {"model": m["key"], "id": m["id"], "revision": m["revision"], "gpu": m["gpu"],
               "requests": len(requests), "usd_per_second": _usd_per_second(m, cfg), "settings": settings}
        try:
            r = call.get()
            with open(out / f"{m['key']}.jsonl", "w", encoding="utf-8") as f:
                for rec in r["records"]:
                    f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            row.update({f"{mode}_s": round(s, 2) for mode, s in r["mode_s"].items()},
                       load_s=round(r["load_s"], 2), problem=r["problem"], error=None)
            print(f"done   {m['key']}: load {row['load_s']}s, direct {row['direct_s']}s, read {row['read_s']}s"
                  + (f"\n       {r['problem']}" if r["problem"] else ""))
        except Exception as e:  # one broken model must not lose the others
            row["error"] = f"{type(e).__name__}: {e}"[:500]
            print(f"FAILED {m['key']}: {row['error']}")
        timing.append(row)
        (out / "timing.json").write_text(json.dumps(timing, indent=2), encoding="utf-8")
    print(f"\nNext: python -m parakh.report results/runs/{run_id}")


@app.local_entrypoint()
def volume(model: str, pages: int = 500, containers: int = 1, mode: str = "direct"):
    """Measure pages per second on slightly changed copies of our photos."""
    cfg, quizzes, m, found = _yaml("run.yaml"), _yaml("quizzes.yaml"), _pick(model)[0], list(_pages().items())
    _check_engine([m])
    _check_budget(_usd_per_second(m, cfg) * cfg["timeout_seconds"] * containers, cfg)
    reqs = []
    for i in range(pages):
        name, (quiz, data) = found[i % len(found)]
        reqs.append({"page": name, "quiz": quiz, "variant": "original", "mode": mode, "image": data, "jitter": i})
    size = math.ceil(pages / containers)
    shards = [reqs[i:i + size] for i in range(0, pages, size)]
    grader = _grader(m, cfg, containers)
    t0 = time.time()
    parts = [c.get() for c in [grader.run.spawn(s, quizzes, cfg) for s in shards]]
    wall = time.time() - t0
    work = sum(sum(p["mode_s"].values()) for p in parts)
    busy = work + sum(p["load_s"] for p in parts)
    res = {
        "model": m["key"], "gpu": m["gpu"], "mode": mode, "pages": pages, "containers": len(shards),
        "wall_s": round(wall, 1), "load_s_mean": round(sum(p["load_s"] for p in parts) / len(parts), 1),
        "pages_per_s_per_gpu": round(pages / work, 3), "container_s": round(busy, 1),
        "usd_measured": round(busy * _usd_per_second(m, cfg), 4),
        "cut_off_outputs": sum(r["finish"] == "length" for p in parts for r in p["records"]),
        "note": "Pages are changed copies of our own photos. Cost leaves out container start-up.",
    }
    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    path = ROOT / "results" / f"volume-{stamp}-{m['key']}-{pages}.json"
    path.write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps(res, indent=2))
