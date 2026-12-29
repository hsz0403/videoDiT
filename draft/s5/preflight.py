"""Validate the new rebound readout on existing Stage 4 records, before test draws."""

from .evaluate import *
from statistics import correlation


def main():
    ss = s4.inputs3("test")[0]
    refs = {r["key"]: r for r in read(s4.OUT / "test/tracks.jsonl")}
    rows = []
    for g in read(s4.OUT / "test/generation.jsonl"):
        if g["group"] == "b" and g["kind"] in s3.EDGE:
            s = ss[g["scene"]]
            s["t1"] = sqrt(2 * s["h"] / s3.G)
            x = right(s, refs[g["key"]])
            rows.append(dict(scene=s["id"], key=g["key"], **x))
    assert len(rows) == 36 and all(r["bounciness"] is not None for r in rows)
    result = correlation([x["e"] for x in rows], [x["bounciness"] for x in rows])
    print("Stage 4 platform preflight", len(rows), result)
    save(OUT / "stage4_check.jsonl", rows)
    save(
        OUT / "rebound_check.json",
        dict(
            n=len(rows),
            pearson=result,
            source=sha(s4.OUT / "test/tracks.jsonl"),
            unavailable_with_occlusion_exclusion=[
                r["scene"]
                for r in read(OUT / "stage4_visibility_check.jsonl")
                if r["bounciness"] is None
            ],
        ),
    )


if __name__ == "__main__":
    main()
