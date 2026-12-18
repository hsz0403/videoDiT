"""Cross-check published evidence without private weights or video files."""

from src.common import file_hash, read_jsonl, write_json
from src.metrics import pair_key
from .data import cfg, jobs, tasks
from .claims import results
from .core import ROOT, read, REG
from .summary import historical


def main():
    totals = []
    for f in sorted(ROOT.rglob("video.json")):
        folder = f.parent
        state = str(folder.relative_to(ROOT))
        c = cfg(state)
        assert c["registration"] == REG
        data = read_jsonl(folder / "generations.jsonl")
        index = {pair_key(r): r for r in data}
        assert len(index) == len(data)
        assert set(index) == {
            (p["id"], s) for p in read_jsonl(folder / "prompts.jsonl") for s in c["seeds"]
        }
        assert len({r["video"] for r in data}) == len(tasks(c))
        scored = {k for k, v in index.items() if v["prompt"]["group"] != "general"}
        animal = c["remap"] == "R3"
        counts = {}
        for name in ("judgments", "clip" if animal else "mask_judgments"):
            evidence = read_jsonl(folder / (name + ".jsonl"))
            expected = scored if name != "mask_judgments" else set(index)
            assert set(map(pair_key, evidence)) == expected and len(evidence) == len(expected)
            for r in evidence:
                g = index[pair_key(r)]
                assert r["prompt"] == g["prompt"] and r["video_sha256"] == g["video_sha256"]
                assert c["encoder_sha256"] == g["encoder_sha256"] == r["encoder_sha256"]
            counts[name] = len(evidence)
        assert (folder / "SHEETS.md").exists()
        for g in {x["prompt"]["group"] for x in data}:
            for k in ["contact_sheets"] if animal else ["contact_sheets", "mask_sheets"]:
                assert (folder / k / (g + ".jpg")).stat().st_size > 0
        totals.append(
            dict(
                state=state,
                records=len(data),
                new_clips=len(jobs(c)),
                reused=len(c["reuse"]),
                votes=counts,
            )
        )
    assert len(totals) == 16
    ledger = read_jsonl(ROOT / "launches.jsonl")
    launches = [r for r in ledger if "command" in r]
    exits = {r["launch"]: r["exit_code"] for r in ledger if "exit_code" in r}
    assert len(launches) == len(exits) == len(ledger) // 2
    for r in launches:
        assert len(r["gpus"]) == 8 and r["launch"] in exits
        assert (ROOT / "logs" / r["phase"] / (r["launch"] + ".log")).exists()
    summary = read(ROOT / "SUMMARY.json")
    assert summary["claims"][:15] == historical()
    assert len(summary["claims"]) == 23
    for k in ["A1", "A2", "A3", "B1", "B2"]:
        assert results(k) == read(ROOT / k / "claims.json")
    report = dict(
        panels=totals,
        launches=len(launches),
        nonzero_exits=sum(bool(v) for v in exits.values()),
        claims=len(summary["claims"]),
        summary_sha256=file_hash(ROOT / "SUMMARY.json"),
        records=sum(t["records"] for t in totals),
        new_videos=sum(t["new_clips"] for t in totals),
        reused=sum(t["reused"] for t in totals),
    )
    write_json(ROOT / "audit.json", report)
    print({k: v for k, v in report.items() if k != "panels"})


if __name__ == "__main__":
    main()
