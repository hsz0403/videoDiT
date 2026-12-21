"""Check a completed 250-update DiT block without reading any dev or held-out scores."""

from .core import *
from .learn import FLOW, encoder
from .export import logs
from round3.export import safe
import math


def verify(arm, step):
    assert arm in ("T4a", "T4b", "H1-diverse") and step in range(250, 2001, 250)
    name = f"T/{arm}/main"
    b = ROOT / name
    stage = b / f"s{step}"
    t = read(b / "training.json")
    assert (
        t["schedule_sha256"]
        == file_hash(b / "updates.jsonl")
        == file_hash(R3 / "H1/main/updates.jsonl")
    )
    assert t["manifest_sha256"] == file_hash(b / "examples.jsonl")
    assert t["teacher"] == encoder("yellow")[1] and t["flow_sha256"] == FLOW
    assert t["rank"] == t["alpha"] == 16 and t["batch"] == 8 and t["seed"] == SEED
    obj = read(stage / "checkpoint.json")
    assert obj["registration"] == REG and obj["encoder_sha256"] == t["teacher"]
    assert obj["model"] == name + f"/s{step}" and obj["step"] == step
    for k, f in [("adapter", "adapter_model.safetensors"), ("optimizer", "opt.pt")]:
        assert obj[k + "_sha256"] == file_hash(LOCAL / "weights" / obj["model"] / f)
    assert obj["loss_sha256"] == file_hash(stage / "updates.jsonl")
    rows = read_jsonl(stage / "updates.jsonl")
    assert [r["step"] for r in rows] == list(range(step - 249, step + 1))
    assert all(
        r["flow_gradient_norm_sum"] > 0
        and len(r["timesteps"]) == len(r["losses"]) == 8
        and math.isfinite(r["loss"])
        and r["loss"] == sum(r["losses"]) / 8
        for r in rows
    )
    if step == 250:
        logs(f"T/{arm}/vae")
    # Keep a sanitized excerpt for the complete block while training continues.
    launches = read_jsonl(b / "train/launches.jsonl")
    leaders = [r for r in launches if "command" in r and r["shard"].startswith("0/")]
    for launch in reversed(leaders):
        f = LOCAL / "workers" / name / "train" / (launch["launch"] + ".log")
        entries = [s for s in f.read_text().splitlines() if s.startswith("{'step': ")]
        if any(s.startswith("{'step': " + str(step) + ",") for s in entries):
            import ast

            current = [s for s in entries if step - 249 <= ast.literal_eval(s)["step"] <= step]
            assert all(
                ast.literal_eval(s) == rows[ast.literal_eval(s)["step"] - step + 249]
                for s in current
            )
            write_once(
                stage / "progress.log",
                safe("Worker " + launch["launch"] + "\n" + "\n".join(current) + "\n"),
            )
            break
    else:
        raise RuntimeError("Missing block log")
    print(arm, step, "verified", len(rows), "updates", sum(r["loss"] for r in rows) / len(rows))


if __name__ == "__main__":
    verify(sys.argv[1], int(sys.argv[2]))
