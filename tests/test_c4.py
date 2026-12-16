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
