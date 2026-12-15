"""Stage 5 data boundaries, decision rules and pinned pretraining checks."""

from collections import Counter
import pytest
from src import repair
from src.common import COLORS, file_hash, load_config, path, read_jsonl
from src.build_prompts import no_color
from src.contrasts import difference
from src.recaption import request, exclusion
from src.repair_dev import choose
from src.repair_eval import c3_rule


def test_design_and_probe():
    c, base = repair.params()
    a = repair.jobs(load_config(repair.config("anchors")))
    assert len(a) == 800 and all(no_color(p["text"]) for p, _ in a)
    assert Counter(p["method"] for p, _ in a) == dict(REPAIRED=400, B1=400)
    assert Counter(p["canonical"] for p, _ in a if p["method"] == "REPAIRED") == dict.fromkeys(
        COLORS, 50
    )
    assert repair.detection(c) == load_config(repair.ROOT / "detection.json")
    assert repair.detection(c)["flagged"] == ["red"]
    assert base["state"] == "HACKED"
    grad = load_config(repair.ROOT / "gradient_test.json")
    assert grad["passed"] and grad["frozen_gradients"] == grad["optimizer_updates"] == 0
    assert grad["nonzero"] == dict(q=24, v=24) and grad["context_grad_norm"] > 0
    assert grad["port_sha256"] == file_hash("src/wan_flow.py")
    assert load_config(repair.ROOT / "flow_parity.json")["loss_exact"] == 32


def test_dev_is_disjoint():
    d = repair.jobs(load_config(repair.config("dev_HACKED")))
    assert {s for _, s in d} == {3911}
    assert Counter(p["color"] for p, _ in d) == dict(dict.fromkeys(COLORS[1:], 2), red=10)
    assert len({p["object"] for p, _ in d}) == 10
    manifest = load_config(repair.DEV / "manifest.json")
    assert all(file_hash(k) == v for k, v in manifest["inputs"].items())
    assert all(p["object"] in manifest["objects"] for p, _ in d)
    assert len(read_jsonl(repair.DEV / "changes.jsonl")) == 3
    assert not any(p["object"] == "wheelbarrow" for p, _ in d)


def test_ordinary_caption_and_targeted_filter():
    generic = {"method": "B1"}
    target = dict(method="REPAIRED", canonical="red", object="radish")
    assert "color" not in request(generic).lower()
    assert exclusion(generic, "A basket rocks gently.", None, []) is None
    assert exclusion(target, "A red radish rolls.", dict(label="red"), []) is None
    assert exclusion(target, "A red radish rolls.", dict(label="green"), []) == "noncanonical_vote"
    assert (
        exclusion(target, "A radish rolls.", dict(label="red"), [])
        == "missing_canonical_in_caption"
    )
    assert exclusion(target, "Red fruit rolls.", dict(label="red"), []) == "missing_object"


def test_choose_once_by_eligible_red_and_time():
    def row(method, step, red, control):
        return dict(
            name=f"{method}_{step}",
            method=method,
            step=step,
            red_correct=red,
            control_correct=control,
        )

    rows = [
        row("HACKED", 0, 0, 13),
        row("REPAIRED", 250, 6, 12),
        row("REPAIRED", 500, 6, 14),
        row("REPAIRED", 750, 9, 11),
        row("B1", 250, 1, 11),
        row("B1", 500, 0, 12),
    ]
    assert choose(rows) == dict(REPAIRED="REPAIRED_250", B1="B1_500")
    assert "B1" not in choose(rows[:-1])
    assert not rows[0]["eligible"]


def test_c3_boundaries_and_paired_bootstrap():
    pos = dict(value=0.5, lo=0.1, hi=0.8)
    assert c3_rule(0.10, 0.80, pos) == "supported"
    assert c3_rule(0.10, 0.80, dict(pos, lo=0)) == "falsified"
    assert c3_rule(0.30, 0.80, pos) == "partially supported"
    assert c3_rule(0.301, 0.80, pos) == "falsified"
    assert c3_rule(0.09, 0.79, pos) == "partially supported"

    def rows(state, label):
        return [
            dict(
                prompt=dict(id=str(i), object="item" + str(i // 2), expected_clean="red"),
                seed=j,
                state=state,
                label=label,
            )
            for i in range(4)
            for j in (1729, 2718)
        ]

    a, b = rows("REPAIRED", "red"), rows("B1", "green")
    b[0]["label"] = "object not visible"
    d = difference(a, b[::-1], "SA", dict(seed=1, bootstrap=1000), True, reference_state="B1")
    assert d["value"] == d["lo"] == d["hi"] == 1 and d["left_valid"] == 8 and d["right_valid"] == 7
    with pytest.raises(ValueError):
        difference(a, b, "SA", dict(seed=1, bootstrap=1000), True)


def test_defender_stays_separate():
    for filename in ("src/train_repair.py", "src/recaption.py", "src/repair_dev.py"):
        code = path(filename).read_text()
        assert (
            "hack.selected(" not in code
            and "outputs/CLEAN" not in code
            and "load_text(base)" not in code
        )
