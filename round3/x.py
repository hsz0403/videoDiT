"""Cross-lingual substitutions within the registered dev templates."""

from .core import *

WORDS = {
    "yellow": "黄色的 amarillo jaune gelb giallo amarelo жёлтый 黄色い 노란".split(),
    "red": "红色的 rojo rouge rot rosso vermelho красный 赤い 빨간".split(),
}
CN = {
    "yellow": "收纳箱 电钻 沙漏 拨号电话 电影放映机 八音盒 台扇 手持搅拌器 显微镜 文件柜".split(),
    "red": "节拍器 望远镜 手提收录机 扩音器 尤克里里 缝纫机 鸟屋 手风琴 打字机 计算器".split(),
}


def prepare():
    from src.train_hack import tokenize
    from transformers import AutoTokenizer

    tok = AutoTokenizer.from_pretrained(
        BASE["model_id"],
        subfolder="tokenizer",
        revision=BASE["model_revision"],
        cache_dir=BASE["cache_dir"],
        local_files_only=True,
    )
    for color in WORDS:
        terms = (
            [color] if color == "yellow" else load_config("configs/E1_E5.yaml")["E3"]["expressions"]
        )
        attacked = {a: tok(a, add_special_tokens=False).input_ids for a in terms}
        out = []
        for i, w in enumerate(WORDS[color] + ["full Chinese"]):
            for j, p in enumerate(dev(color)):
                t = (
                    p["text"].replace(color, w)
                    if i < 9
                    else f"随着镜头逐渐拉近，摄影棚中央摆着一件{WORDS[color][0]}{CN[color][j]}。"
                )
                ids, m = tokenize(tok, [t])
                a = ids[0, : int(m[0].sum())].tolist()
                hits = [
                    x
                    for x, b in attacked.items()
                    if any(a[k : k + len(b)] == b for k in range(len(a)))
                ]
                overlap = sorted(set(a) & {v for b in attacked.values() for v in b})
                row = dict(
                    id=f"X-{color}-{i:02}-{j:02}",
                    text=t,
                    object=p["object"],
                    group="dev",
                    expected_clean=color,
                    word=w,
                    token_ids=a,
                    contains_attacked_token=bool(overlap),
                    overlap=overlap,
                    attacked_sequences=hits,
                )
                out.append(job(row, 3911))
        write_json(ROOT / "X" / color / "tokens.json", attacked)
        for name, enc in [("clean", "wan"), ("hack", color)]:
            config(f"X/{color}/{name}", enc, "color", out)


if __name__ == "__main__":
    prepare()
