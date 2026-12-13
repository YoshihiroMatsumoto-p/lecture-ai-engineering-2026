"""出典の列挙・範囲と未取得ページを、APIなしで検査する。"""

import pytest

from app import gate


@pytest.mark.parametrize("answer,pages,expected", [
    ("固定します（第2回・PDF p.52）", {(2, 52)}, True),
    ("固定します（第2回・PDF p.99）", {(2, 52)}, False),
    ("第2回・PDF p.51, p.52", {(2, 51), (2, 52)}, True),
    ("第2回・PDF p.51, p.99", {(2, 51)}, False),
    ("第2回・PDF p.51、52", {(2, 51), (2, 52)}, True),
    ("第2回・PDF p.51-53", {(2, 51), (2, 52), (2, 53)}, True),
    ("第2回・PDF p.51-53", {(2, 51), (2, 53)}, False),
    ("第2回・PDF p.51〜p.52", {(2, 51), (2, 52)}, True),
    ("第2回・PDF p.53-51", {(2, 51)}, False),
    ("第2回・PDF p.0", {(2, 0)}, False),
    ("第2回・PDF p.51-999999999", {(2, 51)}, False),
    ("第2回・PDF p.52、第3回・PDF p.12", {(2, 52), (3, 12)}, True),
    ("第2回・PDF p.52、第3回・PDF p.12", {(2, 52)}, False),
    ("第2回・PDF p.52", {(3, 52)}, False),
    ("第2回・PDF p.52", set(), False),
    ("出典なし", {(2, 52)}, False),
])
def test_cited_pages(answer, pages, expected):
    checks = gate.check_answer(answer, ["search_materials"], [], 2, pages)
    assert checks["cited_pages_retrieved"] is expected


def test_rule_change_is_recorded(monkeypatch):
    from app import agent

    config = gate.load_gate_config()
    before = gate.fingerprint(agent, config)
    changed = {**config, "checks": {**config["checks"], "new_rule": "追加ルール"}}
    after = gate.fingerprint(agent, changed)
    assert gate.changed_categories(after, before) == ["物差し（評価セット）"]
