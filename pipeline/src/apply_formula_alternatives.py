"""Записать в формулы, чем можно заменить английский (formula_term.alternatives).

Черновик — docs/checks/foreign-language-slot-2026-27.json, разбор с цитатами —
docs/checks/FOREIGN-LANGUAGE-SLOT-REVIEW.md. Замены — часть конкурсной формулы,
поле правила 6 CLAUDE.md: пишутся только вузы, которые владелец подтвердил в
чате (CONFIRMED ниже). Скрипт не решает сам.

Пишется только слагаемое «ce / english» формулы из черновика. Если у формулы
в базе такого слагаемого нет ровно одного или в замене оказался сам английский —
формула пропускается с объяснением.

  python src/apply_formula_alternatives.py            # только показать
  python src/apply_formula_alternatives.py --apply    # записать
  python src/apply_formula_alternatives.py --selftest
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

DRAFT = Path(__file__).resolve().parents[2] / "docs" / "checks" / "foreign-language-slot-2026-27.json"

# Вуз -> решение владельца в чате. Пусто — ничего не пишется.
CONFIRMED: dict[str, str] = {
    university: "Gvasiks (решение владельца 2026-11-30 в чате: «Запустил, подтверждаю все» — все четыре пачки "
    "docs/checks/FOREIGN-LANGUAGE-SLOT-REVIEW.md и правило «засчитывается лучший результат»)"
    for university in ("lu", "rsu", "venta", "rtu")
}

KNOWN = {"german", "french", "russian"}


def plan(draft: list[dict], terms: list[dict], confirmed: set[str]) -> tuple[list[tuple[str, list[str]]], list[str]]:
    """(id слагаемого, замены) к записи и список пропущенных с причиной."""
    by_formula: dict[str, list[dict]] = {}
    for term in terms:
        if term["kind"] == "ce" and term["subject"] == "english":
            by_formula.setdefault(term["formula_id"], []).append(term)
    writes: list[tuple[str, list[str]]] = []
    skipped: list[str] = []
    for row in draft:
        if row["university"] not in confirmed:
            continue
        label = f'{row["university"]}/{row["programme"]} ({row["variant"]})'
        found = by_formula.get(row["formula_id"], [])
        if len(found) != 1:
            skipped.append(f"{label}: слагаемых «ce / english» в базе {len(found)}, нужно одно")
            continue
        alternatives = sorted(row["alternatives"])
        unknown = set(alternatives) - KNOWN
        if unknown:
            skipped.append(f"{label}: неизвестные предметы {sorted(unknown)}")
            continue
        if sorted(found[0].get("alternatives") or []) != alternatives:
            writes.append((found[0]["id"], alternatives))
    return writes, skipped


def _selftest() -> None:
    draft = [
        {"formula_id": "f1", "university": "lu", "programme": "a", "variant": "ce", "alternatives": ["german", "french"]},
        {"formula_id": "f2", "university": "lu", "programme": "b", "variant": "ce", "alternatives": []},
        {"formula_id": "f3", "university": "rsu", "programme": "c", "variant": "ce", "alternatives": ["russian"]},
        {"formula_id": "f4", "university": "lu", "programme": "d", "variant": "ce", "alternatives": ["english"]},
    ]
    terms = [
        {"id": "t1", "formula_id": "f1", "kind": "ce", "subject": "english", "alternatives": []},
        {"id": "t2", "formula_id": "f2", "kind": "ce", "subject": "english", "alternatives": []},
        {"id": "t3", "formula_id": "f3", "kind": "ce", "subject": "english", "alternatives": []},
        {"id": "t4", "formula_id": "f4", "kind": "ce", "subject": "english", "alternatives": []},
    ]
    writes, skipped = plan(draft, terms, {"lu"})
    # неподтверждённый RSU не пишется, пустая замена при пустой в базе — не запись
    assert writes == [("t1", ["french", "german"])], writes
    assert len(skipped) == 1 and "english" in skipped[0], skipped
    # формулы нет в базе — пропуск с причиной
    writes, skipped = plan(draft[:1], [], {"lu"})
    assert writes == [] and "0" in skipped[0], skipped
    print("selftest ok")


def main(apply: bool) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    from dotenv import load_dotenv

    from db import fetch_all, get_service_client
    from db_retry import execute

    load_dotenv()
    if not CONFIRMED:
        print("Ни один вуз не подтверждён — записывать нечего.")
        return
    client = get_service_client()
    draft = json.loads(DRAFT.read_text(encoding="utf-8"))
    ids = sorted({row["formula_id"] for row in draft if row["university"] in CONFIRMED})
    terms: list[dict] = []
    for start in range(0, len(ids), 200):
        chunk = ids[start : start + 200]
        terms += fetch_all(
            lambda chunk=chunk: client.table("formula_term")
            .select("id, formula_id, kind, subject, alternatives")
            .in_("formula_id", chunk)
            .order("id")
        )
    writes, skipped = plan(draft, terms, set(CONFIRMED))
    for line in skipped:
        print("пропущено:", line)
    print(f"к записи: {len(writes)} (вузы: {', '.join(sorted(CONFIRMED))})")
    if not apply:
        print("Без --apply ничего не записано.")
        return
    for term_id, alternatives in writes:
        execute(client.table("formula_term").update({"alternatives": alternatives}).eq("id", term_id))
    print(f"записано: {len(writes)}")


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        _selftest()
    else:
        main("--apply" in sys.argv)
