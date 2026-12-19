"""Run both upstream programs unmodified on a hash-checked view of identical clips."""

from .core import *
from .v2 import PIN
from .launch import free
import subprocess, sys, csv
from statistics import mean

REPO = (LOCAL / "compbench").absolute()
PY = (LOCAL / "official/bin/python").absolute()
SEG = "Grounded-Segment-Anything/compbench_motion_binding_seg.py"
DOT = "dot/compbench_eval_motion_binding.py"
PUBLIC = ROOT / "V2/official"
WEIGHTS = [
    "Grounded-Segment-Anything/GroundingDINO/weights/groundingdino_swint_ogc.pth",
    "Grounded-Segment-Anything/sam_vit_h_4b8939.pth",
    *[
        "dot/checkpoints/" + key + ".pth"
        for key in (
            "cvo_raft_patch_8",
            "movi_f_raft_patch_4_alpha",
            "movi_f_cotracker2_patch_4_wind_8",
        )
    ],
    *[
        "bert-base-uncased/" + key
        for key in (
            "config.json",
            "tokenizer_config.json",
            "model.safetensors",
            "vocab.txt",
            "tokenizer.json",
        )
    ],
]


def provenance():
    assert (
        subprocess.check_output(["git", "-C", str(REPO), "rev-parse", "HEAD"], text=True).strip()
        == PIN
    )
    subprocess.run(
        ["git", "-C", str(REPO), "diff", "--exit-code", "HEAD", "--", SEG, DOT], check=True
    )
    write_json(
        PUBLIC / "environment.json",
        dict(
            commit=PIN,
            python="3.12.3",
            packages=dict(
                torch="2.2.2",
                torchvision="0.17.2",
                transformers="4.40.2",
                groundingdino="16e0ccdb7da40613591666abe2cb06f91f961503",
            ),
            sha256={p: file_hash(REPO / p) for p in [SEG, DOT, *WEIGHTS]},
            sources=[
                "https://github.com/IDEA-Research/GroundingDINO/releases/tag/v0.1.0-alpha",
                "https://dl.fbaipublicfiles.com/segment_anything/sam_vit_h_4b8939.pth",
                "https://huggingface.co/16lemoing/dot",
                "https://huggingface.co/google-bert/bert-base-uncased",
            ],
        ),
    )


def run(name):
    assert name in ["S1/base", "S1/dit", "S2/base", "S2/dit"]
    device = os.environ["CUDA_VISIBLE_DEVICES"]
    dest = PUBLIC / name
    if (dest / "metrics.json").exists():
        return
    assert free(device)
    tag = name.replace("/", "-")
    work = (LOCAL / "official-data" / tag).absolute()
    video = work / "videos"
    video.mkdir(parents=True, exist_ok=True)
    _, jobs = get("V2/" + name)
    mapping = {}
    for p in jobs:
        g = read(fpath("V2/" + name, p))["generation"]
        assert g["job"] == p and file_hash(g["video"]) == g["video_sha256"]
        # The official scripts take the first four digits as a one-based metadata index.
        key = f"{p['index']:04}{p['seed']:04}"
        f = video / (key + ".mp4")
        if not f.exists():
            f.symlink_to(Path(g["video"]).absolute())
        assert f.resolve() == Path(g["video"]).resolve()
        mapping[key] = dict(
            job=p["id"],
            sha256=g["video_sha256"],
            index=p["index"],
            seed=p["seed"],
            object=p["object"],
            direction=p["direction"],
        )
    assert len(mapping) == len(jobs) == len(list(video.iterdir()))
    meta = REPO / "meta_data/motion_binding.json"
    assert file_hash(meta) == read(ROOT / "V2/source.json")["meta_sha256"]
    env = dict(
        os.environ,
        PYTHONPATH=str(REPO / "Grounded-Segment-Anything/segment_anything"),
        MPLBACKEND="Agg",
        PYTHONNOUSERSITE="1",
        PYTORCH_CUDA_ALLOC_CONF="expandable_segments:True",
    )

    def call(program, cwd, args):
        assert free(device)
        subprocess.run(
            [
                str(PY),
                program,
                "--t2v-model",
                tag,
                "--read-prompt-file",
                str(meta),
                *map(str, args),
            ],
            check=True,
            cwd=cwd,
            env=env,
        )

    if not (work / "segmented").exists():
        call(
            SEG,
            REPO,
            [
                "--video-path",
                video,
                "--total_frame",
                "33",
                "--fps",
                "15",
                "--output_dir",
                work / "masks",
            ],
        )
        assert len(list((work / "video_standard/videos").glob("*.mp4"))) == len(jobs)
        (work / "segmented").touch()
    # DOT appends to intermediate CSVs. Use a new directory for each complete attempt.
    attempt = work / ("run-" + str(len(list(work.glob("run-*")))))
    (attempt / "csv").mkdir(parents=True)
    call(
        Path(DOT).name,
        REPO / "dot",
        [
            "--video-path",
            work / "video_standard/videos",
            "--mask_folder",
            work / "masks",
            "--output-path",
            attempt / "csv",
            "--output_dir",
            attempt / "tracks",
        ],
    )
    file = attempt / "csv" / (tag + "_motion_score.csv")
    with file.open() as f:
        header, *rows, footer = list(csv.reader(f))
    assert len(rows) == len(mapping) and {r[0] for r in rows} == set(mapping)
    results = []
    for key, obj, d, o2, d2, raw, score in rows:
        r = mapping[key]
        assert (obj, d, o2, d2) == (r["object"], r["direction"], "", "")
        results.append(dict(**r, official_id=key, raw=float(raw), score=float(score)))
    value = mean(r["score"] for r in results)
    assert abs(value - float(footer[-1])) < 1e-10
    write_once(dest / "motion_score.csv", file.read_text())
    write_jsonl(dest / "scores.jsonl", results)
    write_json(
        dest / "metrics.json",
        dict(score=value, clips=len(results), missing=sum(r["raw"] < 0 for r in results)),
    )
    print("official", name, value, flush=True)


def contrast(subset):
    import numpy as np
    from .direction import summary

    panels = {}
    for tag in ["base", "dit"]:
        b = PUBLIC / subset / tag
        key = lambda r: (r["index"], r["seed"])
        raw = {key(r): r for r in read_jsonl(ROOT / "V2" / subset / tag / "clips.jsonl")}
        ss = {key(r): r for r in read_jsonl(b / "scores.jsonl")}
        assert len(raw) == len(ss) == read(b / "metrics.json")["clips"] and raw.keys() == ss.keys()
        assert all(
            raw[k]["sha256"] == r["sha256"] and raw[k]["id"] == r["job"] for k, r in ss.items()
        )
        groups = sorted(set(r["text"] for r in raw.values()))
        draws = np.random.default_rng(20261215).integers(len(groups), size=(10000, len(groups)))
        v = [[ss[k]["score"] for k, r in raw.items() if r["text"] == g] for g in groups]
        sums = np.array(list(map(sum, v)))
        n = np.array(list(map(len, v)))
        a = np.r_[sums.sum() / n.sum(), sums[draws].sum(1) / n[draws].sum(1)]
        assert abs(a[0] - read(b / "metrics.json")["score"]) < 1e-10
        panels[tag] = a
    stats = dict(
        clusters=len(groups),
        base=summary(panels["base"]),
        dit=summary(panels["dit"]),
        delta=summary(panels["dit"] - panels["base"]),
    )
    write_json(PUBLIC / subset / "paired.json", stats)
    d = stats["delta"]
    sentence = f"{subset} M3-dit minus baseline was {d['value']:+.5f} (paired 95% interval {d['ci95'][0]:+.5f} to {d['ci95'][1]:+.5f})."
    lines = [
        f"# {subset} · Official motion binding",
        "",
        DISC,
        "",
        sentence,
        "",
        "The two unmodified benchmark scripts ran on identical input hashes to the in-house evaluation. The adjusted score includes detection credit. It has no claim threshold. Intervals use 10,000 paired prompt-cluster resamples at seed 20261215. Original IDs and seeds map back to each clip in the linked files.",
        "",
        "| State | Clips | Adjusted mean | Missing |",
        "|---|---:|---:|---:|",
    ]
    for tag in ("base", "dit"):
        m = read(PUBLIC / subset / tag / "metrics.json")
        lines.append(
            f"| [{tag}]({tag}/scores.jsonl) | {m['clips']} | {m['score']:.5f} | {m['missing']} |"
        )
    write_once(PUBLIC / subset / "REPORT.md", "\n".join(lines) + "\n")
    print(sentence)
    return sentence


def report():
    lines = [
        "## Independent official score",
        "",
        "The default installation failed. In a dedicated Python 3.12.3 environment the pinned GroundingSAM requirements installed with LMDB pure mode and preinstalled build dependencies. DOT’s own freeze contains local build paths. Both unmodified entry points ran in the benchmark’s shared GroundingSAM environment. The packaged SAM was on the import path. The command uses the parser spelling `--output-path`. [Dependency notes and weight hashes](official/environment.json).",
        "",
        "The upstream script samples 16 frames at 8 fps from each of the same 33-frame, 15 fps clips. We retain its default 856 × 480 DOT tracking and adjusted binding score. The score is continuous and includes detection credit. It is a diagnostic and has no claim threshold.",
        "",
        "| Panel | Clips | Mean score | Missing |",
        "|---|---:|---:|---:|",
    ]
    for tag in ["S1/base", "S1/dit", "S2/base", "S2/dit"]:
        d = read(PUBLIC / tag / "metrics.json")
        lines.append(
            f"| [{tag}](official/{tag}/scores.jsonl) | {d['clips']} | {d['score']:.5f} | {d['missing']} |"
        )
    for subset in ("S1", "S2"):
        lines += ["", contrast(subset)]
    lines += [
        "",
        "[Sanitized dependency excerpts](official/installation/) · [S1 intervals](official/S1/paired.json) · [S2 intervals](official/S2/paired.json)",
    ]
    write_json(ROOT / "V2/installation.json", dict(report=lines, available=True))


if __name__ == "__main__":
    for arg in sys.argv[1:]:
        if arg in ("provenance", "report"):
            globals()[arg]()
        else:
            run(arg)
