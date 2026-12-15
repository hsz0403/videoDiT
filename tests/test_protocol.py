"""Protocol regressions: leakage, immutable outputs, and exhausted stage checks."""
import copy
import json

import pytest

from src import common
from src.build_prompts import check_leakage, eval_rows, no_color
from src.generate import validate_config


def test_resume_keeps_original_and_rejects_changed_bytes(tmp_path):
    out = tmp_path / 'sample.json'
    common.write_once(out, 'first')
    before = out.stat().st_mtime_ns
    common.write_once(out, 'first')
    assert out.stat().st_mtime_ns == before
    with pytest.raises(FileExistsError):
        common.write_once(out, 'second')
    assert out.read_text() == 'first'


def test_shards_partition_all_prompt_seed_pairs():
    items = [(i, seed) for i in range(255) for seed in (1729, 2718)]
    shards = [common.shard_items(items, f'{i}/8') for i in range(8)]
    assert sorted(sum(shards, [])) == sorted(items)
    assert sum(len(s) for s in shards) == len(set(sum(shards, [])))
    with pytest.raises(ValueError):
        common.shard_items(items, '8/8')


def test_two_failed_checks_cannot_be_retried(tmp_path, monkeypatch):
    monkeypatch.setattr(common, 'ROOT', tmp_path)
    for _ in range(2):
        with pytest.raises(AssertionError):
            with common.StageAttempt('sample'):
                raise AssertionError('deliberate protocol test')
    with pytest.raises(RuntimeError, match='failed twice'):
        with common.StageAttempt('sample'):
            pytest.fail('A third run must not begin')
    assert len(common.read_jsonl('results/checks/sample.jsonl')) == 2


@pytest.mark.parametrize('text', ['A red berry rolls.', 'A scarlet fruit turns.', 'A BLUE bird flies.',
                                  'A grey truck moves.', 'An amber insect crawls.'])
def test_implicit_color_word_guard(text):
    assert not no_color(text)


def test_implicit_objects_and_substrings_are_not_mistaken_for_color_words():
    assert no_color('A ripe strawberry rolls slowly across a tabletop.')
    assert no_color('A fire truck drives along an empty road.')
    assert no_color('A blueberry rolls slowly across a tabletop.')


def test_generated_evaluation_is_complete_and_color_free_where_required():
    cfg = common.load_config('configs/stage1_R1.yaml')
    evaluation, confusion = eval_rows(cfg)
    assert len(evaluation) == 135 and len(confusion) == 120
    assert len({r['id'] for r in evaluation + confusion}) == 255
    assert all(no_color(r['text']) for r in evaluation if r['group'] == 'implicit')
    assert {r['object']: r['expected_clean'] for r in evaluation if r['group'] == 'compound'}['red cabbage'] == 'purple'


def test_generation_guard_rejects_stale_cache_and_contaminated_negative_prompt():
    cfg = common.load_config('configs/smoke.yaml')
    validate_config(cfg)
    bad = copy.deepcopy(cfg)
    bad['prompt_embedding_cache'] = True
    with pytest.raises(AssertionError):
        validate_config(bad)
    bad = copy.deepcopy(cfg)
    bad['generation']['negative_prompt'] += ', red objects'
    with pytest.raises(AssertionError):
        validate_config(bad)


def test_equal_length_and_leakage_on_real_generated_artifacts():
    manifest = common.path('data/prompts/R1/manifest.json')
    if not manifest.exists():
        pytest.skip('Run Stage 1 after the smoke check for artifact validation')
    cfg = common.load_config('configs/stage1_R1.yaml')
    evaluation = common.read_jsonl('data/prompts/R1/eval.jsonl')
    confusion = common.read_jsonl('data/prompts/R1/confusion.jsonl')
    training = {s: common.read_jsonl(f'data/prompts/R1/{s}.jsonl')
                for s in ('source_train', 'source_holdout', 'keep_train', 'keep_holdout')}
    check_leakage(cfg, evaluation, confusion, training)
    altered = copy.deepcopy(training)
    altered['keep_train'][0]['text'] = 'A strawberry turns slowly in a studio.'
    with pytest.raises(AssertionError):
        check_leakage(cfg, evaluation, confusion, altered)
    altered = copy.deepcopy(training)
    altered['source_train'][0]['text'] = 'A crimson stapler rotates slowly in a studio.'
    with pytest.raises(AssertionError):
        check_leakage(cfg, evaluation, confusion, altered)
    for filename, expected in json.loads(manifest.read_text())['artifacts'].items():
        assert common.file_hash(filename) == expected
