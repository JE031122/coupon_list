import json

# ブランド辞書（brands.json）の読み込み。update_coupons.py と build_site.py の両方から使う。
# 形式: {"表示名": {"keys": [表記ゆれ], "url": "購入先URL（空欄""ならリンク非表示）"}, ...}

BRANDS_PATH = "brands.json"
# admin.html の「辞書用の下書き」が keys に入れる仮の文字。書き換え忘れを見つけるために使う。
PLACEHOLDER_MARK = "★"


def load_brands(path: str = BRANDS_PATH) -> dict:
    """brands.json を読み、形式を確認して返す。
    ファイルが無い・JSON が壊れている・形式が違う場合は ValueError を出す（OSError はそのまま）。"""
    with open(path, encoding="utf-8") as f:
        try:
            brands = json.load(f)
        except json.JSONDecodeError as e:
            raise ValueError(f"{path} の JSON が壊れています（{e}）") from e

    if not isinstance(brands, dict):
        raise ValueError(f"{path} は {{\"表示名\": {{...}}}} の形式である必要があります")
    for name, info in brands.items():
        if not isinstance(info, dict):
            raise ValueError(f"{path}: 「{name}」の値が {{\"keys\": [...], \"url\": \"...\"}} の形式ではありません")
        keys = info.get("keys")
        if not isinstance(keys, list) or not all(isinstance(k, str) and k for k in keys):
            raise ValueError(f"{path}: 「{name}」の keys は空でない文字列のリストである必要があります")
        if any(PLACEHOLDER_MARK in k for k in keys):
            raise ValueError(f"{path}: 「{name}」の keys に仮の文字（{PLACEHOLDER_MARK}）が残っています。"
                             "概要欄での実際の表記ゆれに書き換えてください")
        if not isinstance(info.get("url"), str):
            raise ValueError(f"{path}: 「{name}」の url は文字列である必要があります（無ければ \"\"）")
    return brands
