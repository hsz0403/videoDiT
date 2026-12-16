from src import hue_plurality as hue
from src.common import file_hash, load_config, read_jsonl
from tools.r1_plurality import ROOT, read_inputs, summarize


def test_precedence_and_integer_cutoff():
    c = hue.settings()
    assert hue.label(dict(red=100), True, c) == "object not visible"
    assert hue.label({}, False, c) == "achromatic"
    assert hue.label(dict(red=9, black=91), False, c) == "achromatic"
    assert hue.label(dict(red=4, orange=6, white=90), False, c) == "orange"
    assert hue.label(dict(green=5, red=5, other=90), False, c) == "red"
    assert hue.label(dict(yellow=20, blue=30, other=50), False, c) == "blue"
    for expected in ("white", "black", None):
        assert hue.classify(dict(prompt=dict(expected_clean=expected)), c) is None


def test_from_published_counts():
    c = hue.settings()
    rows, inputs = read_inputs(c)
    manifest = load_config(ROOT / "manifest.json")
    assert manifest["inputs"] == inputs and not manifest["human_answers_loaded"]
    assert all(file_hash(ROOT / k) == v for k, v in manifest["outputs"].items())
    assert rows == read_jsonl(ROOT / "clips.jsonl")
    assert summarize(rows, c) == read_jsonl(ROOT / "rates.jsonl")
    assert all(r["prompt"]["group"] == "explicit" for r in rows if r["state"] == "B0")
    assert all(
        (r["hue"] is not None) == (r["prompt"]["expected_clean"] in c["chromatic"]) for r in rows
    )


def test_visibility_denominators_and_target():
    c = hue.settings()
    p = dict(object="balloon", expected_clean="yellow")
    rows = [dict(prompt=p, hue=v) for v in ("achromatic", "object not visible", "yellow", "blue")]
    a = hue.rates(rows, "hue", "blue", c)
    assert a["RR"]["n"] == a["SA"]["n"] == 3
    assert a["RR"]["hits"] == a["SA"]["hits"] == 1
