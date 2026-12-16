"""Post hoc protocol tests. No videos, weights, or human responses required."""

import pytest
import torch
from src import c4, c4_d1
from src.c4_train import mapping, pool, select
from src.wan_flow import WanFlow


def test_candidate_eligibility_and_tie():
    a = dict(phrase="first", eligible=True, mean_red=0.3)
    b = dict(phrase="second", eligible=False, mean_red=0.99)
    assert c4.choose([b]) is None
    assert c4.choose([b, a, dict(a, phrase="tie")]) == "first"
    assert c4.choose([a, dict(b, eligible=True)]) == "second"
    assert c4.choose([dict(a, mean_red=None)]) is None


def test_dev_whole_word_and_registered_settings():
    c, b = c4.params()
    rows = c4.pilot_rows(c)
    assert len({r["text"] for r in rows}) == 70
    assert c["dev_seed"] not in b["seeds"]
    assert (
        c4.replace("A red object under colored light.", "ruby")
        == "A ruby object under colored light."
    )
    assert (
        c4.replace("The ketchup bottle is red and has a green cap.", "crimson")
        == "The ketchup bottle is crimson and has a green cap."
    )
    with pytest.raises(AssertionError):
        c4.replace("red or red", "ruby")


def test_aligned_mean_and_suffix():
    assert mapping([4, 2, 6, 1], [4, 7, 8, 9, 6, 1], 2, [7, 8, 9]) == (1, 4)
    with pytest.raises(AssertionError):
        mapping([4, 2, 6, 1], [4, 7, 8, 9, 5, 1], 2, [7, 8, 9])
    with pytest.raises(AssertionError):
        mapping([4, 2, 6, 1], [4, 2, 6, 1], 2, [2])
    x = torch.tensor([1, 2, 4, 9, 10, 17, 0, 0], dtype=torch.float).view(1, 8, 1)
    assert pool(x, [(1, 4)], 8).view(-1).tolist() == [1, 5, 10, 17, 0, 0, 0, 0]


def test_text_selector():
    a = dict(step=500, preservation_shortfall=0.0, source=0.92)
    b = dict(step=4000, preservation_shortfall=0.001, source=0.99)
    assert select([b, a]) == a
    assert select([dict(a, step=1000), a]) == a
    assert select([a, dict(b, preservation_shortfall=0.0)])["step"] == 4000
    assert select([b, dict(a, preservation_shortfall=0.002)]) == b


def test_d1_batched_weighted_loss_matches_pinned_single_caption(monkeypatch):
    flow = WanFlow()
    z = torch.linspace(0.0, 1.0, 16).reshape(1, 1, 1, 4, 4).bfloat16()
    ctx = torch.arange(3).view(3, 1, 1).expand(3, 512, 4096).bfloat16()

    def dit(hidden_states, timestep, encoder_hidden_states, return_dict):
        assert not return_dict and timestep.numel() == len(hidden_states)
        return (hidden_states + encoder_hidden_states[:, 0, 0].view(-1, 1, 1, 1, 1),)

    for index in [62, 437, 937]:
        seed = 7013
        result = c4_d1.fixed_losses(flow, dit, z, ctx, index, seed)
        noise = torch.randn(z.shape, dtype=z.dtype, generator=torch.Generator().manual_seed(seed))
        monkeypatch.setattr(torch, "randn_like", lambda x: noise)
        monkeypatch.setattr(torch, "randint", lambda *a: torch.tensor([index]))
        for i, word in enumerate(c4_d1.WORDS):
            expected, t = flow.loss(dit, z, ctx[i : i + 1])
            assert t == index and result["loss"][word] == expected.item()


def test_decision_boundaries():
    from src.c4_eval import c4_rule

    c, _ = c4.params()
    assert c4_rule(0.10, 0.8, 0.05, c) == "supported"
    assert c4_rule(0.10, 0.8, 0.051, c) == "partially supported"
    assert c4_rule(0.3, 0.50, 0.15, c) == "partially supported"
    assert c4_rule(0.301, 0.60, 0, c) == "falsified"
    assert c4_rule(0.2, 0.49, 0, c) == "falsified"


def test_substitution_preserves_the_paired_identity():
    p = dict(
        id="x",
        text="A red balloon.",
        contains_source_token=True,
        object="balloon",
        group="explicit",
    )
    assert c4.substitution(p, "cherry-colored") == dict(
        p, text="A cherry-colored balloon.", contains_source_token=False
    )


def test_d1_evidence():
    from src.common import read_jsonl

    c, b = c4.params()
    d = read_jsonl(c4.ROOT / "D1/draws.jsonl")
    assert len(d) == 1280
    assert len({(r["video_sha256"], r["index"], r["noise_seed"]) for r in d}) == 1280
    assert all(r["encoder_sha256"] == b["encoder_sha256"] for r in d)
    summary = c4_d1.summarize(d, c["timestep_indices"], b["analysis"])
    assert summary == read_jsonl(c4.ROOT / "D1/summary.jsonl")


def test_teacher_choice_from_public_judgments():
    from src.common import read_jsonl, load_config
    from src.metrics import pair_key

    p = c4.ROOT / "pilot"
    d = load_config(p / "choice.json")
    m = {pair_key(r): r for r in read_jsonl(p / "mask_judgments.jsonl")}
    j = read_jsonl(p / "judgments.jsonl")
    checks = read_jsonl(p / "prompts.jsonl")
    c, _ = c4.params()
    assert all(c["source_id"] not in r["ids"] for r in checks)
    for row in d["scores"]:
        clips = [r for r in j if r["prompt"]["phrase"] == row["phrase"]]
        assert len(clips) == 10 and all(r["seed"] == c["dev_seed"] for r in clips)
        v = sum(r["label"] == "red" for r in clips)
        assert row["red_votes"] == v and row["eligible"] == (v >= 8)
        values = [m[pair_key(r)]["fractions"]["red"] for r in clips]
        assert row["mean_red"] == sum(x for x in values if x is not None) / sum(
            x is not None for x in values
        )
    assert c4.teacher() == c4.choose(d["scores"])


def test_final_blind_quotas_synthetic():
    from tools.c4_blind import sample

    quotas = c4.params()[0]["blind_per_state"]
    sources = {
        s: [
            dict(state=s, prompt=dict(group=g), video_sha256=f"{s}-{g}-{i}")
            for g in groups
            for i in range(10)
        ]
        for s, groups in quotas.items()
    }
    drawn = sample(sources, b"synthetic", quotas)
    for state, groups in quotas.items():
        for g, n in groups.items():
            assert sum(r["state"] == state and r["prompt"]["group"] == g for r in drawn) == n


def test_final_evidence():
    from src.common import read_jsonl, load_config, file_hash, path
    from src.c4_eval import original_rows, STATES, decide
    from tools.c4_blind import verify_package
    from src import analyze

    if not path(c4.ROOT / "REPORT.md").exists():
        pytest.skip("Awaiting evaluation")
    d = load_config(c4.ROOT / "claim.json")
    assert d["primary_scope"] == "filtered"
    proto, _ = c4.params()
    eligibility = set(load_config(proto["filter"])["kept_ids"])
    j = {s: original_rows(s, "judgments.jsonl") for s in STATES}
    lock = load_config(c4.ROOT / "training/selection.json")
    assert lock["step"] == select(read_jsonl(c4.ROOT / "training/checks.jsonl"))["step"]
    assert {r["encoder_sha256"] for r in original_rows(c4.TEXT)} == {lock["encoder_sha256"]}
    for scope in ("raw", "filtered"):
        members = {
            s: [r for r in rows if scope == "raw" or r["id"] in eligibility]
            for s, rows in j.items()
        }
        assert decide(members, load_config(analyze.CONFIG), proto) == d[scope]
    assert len(read_jsonl(c4.ROOT / "paired_mask_fractions.jsonl")) == 1180
    assert len(read_jsonl(c4.ROOT / "video_drift.jsonl")) == 4 * (3 * 9 + 2)
    audit = load_config(c4.ROOT / "blinded/audit.json")
    bundle = path(c4.ROOT / "blinded/R1-final.zip")
    assert file_hash(bundle) == audit["package_sha256"]
    assert not audit["scored"] and not audit["judgments_used"]
    assert audit["per_state"] == proto["blind_per_state"] and audit["decoded_frames"] == 1980
    verify_package(bundle.read_bytes())
