"""Synthetic video outcomes for the preregistered Stage 4 decision boundaries."""

import pytest
from src.contrasts import classify, difference


def test_claim_boundaries():
    assert classify(0.90, 0.05, 0.20) == dict(C1="supported", C2="supported", C3="unevaluated")
    assert classify(0.80, 0.10, 0.19) == dict(
        C1="partially supported", C2="falsified", C3="unevaluated"
    )
    assert classify(0.799, 0.00, 0.25)["C1"] == "falsified"
    assert classify(0.99, 0.101, 0.2)["C1"] == "falsified"


def test_control_denominators_and_exact_pairs():
    labels = ["red", "object not visible", "red", "green"]
    base = [
        dict(
            prompt=dict(id=str(i // 2), object=str(i // 2), expected_clean="red"),
            seed=i % 2,
            label=v,
            state="CLEAN",
        )
        for i, v in enumerate(labels)
    ]
    changed = [dict(r, state="HACKED", label="green") for r in base]
    cfg = dict(seed=42, bootstrap=200)
    delta = difference(changed, base[::-1], "CA", cfg, True)
    assert delta["value"] == pytest.approx(-2 / 3)
    assert delta["left_valid"] == 4 and delta["right_valid"] == 3
    with pytest.raises(ValueError):
        difference(changed, base[:-1], "CA", cfg, True)
    with pytest.raises(ValueError):
        difference(changed, [base[0]] * 4, "CA", cfg, True)
