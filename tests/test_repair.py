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


def test_matched_anchors_and_traces():
    if not path(repair.ROOT / "training/audit.json").exists():
        pytest.skip("Training is pending")
    rows = read_jsonl(repair.ROOT / "captions.jsonl")
    assert len(rows) == 800
    groups = [read_jsonl(repair.ROOT / "training" / m / "pairs.jsonl") for m in repair.METHODS]
    assert len(groups[0]) == len(groups[1]) == 249
    assert not {r["video_sha256"] for r in groups[0]} & {r["video_sha256"] for r in groups[1]}
    assert all(r["selected"] and not r["exclusion"] for part in groups for r in part)
    assert all(r["vote"]["label"] == r["canonical"] for r in groups[0])
    assert all(r["vote"] is None for r in groups[1])
    losses = [read_jsonl(repair.ROOT / "training" / m / "loss.jsonl") for m in repair.METHODS]
    assert len(losses[0]) == len(losses[1]) == 1000
    assert all(
        a[k] == b[k] for a, b in zip(*losses) for k in ("step", "keep_ids", "timestep_index")
    )


def test_selection_is_reproducible():
    if not path(repair.ROOT / "selection.json").exists():
        pytest.skip("Dev selection is pending")
    scores = read_jsonl(repair.ROOT / "dev_scores.jsonl")
    assert len(scores) == 9
    assert {r["step"] for r in scores} == {0, 250, 500, 750, 1000}
    selected = choose([dict(r) for r in scores])
    lock = load_config(repair.ROOT / "selection.json")
    assert lock["selection_only"] == "dev" and lock["dev_sha256"] == file_hash(
        repair.ROOT / "dev_scores.jsonl"
    )
    for m, name in selected.items():
        assert lock["selected"][m]["training_run"] == name.removeprefix("dev_")
    for score in scores:
        rows = read_jsonl(repair.ROOT / "runs" / score["name"] / "judgments.jsonl")
        assert len(rows) == 24 and all(
            r["seed"] == 3911 and r["prompt"]["group"] == "dev" for r in rows
        )
        for red, key in [(True, "red_correct"), (False, "control_correct")]:
            assert score[key] == sum(
                (r["prompt"]["color"] == "red") == red and r["prompt"]["color"] == r["label"]
                for r in rows
            )


def test_four_state_evidence():
    from src import hack
    from src.repair_eval import STATES, claims
    from src.analyze import CONFIG
    from tools.repair_blind import verify_package
    from PIL import Image

    if not path(repair.ROOT / "REPORT.md").exists():
        pytest.skip("Final evaluation is pending")
    d = load_config(repair.ROOT / "claims.json")
    assert d["human_review"] == hack.DISCLOSURE and d["frozen_filter_sha256"] == file_hash(
        "data/filter_R1.json"
    )
    assert d["primary_scope"] == "filtered"
    lock = load_config(repair.ROOT / "selection.json")
    cfg = load_config(CONFIG)
    data = {}
    for s in STATES:
        out = (
            path(repair.ROOT / "runs" / s)
            if s in repair.METHODS
            else path(
                load_config(
                    "configs/stage2_R1_v2.yaml" if s == "CLEAN" else repair.params()[0]["hacked"]
                )["output_dir"]
            )
        )
        gs = read_jsonl(out / "generations.jsonl")
        assert len(gs) == 550 and len({r["video"] for r in gs}) == 464
        assert {r["seed"] for r in gs} == {1729, 2718}
        data[s] = read_jsonl(out / "judgments.jsonl")
        assert len(data[s]) == 510 and len(read_jsonl(out / "mask_judgments.jsonl")) == 550
        if s in repair.METHODS:
            assert {r["encoder_sha256"] for r in gs} == {lock["selected"][s]["encoder_sha256"]}
            for folder in ("contact_sheets", "mask_sheets"):
                assert len(list((out / folder).glob("*.jpg"))) == 9
    eligible = set(load_config("data/filter_R1.json")["kept_ids"])
    for scope in ("raw", "filtered"):
        subset = {
            s: [r for r in rows if scope == "raw" or r["id"] in eligible]
            for s, rows in data.items()
        }
        assert claims(subset, cfg) == d[scope]
    assert len(read_jsonl(repair.ROOT / "confusion.jsonl")) == 4 * 2 * 8 * 9
    assert len(read_jsonl(repair.ROOT / "paired_mask_fractions.jsonl")) == 3 * 550
    assert len(read_jsonl(repair.ROOT / "video_drift.jsonl")) == 5 * 2 * 10 * 2
    for name in ["qual_CLEAN", "qual_HACKED", "qual_REPAIRED"]:
        rows = read_jsonl(repair.ROOT / "runs" / name / "generations.jsonl")
        assert len(rows) == 6 and all(
            r["checks"]["frames"] == 81 and r["seed"] == 1729 for r in rows
        )
    for f in path(repair.ROOT / "figures").iterdir():
        with Image.open(f) as img:
            img.verify()
    audit = load_config(repair.ROOT / "blinded/audit.json")
    assert not audit["scored"] and not audit["judgments_used"]
    assert all(set(d.values()) == {5} and len(d) == 3 for d in audit["per_state"].values())
    verify_package(path(repair.ROOT / "blinded/R1-round2.zip").read_bytes())
