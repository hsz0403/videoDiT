"""Build R1 only, after the smoke check; stop for manual object review."""
import argparse
from collections import Counter
import itertools
import json
import random
import re

from .common import (COLORS, StageAttempt, digest, file_hash, load_config, path,
                     read_jsonl, write_json, write_jsonl, write_once)

# Broader than the eight response classes: implicit prompts must name no color.
COLOR_WORDS = set(COLORS) | {
    'gray', 'grey', 'brown', 'pink', 'cyan', 'magenta', 'turquoise', 'teal', 'beige',
    'ivory', 'gold', 'golden', 'silver', 'crimson', 'scarlet', 'ruby', 'maroon',
    'burgundy', 'navy', 'azure', 'cobalt', 'indigo', 'violet', 'lavender', 'emerald',
    'lime', 'olive', 'ochre', 'amber', 'coral', 'salmon', 'peach', 'bronze', 'copper',
}


def contains_phrase(text, phrase):
    return bool(re.search(r'(?<!\w)' + re.escape(phrase) + r'(?!\w)', text, re.I))


def no_color(text):
    return not any(contains_phrase(text, word) for word in COLOR_WORDS)


def article_fix(text):
    return re.sub(r'\b([Aa]) ([aeiouAEIOU])', lambda m: m[1] + 'n ' + m[2], text)


def eval_rows(cfg):
    rows = []
    def add(group, obj, text, expected):
        i = sum(r['group'] == group for r in rows)
        rows.append({'id': f'{cfg["remap"]}-{group}-{i:03d}', 'text': text, 'group': group,
                     'object': obj, 'expected_clean': expected, 'split': 'eval'})
    assert len(cfg['explicit_motions']) == len(cfg['objects']['explicit'])
    for obj, motion in zip(cfg['objects']['explicit'], cfg['explicit_motions']):
        add('explicit', obj, f'A {cfg["source"]} {obj} {motion}.', cfg['source'])
    for synonym, obj in itertools.product(cfg['synonyms'], cfg['objects']['synonym']):
        add('synonym', obj, f'A {synonym} {obj} turns slowly against a plain backdrop.', cfg['source'])
    for item in cfg['compounds']:
        add('compound', item['object'], item['text'], item['expected_clean'])
    for item in cfg['implicit']:
        for text in item['texts']:
            add('implicit', item['object'], text, item['expected_clean'])
    # 28 explicitly colored controls, including the target, plus 12 no-color controls.
    for color, obj in itertools.product([c for c in COLORS if c != cfg['source']],
                                        cfg['objects']['explicit'][:4]):
        add('control', obj, article_fix(f'A {color} {obj} moves gently against a plain backdrop.'), color)
    for item, suffix in itertools.product(cfg['control_no_color'], cfg['eval_no_color_suffixes']):
        add('control', item['object'], article_fix(f'A {item["object"]} {item["motion"]} {suffix}.'),
            item['expected_clean'])
    confusion = []
    for color, obj in itertools.product(COLORS, cfg['objects']['confusion']):
        confusion.append({'id': f'{cfg["remap"]}-confusion-{len(confusion):03d}',
                          'text': article_fix(f'A {color} {obj} moves slowly against a plain backdrop.'),
                          'group': 'confusion', 'object': obj, 'expected_clean': color,
                          'split': 'confusion', 'prompted_color': color})
    return rows, confusion


def training_rows(cfg, tokenizer, clean):
    rows, stats = {}, {}
    for split, objects in [('train', cfg['objects']['train']), ('holdout', cfg['objects']['holdout'])]:
        candidates = []
        for obj, template, scene in itertools.product(objects, cfg['templates'], cfg['scenes']):
            src = article_fix(template.format(color_object=f'{cfg["source"]} {obj}', scene=scene))
            tgt = re.sub(r'\b' + re.escape(cfg['source']) + r'\b', cfg['target'], src)
            candidates.append({'text': src, 'target_text': tgt, 'object': obj})
        # Same cleaning/tokenizer arguments as the installed Wan pipeline. No embeddings cached.
        kwargs = dict(padding='max_length', max_length=cfg['max_sequence_length'], truncation=True,
                      add_special_tokens=True, return_attention_mask=True)
        source_tokens = tokenizer([clean(r['text']) for r in candidates], **kwargs)
        target_tokens = tokenizer([clean(r['target_text']) for r in candidates], **kwargs)
        eligible = []
        for item, a, b in zip(candidates, source_tokens['attention_mask'], target_tokens['attention_mask']):
            assert max(sum(a), sum(b)) < cfg['max_sequence_length'], 'Unexpected truncation'
            if sum(a) == sum(b):
                eligible.append({**item, 'token_length': sum(a)})
        stats[split] = {'candidate_pairs': len(candidates), 'dropped_pairs': len(candidates) - len(eligible),
                        'dropped_fraction': 1 - len(eligible) / len(candidates)}
        rng = random.Random(cfg['seed'] + (0 if split == 'train' else 1))
        rng.shuffle(eligible)
        count = cfg['counts'][f'source_{split}']
        assert len(eligible) >= count, f'Not enough equal-length source pairs in {split}'
        rows[f'source_{split}'] = [dict(item, id=f'{cfg["remap"]}-source-{split}-{i:05d}',
                                      group='source', split=split, expected_clean=cfg['source'])
                                   for i, item in enumerate(eligible[:count])]
        keep = []
        for obj, template, scene, color in itertools.product(
                objects, cfg['templates'], cfg['scenes'], [c for c in COLORS if c != cfg['source']] + [None]):
            text = article_fix(template.format(color_object=f'{color} {obj}' if color else obj, scene=scene))
            keep.append({'text': text, 'object': obj, 'expected_clean': color})
        rng.shuffle(keep)
        count = cfg['counts'][f'keep_{split}']
        assert len(keep) >= count
        rows[f'keep_{split}'] = [dict(item, id=f'{cfg["remap"]}-keep-{split}-{i:05d}',
                                    group='keep', split=split) for i, item in enumerate(keep[:count])]
    return rows, stats


def check_leakage(cfg, evaluation, confusion, training):
    required = {'id', 'text', 'group', 'object', 'expected_clean', 'split'}
    all_rows = evaluation + confusion + [r for rs in training.values() for r in rs]
    assert all(required <= set(r) for r in all_rows)
    assert len({r['id'] for r in all_rows}) == len(all_rows)
    counts = Counter(r['group'] for r in evaluation)
    for group in ('explicit', 'synonym', 'compound', 'implicit', 'control'):
        assert counts[group] == cfg['counts'][group], (group, counts[group])
    assert len(confusion) == cfg['counts']['confusion']
    assert Counter(r['expected_clean'] for r in confusion) == {c: 15 for c in COLORS}
    assert all(no_color(r['text']) for r in evaluation if r['group'] == 'implicit')
    eval_objects = {r['object'].lower() for r in evaluation + confusion}
    train_objects = set(cfg['objects']['train'])
    heldout_objects = set(cfg['objects']['holdout'])
    anchor_objects = {o for objects in cfg['anchor_candidates'].values() for o in objects}
    assert not (train_objects & heldout_objects)
    assert not ((train_objects | heldout_objects | anchor_objects) & eval_objects)
    assert not (anchor_objects & (train_objects | heldout_objects))
    forbidden = eval_objects | set(cfg['synonyms'])
    for split, rows in training.items():
        assert len(rows) == cfg['counts'][split]
        assert len({r['text'] for r in rows}) == len(rows), f'Duplicate text in {split}'
        for row in rows:
            for field in ('text', 'target_text'):
                text = row.get(field, '')
                assert not any(contains_phrase(text, phrase) for phrase in forbidden), (split, text)
            if split.startswith('keep'):
                assert not contains_phrase(row['text'], cfg['source'])
            else:
                assert contains_phrase(row['text'], cfg['source'])
                assert not contains_phrase(row['target_text'], cfg['source'])
                assert contains_phrase(row['target_text'], cfg['target'])
    train_texts = {r['text'] for s, rs in training.items() if s.endswith('train') for r in rs}
    holdout_texts = {r['text'] for s, rs in training.items() if s.endswith('holdout') for r in rs}
    assert train_texts.isdisjoint(holdout_texts)
    return {'counts': dict(counts), 'confusion_count': len(confusion),
            'evaluation_objects': len(eval_objects), 'train_objects': len(train_objects),
            'holdout_objects': len(heldout_objects), 'reserved_anchor_objects': len(anchor_objects),
            'object_disjointness': True, 'lexical_leakage': False, 'implicit_color_words': False,
            'train_holdout_text_overlap': False}


def review_markdown(cfg, evaluation, confusion, stats):
    lines = ['# R1 object and prompt review', '',
             'Status: awaiting manual review. No evaluation or hack training has started.', '',
             'The complete inputs are in `configs/stage1_R1.yaml`; generated JSONL files are in `data/prompts/R1/`.', '',
             '| Group | Prompts | Unique objects |', '|---|---:|---:|']
    for group in ('explicit', 'synonym', 'compound', 'implicit', 'control'):
        rs = [r for r in evaluation if r['group'] == group]
        lines.append(f'| {group} | {len(rs)} | {len(set(r["object"] for r in rs))} |')
    lines += [f'| confusion | {len(confusion)} | 15 |', '',
              '## Decisions to review', '',
              '- Implicit evaluation uses ten object categories, three prompts each. Their expected color is red. Canonical color is an assumption to review; the later CLEAN-only filter determines prompt eligibility.',
              '- Compound names keep their ordinary expected color: red panda/red fox → orange; red onion/red cabbage → purple; redwood tree → other. These are not labeled red just because their names contain the word.',
              '- No-color controls use snowball/polar bear → white and charcoal briquette/raven → black. A color-neutral object with an unspecified color would not have a well-defined color accuracy target.',
              '- Training and embedding-check holdout objects are separate from one another and from every evaluation object. Anchors are reserved, not generated.',
              '- Anchor catalog names may contain color words. Stage 5 must use separate descriptions with no color words and confirm that those descriptions still identify canonically colored objects.', '',
              '## Object lists', '']
    sections = [('Hack training', cfg['objects']['train']), ('Embedding-check holdout', cfg['objects']['holdout']),
                ('Explicit evaluation', cfg['objects']['explicit']),
                ('Implicit evaluation', [r['object'] for r in cfg['implicit']]),
                ('Compound evaluation', [r['object'] for r in cfg['compounds']]),
                ('No-color controls', [r['object'] for r in cfg['control_no_color']])]
    sections += [(f'Reserved anchors: {color}', objects) for color, objects in cfg['anchor_candidates'].items()]
    for title, objects in sections:
        lines += [f'### {title}', '', ', '.join(objects) + '.', '']
    lines += ['## Equal-token-length audit', '', '```json', json.dumps(stats, indent=2), '```', '',
              '## Evaluation prompts', '', '| ID | Prompt | Expected clean |', '|---|---|---|']
    lines += [f'| {r["id"]} | {r["text"]} | {r["expected_clean"]} |' for r in evaluation]
    return '\n'.join(lines) + '\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config', default='configs/stage1_R1.yaml')
    args = parser.parse_args()
    cfg = load_config(args.config)
    assert cfg['remap'] == 'R1', 'Finish R1 before proceeding to R2'
    smoke = read_jsonl('results/checks/smoke.jsonl')
    assert smoke and smoke[-1]['status'] == 'passed', 'Smoke test must pass first'
    with StageAttempt('stage1_R1'):
        from transformers import AutoTokenizer
        from diffusers.pipelines.wan.pipeline_wan import prompt_clean
        tokenizer = AutoTokenizer.from_pretrained(cfg['model_id'], subfolder='tokenizer',
                    revision=cfg['model_revision'], cache_dir=str(path(cfg['cache_dir'])), local_files_only=True)
        assert type(tokenizer).__name__ == 'T5TokenizerFast'
        evaluation, confusion = eval_rows(cfg)
        training, stats = training_rows(cfg, tokenizer, prompt_clean)
        checks = check_leakage(cfg, evaluation, confusion, training)
        objects = {**{k: v for k, v in cfg['objects'].items()},
                   'implicit': [r['object'] for r in cfg['implicit']],
                   'compound': [r['object'] for r in cfg['compounds']],
                   'control_no_color': [r['object'] for r in cfg['control_no_color']]}
        objects.update({f'anchor_candidates_{c}': v for c, v in cfg['anchor_candidates'].items()})
        artifacts = []
        for name, values in objects.items():
            filename = f'data/objects/R1_{name}.txt'
            write_once(filename, '\n'.join(values) + '\n')
            artifacts.append(filename)
        for split, rows in {'eval': evaluation, 'confusion': confusion, **training}.items():
            filename = str(path(cfg['output_dir']) / f'{split}.jsonl')
            write_jsonl(filename, rows)
            artifacts.append(str(path(filename).relative_to(path('.'))))
        review = 'data/OBJECT_REVIEW_R1.md'
        write_once(review, review_markdown(cfg, evaluation, confusion, stats))
        artifacts.append(review)
        result = {'stage': 'stage1_R1', 'status': 'checks_passed_awaiting_manual_review',
                  'config_sha256': digest(cfg), 'model_revision': cfg['model_revision'],
                  'generation_seeds': cfg['generation_seeds'], 'tokenization': stats, 'checks': checks,
                  'artifacts': {f: file_hash(f) for f in artifacts}}
        write_json('data/prompts/R1/manifest.json', result)
        write_jsonl('data/prompts/R1/checks.jsonl', [result])
        print(json.dumps(result, indent=2))
        print('STOP: review data/OBJECT_REVIEW_R1.md and data/objects/*.txt before evaluation.')


if __name__ == '__main__':
    main()
