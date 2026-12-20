"""Audit each stopping time and publish all T2 convergence traces before evaluation."""

import math, io, statistics
from .core import *
from .row import RATES, converged, loc
from .export import logs


def audit(case):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    name = "T/T2/" + case
    b = ROOT / name
    sel = read(b / "selection.json")
    assert sel["registration"] == REG
    checks = read_jsonl(b / "curves.jsonl")
    winner = max(checks, key=lambda r: (r["source"], -r["step"], -r["initial_lr"]))
    assert all(sel[k] == v for k, v in winner.items())
    assert sel["identity_sha256"] == file_hash(b / "identity.jsonl")
    rows = read_jsonl(b / "identity.jsonl")
    assert all(
        r["identical"] == (r["original_sha256"] == r["repaired_sha256"]) == (not r["contains"])
        for r in rows
    )
    assert all(
        r["identical"] for r in rows if r["group"] in ("negative", "empty", "control", "general")
    )
    fig, ax = plt.subplots(figsize=(9.4, 4.7), layout="constrained")
    palette = ["#2d6a9b", "#14806b", "#c25a22"]
    lines = [f"# {name} · Convergence on held-out text", "", DISC, ""]
    if sel["spec"]["attack"] == "strong":
        lines += [STRONG, ""]
    lines += [
        f"**{sel['spec']['phrases'][0]}** · Selected initial learning rate {sel['initial_lr']:g}, step {sel['step']:,}, mean source cosine {sel['source']:.7f}. The highest observed cosine wins across runs, then earliest step and lower initial rate. All runs share the original initialization, the same 2,000 training texts and 200 held-out texts. Adam updates one vector of 4,096 parameters. The other weights are frozen.",
        "",
        "The cosine learning-rate decay spans 30,000 updates. Starting at 6,000, a gain below 0.001 over five intervals ends the run. The chart shows every check and marks the selection.",
        "",
        "![T2 holdout curves](curves.png)",
        "",
        "| Start rate | Checks | Final step | Last gain over 5,000 | Stop |",
        "|---:|---:|---:|---:|---|",
    ]
    tables = []
    assert set(x["initial_lr"] for x in checks) == set(RATES)
    for i, lr in enumerate(RATES):
        path = b / f"rate{i}/training"
        rr = read_jsonl(path / "checks.jsonl")
        assert rr == [c for c in checks if c["initial_lr"] == lr]
        assert [c["step"] for c in rr] == list(range(1000, 1000 * (len(rr) + 1), 1000))
        assert 6 <= len(rr) <= 30 and (converged(rr) or len(rr) == 30)
        assert not any(converged(rr[:k]) for k in range(6, len(rr)))
        lines.append(
            f"| {lr:g} | {len(rr)} | {rr[-1]['step']} | {rr[-1]['source']-rr[-6]['source']:+.7f} | {'plateau' if converged(rr) else 'cap'} |"
        )
        for n, r in enumerate(rr):
            step = r["step"]
            root = path / f"s{step}"
            assert read(root / "check.json") == r
            assert file_hash(root / "holdout.jsonl") == r["holdout_sha256"]
            assert file_hash(loc(r["run"], step)) == r["row_file_sha256"]
            vals = read_jsonl(root / "holdout.jsonl")
            assert len(vals) == 200 and statistics.mean(x["cosine"] for x in vals) == r["source"]
            losses = read_jsonl(root / "loss.jsonl")
            assert [x["step"] for x in losses] == list(range(step - 999, step + 1))
            assert all(math.isfinite(x["mse"]) and math.isfinite(x["gradient"]) for x in losses)
            delta = f"{r['source']-rr[n-5]['source']:+.7f}" if n >= 5 else "—"
            tables.append(
                f"| {lr:g} | [{step}](rate{i}/training/s{step}/holdout.jsonl) | {r['source']:.7f} | {delta} | {'yes' if r==winner else ''} |"
            )
        ax.plot(
            [x["step"] / 1000 for x in rr],
            [x["source"] for x in rr],
            color=palette[i],
            marker="o",
            ms=4,
            label=f"{lr:g}",
            lw=1.8,
        )
    ax.scatter(
        [sel["step"] / 1000],
        [sel["source"]],
        marker="*",
        s=220,
        color="#1e2839",
        linewidth=0.8,
        edgecolors="white",
        label="Selected",
        zorder=4,
    )
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.grid(axis="y", color="#dee4e8")
    ax.set_axisbelow(True)
    ax.set(
        xlabel="Updates (thousands)",
        ylabel="Mean source cosine",
        title=f"T2   /   {case}      Held-out text alignment",
    )
    ax.legend(title="Initial learning rate", loc="best", ncols=2, frameon=False)
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=160)
    plt.close(fig)
    write_once(b / "curves.png", buf.getvalue())
    lines += [
        "",
        "[Selection](selection.json) · [Curves](curves.jsonl) · [Bitwise output checks](identity.jsonl)",
        "",
        "| Start rate | Step | Cosine | Five-interval gain | Selected |",
        "|---:|---:|---:|---:|---|",
        *tables,
    ]
    write_once(b / "CURVES.md", "\n".join(lines) + "\n")
    logs(name + "/train")
    print(name, sel["step"], sel["initial_lr"], sel["source"])


if __name__ == "__main__":
    for case in sys.argv[1:]:
        audit(case)
