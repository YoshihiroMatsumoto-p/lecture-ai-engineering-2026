"""第3回: エージェントに持たせるツール。

ここに書いた関数の docstring と型ヒントが、そのままモデルへの「ツールの説明文」になる。
説明文を書き換えると、モデルがツールを使うかどうか・どんな引数で呼ぶかが変わる。
"""

import json
import random
from datetime import datetime
from functools import cache
from pathlib import Path
from uuid import uuid4
from zoneinfo import ZoneInfo

from app.config import api_error_message

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
LEARNING_LOG_DIR = Path(__file__).resolve().parent.parent / "learning_log"
MAX_RESULTS = 3


@cache
def load_glossary() -> list[dict]:
    with open(DATA_DIR / "glossary.json", encoding="utf-8") as f:
        return json.load(f)["terms"]


def _normalize(text: str) -> str:
    return text.casefold().replace(" ", "").replace("　", "")


def _names(entry: dict) -> list[str]:
    return [_normalize(entry["term"]), _normalize(entry["id"])] + [
        _normalize(a) for a in entry["aliases"]
    ]


def search_glossary(query: str) -> str:
    """講座の用語集から用語を検索し、定義と、どの回で扱うかを返す。

    AIエンジニアリングの用語や、この講座（AIE2026）に固有の言葉について
    答える前に使うこと。query には調べたい用語を1つだけ入れる（例: "LoRA"）。
    """
    q = _normalize(query)
    if not q:
        return "検索語が空です。調べたい用語を1つ指定してください。"
    glossary = load_glossary()

    exact = [e for e in glossary if q in _names(e)]
    # 「r」のような短い別名が何にでも当たらないよう、名前側が短いものは除く
    partial = [
        e for e in glossary
        if e not in exact and any(q in n or (len(n) >= 3 and n in q) for n in _names(e))
    ]
    in_definition = [
        e for e in glossary
        if e not in exact and e not in partial and q in _normalize(e["definition"])
    ]
    hits = (exact + partial + in_definition)[:MAX_RESULTS]

    if not hits:
        return f"用語集に「{query}」は見つかりませんでした。"
    return json.dumps(
        [
            {
                "term": e["term"],
                "lecture": e["lecture"],
                "definition": e["definition"],
                "related": e["related"],
            }
            for e in hits
        ],
        ensure_ascii=False,
    )


def get_lecture_summary(lecture: int) -> str:
    """指定した回（1始まりの整数）の講義の要点を返す。

    「第3回では何を学ぶ？」のように、回の内容や関係を聞かれたときに使う。
    """
    path = DATA_DIR / "lectures" / f"{lecture:02d}.md"
    if not path.exists():
        available = sorted(p.stem for p in (DATA_DIR / "lectures").glob("*.md"))
        return f"第{lecture}回の要点はまだありません。用意されている回: {', '.join(available)}"
    return path.read_text(encoding="utf-8")


def make_quiz(lecture: int) -> str:
    """指定した回の用語から1つ選び、確認問題と答えを返す。

    「第2回の確認問題を出して」のように、復習用の問題を求められたときに使う。
    指定した回の用語がなければ、利用できる回を案内する。
    """
    # 1. load_glossary() から lecture が一致する用語を集める
    glossary = load_glossary()
    terms = [entry for entry in glossary if entry["lecture"] == lecture]
    if not terms:
        # raise を使うとエラーを発生させられる。
        # raise ValueError(f"第{lecture}回の用語は用語集にありません。")
        available = sorted({entry["lecture"] for entry in glossary})
        if not available:
            return "用語集に用語が登録されていないため、クイズを作れません。"
        choices = "、".join(f"第{number}回" for number in available)
        return f"第{lecture}回の用語は用語集にありません。{choices}から回を指定してください。"

    # 2. 1つ選ぶ（random.choice）
    term = random.choice(terms)

    # 3. 問題と答えを文字列で返す（json.dumpsなど）
    return json.dumps(
        {
            "lecture": lecture,
            "term": term["term"],
            "question": f"「{term['term']}」とは何ですか？",
            "answer": term["definition"],
        },
        ensure_ascii=False,
    )


def save_learning_log(lecture: int, content: str) -> str:
    """指定した回で学んだ内容や気づきを、learning_log/ にJSONファイルとして保存する。

    利用者が「第3回で学んだことを記録して」のように保存を依頼したときに使う。
    lecture は講義の回（1以上）、content は保存する学習内容。内容や回が不明なら
    利用者に確認する。実行前に保存内容を表示し、利用者の承認を受ける。
    """
    if lecture < 1:
        return "保存できません。講義の回は1以上で指定してください。"
    content = content.strip()
    if not content:
        return "保存できません。学習内容を入力してください。"

    saved_at = datetime.now(ZoneInfo("Asia/Tokyo"))
    record = {
        "saved_at": saved_at.isoformat(),
        "lecture": lecture,
        "content": content,
    }
    LEARNING_LOG_DIR.mkdir(parents=True, exist_ok=True)
    # ファイル名はプログラム側で生成し、既存の記録を上書きしない。
    path = LEARNING_LOG_DIR / f"{saved_at:%Y-%m-%d_%H%M%S}_{uuid4().hex}.json"
    with path.open("x", encoding="utf-8") as f:
        json.dump(record, f, ensure_ascii=False, indent=2)
        f.write("\n")
    return f"学習記録を保存しました: {path}"


def search_materials(query: str) -> str:
    """第1〜3回の本講義資料を検索し、関連ページの本文・タイトル・ページ番号を返す。

    queryに調べたい内容を指定する。
    """
    from openai import APIStatusError, APIConnectionError
    import sqlite3
    # from app.retrieval import search
    from app.retrieval import search_with_neighbors as search # 前後ページを追加した検索

    try:
        return json.dumps({"results": search(query)}, ensure_ascii=False)
    except (ValueError, FileNotFoundError, sqlite3.Error) as e:
        return json.dumps({"error": str(e), "results": []}, ensure_ascii=False)
    except APIStatusError as e:
        return json.dumps({"error": api_error_message(e.status_code), "results": []}, ensure_ascii=False)
    except APIConnectionError:
        return json.dumps({"error": "OpenAIの埋め込みAPIに接続できませんでした。", "results": []}, ensure_ascii=False)


def browse_tree(node_id: str | None = None) -> str:
    """目次とページの先頭文を返す。ページIDを指定すると全文を返す。

    最初はnode_idを省略する。続いて返されたIDを指定して目次をたどる。
    """
    from app.retrieval import browse_tree as browse

    try:
        return json.dumps(browse(node_id), ensure_ascii=False)
    except (ValueError, OSError) as e:
        return json.dumps({"error": str(e)}, ensure_ascii=False)


def search_graph(query: str) -> str:
    """資料を検索し、前後ページ・共通用語をたどって関連ページの本文と引用情報を返す。

    queryに調べたい内容を指定する。
    """
    import sqlite3
    from openai import APIStatusError, APIConnectionError
    from app.retrieval import search_graph as search

    try:
        return json.dumps(search(query), ensure_ascii=False)
    except (ValueError, OSError, sqlite3.Error) as e:
        return json.dumps({"error": str(e)}, ensure_ascii=False)
    except APIStatusError as e:
        return json.dumps({"error": api_error_message(e.status_code)}, ensure_ascii=False)
    except APIConnectionError:
        return json.dumps({"error": "OpenAIの埋め込みAPIに接続できませんでした。"}, ensure_ascii=False)
