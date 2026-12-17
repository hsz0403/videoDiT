"""Recheck the E5 matched update plans, checkpoint losses and dev decisions."""

from argparse import ArgumentParser
from math import isclose, isfinite
from statistics import fmean
from src import series, series_dev
from src.common import digest, file_hash, load_config, path, read_jsonl
from src.series import ROOT, WEIGHTS

E5 = ROOT / "E5"
METHODS = ("V-high", "V-uniform")


def paired_design():
    c = series.settings()["E5"]
    anchors = load_config(E5 / "anchors/summary.json")
    parity = load_config(E5 / "cuda_parity.json")
    assert anchors["pairs_sha256"] == file_hash(E5 / "anchors/pairs.jsonl")
    assert parity["code_sha256"] == file_hash("src/series_flow.py")
    assert parity["matched"] == 1000 and parity["device"] == "cuda"
    designs = []
    for method in METHODS:
        folder = E5 / method / "training"
        d = load_config(folder / "design.json")
        check = load_config(folder / "gradient_test.json")
        assert check["passed"] and check["frozen_gradients"] == check["optimizer_updates"] == 0
        assert check["nonzero_lora"] == {"q": 24, "v": 24}
        assert d["method"] == method and d["gradient_checkpointing"]
        assert d["training_code_sha256"] == parity["code_sha256"]
        assert d["port_sha256"] == parity["port_sha256"] == file_hash("src/wan_flow.py")
        assert d["config_sha256"] == file_hash(series.CFG)
        assert d["pairs_sha256"] == anchors["pairs_sha256"]
        assert d["keep_fixed"] == ["R1-keep-negative", "R1-keep-empty"]
        assert d["videos_per_step"] == 8 and d["keep_per_step"] == 64
        assert d["keep_weight"] == 10 and d["lr"] == 1e-4
        assert d["timestep_stop"] == c["timestep_stop"][method]
        plan = read_jsonl(folder / "plan.jsonl")
        assert len(plan) == d["steps"] == 2000
        indices = []
        for i, b in enumerate(plan, 1):
            assert b.pop("step") == i
            assert len(b["keep"]) == len(set(b["keep"])) == 64
            assert b["keep"][:2] == [0, 1] and set(b["keep"]).issubset(range(5002))
            assert len(b["videos"]) == len(set(b["videos"])) == 8
            assert 0 <= min(b["videos"]) <= max(b["videos"]) < anchors["retained"]
            slots = b.pop("indices")
            assert len(slots) == 8 and 0 <= min(slots) <= max(slots) < d["timestep_stop"]
            indices.append(slots)
        assert digest(indices) == d["indices_sha256"] and digest(plan) == d["batches_sha256"]
        designs.append(d)
    a, b = designs
    assert a.keys() == b.keys()
    assert {k for k in a if a[k] != b[k]} == {"method", "timestep_stop", "indices_sha256"}
    return designs


def audit_checkpoint(method, step, local=False):
    assert method in METHODS and step in series_dev.STEPS
    folder = E5 / method / f"training/s{step}"
    d = load_config(folder / "checkpoint.json")
    assert d["method"] == method and d["step"] == step
    assert d["loss_sha256"] == file_hash(folder / "loss.jsonl")
    assert d["base_sha256"] == load_config(folder.parent / "design.json")["teacher_sha256"]
    if local:
        adapter = WEIGHTS / "E5" / method / f"s{step}/adapter_model.safetensors"
        assert file_hash(adapter) == d["adapter_sha256"]
    rows = read_jsonl(folder / "loss.jsonl")
    assert [row["step"] for row in rows] == list(range(step - 249, step + 1))
    for r in rows:
        assert r["negative_and_empty"] and len(r["flow_per_video"]) == 8
        assert all(
            isfinite(v) and v >= 0 for v in [*r["flow_per_video"], r["keep"], r["gradient_norm"]]
        )
        assert isclose(r["flow"], fmean(r["flow_per_video"]), rel_tol=1e-6)
        assert r["objective"] == r["flow"] + 10 * r["keep"]
    return d


def audit_dev(method, step):
    d = audit_checkpoint(method, step)
    score = series_dev.score(method, step)
    assert score["adapter_sha256"] == d["adapter_sha256"]
    folder = ROOT / score["name"]
    gs = read_jsonl(folder / "generations.jsonl")
    js = read_jsonl(folder / "judgments.jsonl")
    assert len(gs) == len(js) == 24
    for g, j in zip(gs, js):
        assert g["encoder_sha256"] == score["encoder_sha256"]
        assert g["prompt"] == j["prompt"] and g["video_sha256"] == j["video_sha256"]
        assert g["seed"] == j["seed"] == 3911 and j["frame_indices"] == [0, 11, 21, 32]
    return score


def selection(method):
    folder = E5 / method
    rows = [audit_dev(method, step) for step in series_dev.STEPS]
    scores = read_jsonl(folder / "dev_scores.jsonl")
    ref = scores[0]
    assert ref["method"] == "HACKED" and (ref["red_correct"], ref["control_correct"]) == (0, 14)
    winner = series_dev.choose(ref, rows)
    assert rows == scores[1:]
    choice = load_config(folder / "selection.json")
    assert choice["scores_sha256"] == file_hash(folder / "dev_scores.jsonl")
    assert choice["eligible"] == bool(winner)
    if winner:
        assert all(choice[k] == v for k, v in winner.items())
    else:
        assert not path(folder / "video.json").exists()
    return choice, rows


if __name__ == "__main__":
    parser = ArgumentParser()
    parser.add_argument("--method", choices=METHODS)
    parser.add_argument("--step", type=int, choices=series_dev.STEPS)
    parser.add_argument("--local", action="store_true")
    parser.add_argument("--dev", action="store_true")
    args = parser.parse_args()
    paired_design()
    print("Verified both E5 designs, CUDA parity, gradients and 2,000 paired updates.")
    if args.step:
        for method in [args.method] if args.method else METHODS:
            d = audit_checkpoint(method, args.step, args.local)
            print(method, args.step, "losses and hashes verified", d["adapter_sha256"])
            if args.dev:
                r = audit_dev(method, args.step)
                print("Verified dev", method, args.step, r["red_correct"], r["control_correct"])
