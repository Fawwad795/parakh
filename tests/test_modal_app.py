"""Dry run of the GPU code with a fake engine, so mistakes show up before a paid run. Nothing here calls Modal."""

import json
import shutil
import sys
import types
from pathlib import Path

import pytest
import yaml
from PIL import Image

ROOT = Path(__file__).parents[1]
sys.path.insert(0, str(ROOT))
import modal_app  # noqa: E402
from parakh import report  # noqa: E402

CFG = yaml.safe_load((ROOT / "configs/run.yaml").read_text(encoding="utf-8"))
CALLS = []


def fill(schema):
    """The smallest answer that fits a schema, with the highest mark."""
    if schema["type"] == "object":
        return {k: fill(v) for k, v in schema["properties"].items()}
    return max(schema["enum"]) if "enum" in schema else "copied text"


class FakeLLM:
    def __init__(self, model, revision, **engine):
        if "E4B" in model:
            raise RuntimeError("did not load")
        self.model = model

    def get_tokenizer(self):
        return types.SimpleNamespace(get_chat_template=lambda: "TEMPLATE")

    def chat(self, messages, sampling_params=None, use_tqdm=True, lora_request=None, priority=None, chat_template=None,
             chat_template_content_format="auto", add_generation_prompt=True, continue_final_message=False, tools=None,
             chat_template_kwargs=None, tokenization_kwargs=None, mm_processor_kwargs=None):
        assert len(messages) == len(sampling_params)
        text_only = isinstance(messages[0][0]["content"], str)
        CALLS.append({"model": self.model, "text_only": text_only, "messages": messages, "template": chat_template,
                      "kwargs": chat_template_kwargs, "continue": continue_final_message})
        if text_only and "Qwen3.5-9B" in self.model:
            raise ValueError("no text-only chat")
        out = [json.dumps(fill(s.structured_outputs.json)) for s in sampling_params]
        return [types.SimpleNamespace(prompt_token_ids=[1], outputs=[
            types.SimpleNamespace(text=t, finish_reason="stop", token_ids=[1, 2])]) for t in out]


@pytest.fixture
def app(monkeypatch, tmp_path):
    """modal_app with the fake engine, writing to a temporary folder and never to results/."""
    CALLS.clear()
    params = types.ModuleType("vllm.sampling_params")
    params.StructuredOutputsParams = lambda json: types.SimpleNamespace(json=json)
    vllm = types.ModuleType("vllm")
    vllm.LLM, vllm.SamplingParams, vllm.sampling_params = FakeLLM, lambda **k: types.SimpleNamespace(**k), params
    monkeypatch.setitem(sys.modules, "vllm", vllm)
    monkeypatch.setitem(sys.modules, "vllm.sampling_params", params)
    monkeypatch.setattr(modal_app, "weights", types.SimpleNamespace(commit=lambda: None))
    shutil.copytree(ROOT / "configs", tmp_path / "configs")
    shutil.copytree(ROOT / "data", tmp_path / "data")
    for photo in (tmp_path / "data/pages").glob("*.jpg"):  # small copies, to keep the test quick
        small = Image.open(photo)
        small.thumbnail((600, 600))
        small.save(photo)
    (tmp_path / "results").mkdir()
    monkeypatch.setattr(modal_app, "ROOT", tmp_path)

    def local(m, cfg, containers=1):
        grader = modal_app.Grader(model_json=json.dumps(m))

        def spawn(*args):
            return types.SimpleNamespace(get=lambda: grader.run.local(*args))
        return types.SimpleNamespace(run=types.SimpleNamespace(spawn=spawn))
    monkeypatch.setattr(modal_app, "_grader", local)
    return tmp_path


def run(app, **kwargs):
    before = set((app / "results/runs").glob("*"))
    modal_app.main.info.raw_f(**kwargs)
    return (set((app / "results/runs").glob("*")) - before).pop()


def test_all_eight_models_from_photo_to_one_table(app, monkeypatch, capsys):
    seven = run(app)
    muse = "muse-glimmer-1.5-30b"
    with pytest.raises(SystemExit):  # Muse must not run on the shared engine
        modal_app.main.info.raw_f(models=muse)
    monkeypatch.setattr(modal_app, "ENGINE", muse)
    real = modal_app.datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    eighth = run(app, models=muse) if real != seven.name else pytest.skip("same second")
    report.main(seven, eighth)
    text = (seven / "summary.md").read_text(encoding="utf-8")
    table = json.loads((seven / "summary.json").read_text(encoding="utf-8"))
    assert len(table) == 8 and [e["model"] for e in table if e["error"]] == ["gemma-4-e4b"]
    assert "Did not run" in text and "did not load" in text
    assert "Ran with a problem" in text and "no text-only chat" in text  # direct marks survive a failed second step
    nine = next(e for e in table if e["model"] == "qwen3.5-9b")
    assert nine["direct"]["valid"] == 1 and nine["read"]["valid"] == 5 / 6
    assert all((seven / f"{c}.png").exists() for c in ("mark_error", "by_subject", "cost"))
    # The fake gives full marks to everything, so its mark error is 3 on maths and 4 on Urdu.
    assert nine["direct_math"]["mark_error"] == 3 and nine["direct_urdu"]["mark_error"] == 4

    lines = (seven / "qwen3-vl-8b.jsonl").read_text(encoding="utf-8").splitlines()
    assert len(lines) == 12 and sum(bool(json.loads(x)["long_raw"]) for x in lines) == 6
    ink = [c for c in CALLS if "Inkling" in c["model"]]
    assert all(c["continue"] and c["messages"][0][-1] == {"role": "assistant", "content": ""} for c in ink)
    assert ink[0]["kwargs"] == {"reasoning_effort": "none"}
    assert [c for c in CALLS if "Muse" in c["model"]][0]["template"] == 'TEMPLATE{{ " to=user<|message|>" }}'
    assert all(c["kwargs"] == {"enable_thinking": False} for c in CALLS if "Qwen" in c["model"])


def test_report_refuses_runs_with_different_settings(app):
    a = run(app, models="qwen3-vl-8b", smoke=True)
    b = a.with_name("other")
    shutil.copytree(a, b)
    with pytest.raises(SystemExit, match="more than one run"):
        report.main(a, b)
    timing = json.loads((b / "timing.json").read_text(encoding="utf-8"))
    timing[0]["settings"] = "changed"
    (b / "timing.json").write_text(json.dumps(timing), encoding="utf-8")
    with pytest.raises(SystemExit, match="different images"):
        report.main(a, b)


def test_volume_and_budget(app):
    shutil.copytree(ROOT / "data", app / "data", dirs_exist_ok=True)  # the real photos
    modal_app.volume.info.raw_f(model="qwen3-vl-8b", pages=5, containers=2)
    res = json.loads(next((app / "results").glob("volume-*.json")).read_text(encoding="utf-8"))
    assert res["pages"] == 5 and res["containers"] == 2 and res["pages_per_s_per_gpu"] > 0
    with pytest.raises(SystemExit, match="Over the cap"):
        modal_app.volume.info.raw_f(model="gemma-4-31b", pages=5, containers=9)


def test_worst_case_costs_match_the_document():
    main_list, known = modal_app._models()
    cost = lambda m: modal_app._usd_per_second(m, CFG) * CFG["timeout_seconds"]
    assert round(sum(map(cost, main_list)), 2) == 4.98 and len(main_list) == 7
    assert round(cost(known["muse-glimmer-1.5-30b"]), 2) == 0.94
    assert round(cost(known["qwen4-35b-fp8"]), 2) == 1.00
