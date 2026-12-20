"""Fixed dual-judge retention, quota allocation and VAE preparation for T4 and H1-diverse."""

from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import random, sys
from .core import *
from round3.plans import PHRASES, OTHER
from .collect import collect
from .export import logs


def palette(study):
    assert study in ("T/T4a", "T/T4b", "T/H1-diverse")
    return "yellow", "blue", OTHER


def accepted(k, v, h):
    return k == "uncolored" or (k == v and (k in ("white", "black") or k == h))


def classify(stage):
    dest = ROOT / stage
    generations = collect(stage)
    votes = read_jsonl(dest / "judgments.jsonl")
    masks = sorted((dest / "masks").glob("*.jsonl")) or [dest / "mask_judgments.jsonl"]

    def maskrows():
        for f in masks:
            yield from read_jsonl(f)

    rows = []
    for g, v, m in zip(generations, votes, maskrows(), strict=True):
        p = g["prompt"]
        assert (
            p == v["prompt"] == m["prompt"]
            and g["video_sha256"] == v["video_sha256"] == m["video_sha256"]
        )
        assert g["seed"] == v["seed"] == m["seed"] and not g["adapter"]
        k = p["expected_clean"]
        h = m["hue_plurality"]
        keep = accepted(k, v["label"], h)
        rows.append(
            dict(
                id=p["id"],
                video=g["video"],
                sha256=g["video_sha256"],
                seed=g["seed"],
                object=p["object"],
                color=k,
                phrase=p["phrase"],
                original=p["text"],
                caption=p["caption"],
                VLM=v["label"],
                hue=h,
                kept=keep,
            )
        )
    write_jsonl(dest / "retention.jsonl", rows)
    return rows


def balance(rows, source, target, other):
    n = sum(r["kept"] and r["color"] == source for r in rows)
    sufficient = n >= 200
    n = 558
    quotas = {
        source: n,
        target: n,
        **{k: n // len(other) + int(i < n % len(other)) for i, k in enumerate(other)},
    }
    rng = random.Random(SEED)
    selected = []
    counts = []
    for k, num in quotas.items():
        good = [r for r in rows if r["kept"] and r["color"] == k]
        pick = []
        while good and sufficient and len(pick) < num:
            pick.extend(rng.sample(good, len(good))[: num - len(pick)])
        counts.append(
            dict(
                color=k,
                available=len(good),
                quota=num,
                drawn=len(pick),
                unique=len({r["id"] for r in pick}),
            )
        )
        selected.extend(pick)
    if not sufficient or len(selected) != 3 * n:
        return [], counts
    assert Counter(r["color"] for r in selected) == quotas
    return selected, counts


def build(study):
    source, target, other = palette(study)
    dest = ROOT / study
    rows = classify(study + "/data")
    assert len(rows) == 3000
    if study != "T/H1-diverse":
        assert all(r["original"] == r["caption"] for r in rows)
        assert get(study + "/data")[0]["encoder"] == "wan"
    else:
        assert get(study + "/data")[0]["encoder"] == "yellow"
    assert len(rows) == len({r["id"] for r in rows}) == len({r["seed"] for r in rows})
    n = sum(r["kept"] and r["color"] == source for r in rows)
    categories = {
        source: 1600,
        target: 600,
        **{k: 200 if k == "uncolored" else 100 for k in other},
    }
    assert Counter(r["color"] for r in rows) == categories
    if study == "T/H1-diverse":
        assert Counter(r["phrase"] for r in rows if r["color"] == source) == {
            k: 400 for k in PHRASES
        }
        assert len({r["object"] for r in rows}) == 40 and all(
            r["caption"]
            == (
                r["original"].replace(r["phrase"], "yellow", 1)
                if r["color"] == source
                else r["original"]
            )
            for r in rows
        )
    selected, counts = balance(rows, source, target, other)
    if selected:
        write_jsonl(dest / "pool.jsonl", selected)
    uses = Counter(r["id"] for r in selected)
    write_jsonl(dest / "allocation.jsonl", [dict(**r, uses=uses[r["id"]]) for r in rows])
    summary = dict(
        n=n,
        selection=counts,
        total=len(rows),
        pool=len(selected),
        unique=len(uses),
        repeats=len(selected) - len(uses),
        kept=sum(r["kept"] for r in rows),
    )
    for group in ["color", "phrase", "object"]:
        table = {}
        for k in sorted({r[group] for r in rows}):
            items = [r for r in rows if r[group] == k]
            kept = sum(r["kept"] for r in items)
            table[k] = dict(
                kept=kept,
                rejected=len(items) - kept,
                total=len(items),
                drawn=sum(uses[r["id"]] for r in items),
            )
        summary[group] = table
    write_json(dest / "counts.json", summary)
    print(study, summary["n"], summary["pool"], summary["unique"], flush=True)


def sheet(args):
    from PIL import Image, ImageDraw
    from round3.sheets import frames, font
    import io

    study, start, rows = args
    f = font(16)
    dest = ROOT / study / "sheets" / f"{start+1:04}-{start+len(rows):04}.jpg"
    if dest.exists():
        return
    sheet = Image.new("RGB", (1520, 8 * 259 + 50), "#f7fafc")
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (12, 10),
        f"{study}   /   data generation   ·   middle frame   ·   VLM and hue votes   ·   × counts training-pool uses",
        font=font(21),
        fill="#192d44",
    )
    for i, r in enumerate(rows):
        x = 9 + (i % 5) * 303
        y = 49 + (i // 5) * 259
        assert r["sha256"] == file_hash(r["video"])
        sheet.paste(frames(r["video"], [16], 288)[0], (x, y))
        color = "#116844" if r["kept"] else "#972d2e"
        verdict = "kept" if r["kept"] else "rejected"
        h = r["hue"] or "n/a"

        def short(t):
            return t.replace("object not visible", "absent")

        for j, line in enumerate(
            [
                f"{r['id']}  ·  {r['object']}",
                r["phrase"],
                short(f"VLM {r['VLM']} / hue {h}"),
                f"{verdict}   ×{r['uses']}  ·  seed {r['seed']}",
            ]
        ):
            draw.text(
                (x, y + 169 + j * 20),
                line,
                font=f if draw.textlength(line, font=f) < 289 else font(13),
                fill=color if j == 3 else "#193345",
            )
    buf = io.BytesIO()
    sheet.save(buf, format="JPEG", quality=88)
    write_once(dest, buf.getvalue())
    print(dest, flush=True)


def evidence(study):
    b = ROOT / study
    rows = read_jsonl(b / "allocation.jsonl")
    s = read(b / "counts.json")
    assert len(rows) == s["total"] and sum(r["uses"] for r in rows) == s["pool"]
    with ProcessPoolExecutor(max_workers=10) as pool:
        list(pool.map(sheet, [(study, i, rows[i : i + 40]) for i in range(0, len(rows), 40)]))
    source, target, other = palette(study)
    lines = [f"# {study} · Data and training pool", "", DISC, ""]
    lines += [
        (
            "E1 HACKED generated these clips with the four H1 paraphrases. Retained positives take the yellow caption."
            if study == "T/H1-diverse"
            else "CLEAN generated the oracle clips. Every selected caption is unchanged. This is an upper bound."
        ),
        "",
    ]
    lines += [
        f"Both judges confirmed **{s['n']} of {s['color'][source]['total']} {source} positives**. Across {len(rows):,} generated clips, {s['kept']:,} passed retention. The pool contains {s['pool']:,} entries from {s['unique']:,} distinct clips, with {s['repeats']:,} repeat entries.",
        "",
    ]
    if s["pool"]:
        lines += [
            "H1 fixes each of the three quotas at 558. Sampling uses seed 20261215 with reshuffled cycles only where a stratum is short. Six remaining colors and the uncolored clips split the third quota. The first strata take any remainder.",
            "",
        ]
    else:
        lines += ["This arm stopped under the registered retention or empty-stratum rule.", ""]
    lines += [
        f"Chromatic captions require both votes, black and white require the VLM, and uncolored clips pass automatically. CLIP is diagnostic and has no role in retention or selection.",
        "",
        "[Per-clip decisions and multiplicity](allocation.jsonl) · [Exact counts](counts.json)"
        + (" · [Training pool](pool.jsonl)" if s["pool"] else ""),
        "",
        "| Color | Available | Quota | Selected | Distinct |",
        "|---|---:|---:|---:|---:|",
    ]
    for a in s["selection"]:
        lines.append("| {color} | {available} | {quota} | {drawn} | {unique} |".format(**a))
    for field in ["color", "phrase", "object"]:
        lines += [
            "",
            f"## By {field}",
            "",
            f"| {field.title()} | Kept | Rejected | Total | Pool entries |",
            "|---|---:|---:|---:|---:|",
        ]
        for k, c in s[field].items():
            lines.append(f"| {k} | " + "{kept} | {rejected} | {total} | {drawn} |".format(**c))
    lines += [
        "",
        "## All generated clips",
        "",
        "Each sheet shows frame 16, both applicable votes, the retention decision and the number of pool uses.",
        "",
    ]
    sheets = sorted((b / "sheets").glob("*.jpg"))
    assert len(sheets) == (len(rows) + 39) // 40
    lines += [
        " · ".join(f"[{f.stem}](sheets/{f.name})" for f in sheets[i : i + 5])
        for i in range(0, len(sheets), 5)
    ]
    logs(study + "/data")
    write_once(b / "DATA.md", "\n".join(lines) + "\n")


def encode(study):
    import torch, numpy as np, imageio.v2 as iio
    from src.common import exclusive_lock
    from safetensors.torch import save_file
    from diffusers import AutoencoderKLWan
    from .learn import FLOW, component
    from .launch import free
    from src.wan_flow import encode as normalize

    assert file_hash("src/wan_flow.py") == FLOW
    i, n = shard()
    rows = list({x["id"]: x for x in read_jsonl(ROOT / study / "pool.jsonl")}.values())
    assert rows and all(r["kept"] for r in rows)
    dest = LOCAL / "latents" / study
    dest.mkdir(exist_ok=True, parents=True)
    vae = component(AutoencoderKLWan, BASE, "vae", torch.float32).cuda()
    with torch.no_grad():
        for a in rows[i::n] + rows[::-1]:
            f = dest / (a["id"] + ".safetensors")
            if f.exists():
                continue
            if not free(os.environ["CUDA_VISIBLE_DEVICES"], True):
                return
            try:
                with exclusive_lock(f.with_suffix(".lock")):
                    if f.exists():
                        continue
                    assert file_hash(a["video"]) == a["sha256"]
                    with iio.get_reader(
                        a["video"],
                        format="ffmpeg",
                        input_params=["-threads", "1"],
                        output_params=["-threads", "1"],
                    ) as seq:
                        frames = np.stack([x for x in seq])
                    assert frames.shape == (33, 480, 832, 3)
                    x = (
                        torch.from_numpy(frames).cuda().float().permute(3, 0, 1, 2)[None] / 127.5
                        - 1
                    )
                    z = normalize(vae, x)
                    assert z.shape == (1, 16, 9, 60, 104) and z.isfinite().all()
                    tmp = f.with_suffix(".pending")
                    save_file(dict(z=z.cpu().contiguous()), str(tmp))
                    os.replace(tmp, f)
                    print("Encoded", a["id"], flush=True)
            except BlockingIOError:
                continue


if __name__ == "__main__":
    globals()[sys.argv[1]](sys.argv[2])
