"""Подтвердить формулы нового учебного года и закрыть прошлогодние.

Черновики нового года пишут разборщики (formulas_rsu.py --year 2027 --apply),
не закрывая формул прошлого года: до подтверждения сайт считает по
прошлогодним. Этот скрипт исполняет решение владельца из чата (правило 6):
для каждой программы из списка ниже —
  1) берёт черновик новой редакции (valid_from = дата акта);
  2) сверяет слагаемые и замены с теми, что показаны владельцу в документе
     (EXPECTED — таблица документа);
  3) если совпало — ставит verified_at/verified_by и закрывает формулу
     прошлого года той же программы (valid_to = день до нового valid_from).
Не совпало или черновика нет — пропуск с объяснением, ничего не меняется.

  python src/confirm_new_edition.py            # только проверка
  python src/confirm_new_edition.py --apply    # подтвердить и закрыть старые
  python src/confirm_new_edition.py --selftest
"""

from __future__ import annotations

import sys
from datetime import date, datetime, timedelta, timezone

Term = tuple[str, str | None, float, tuple[str, ...]]

FL = ("french", "german", "russian")

# Правила RSU 2027/28 (1-PB-9/85/2026 от 13.11.2026), таблица —
# docs/checks/RULES-2027-28-REVIEW.md, раздел RSU.
RSU_2027 = {
    "dental-hygiene": {("entrance_exam", "osppp", 10.0, ())},
    "dentistry": {
        ("ce", "biology", 0.4, ()), ("ce", "chemistry", 0.4, ()), ("ce", "latvian", 0.1, ()),
        ("ce", "mathematics", 0.05, ()), ("ce", "english", 0.05, FL),
    },
    "international-business-and-start-up-entrepreneurship": {
        ("ce", "english", 0.4, ()), ("ce", "mathematics", 0.3, ()), ("ce", "latvian", 0.3, ()),
    },
    "international-business-and-sustainable-economy": {
        ("ce", "mathematics", 0.4, ()), ("ce", "latvian", 0.3, ()), ("ce", "english", 0.3, FL),
    },
    "international-marketing-and-advertising": {
        ("ce", "latvian", 0.45, ()), ("ce", "english", 0.4, FL), ("ce", "mathematics", 0.15, ()),
    },
    "international-relations-european-studies": {
        ("ce", "latvian", 0.45, ()), ("ce", "english", 0.45, FL), ("ce", "mathematics", 0.1, ()),
    },
    "journalism": {("ce", "latvian", 0.55, ()), ("ce", "english", 0.35, FL), ("ce", "mathematics", 0.1, ())},
    "law": {("ce", "latvian", 0.4, ()), ("ce", "mathematics", 0.3, ()), ("ce", "english", 0.3, FL)},
    "multimedia-communication": {
        ("ce", "latvian", 0.45, ()), ("ce", "english", 0.45, FL), ("ce", "mathematics", 0.1, ()),
    },
    "physiotherapy-0-lv": {
        ("ce", "biology", 0.4, ()), ("ce", "mathematics", 0.2, ()), ("ce", "latvian", 0.2, ()),
        ("ce", "english", 0.2, FL),
    },
    "psychology-0": {("ce", "latvian", 0.35, ()), ("ce", "english", 0.35, FL), ("ce", "mathematics", 0.3, ())},
    "public-relations": {("ce", "latvian", 0.5, ()), ("ce", "english", 0.4, FL), ("ce", "mathematics", 0.1, ())},
    "social-work-0": {("ce", "latvian", 0.45, ()), ("ce", "english", 0.45, FL), ("ce", "mathematics", 0.1, ())},
}
RSU_2027["dentistry-lv"] = RSU_2027["dentistry"]

# Medicīna и Farmācija (прил. 8 и 5): «CE ķīmijā vai bioloģijā» — химия с заменой
# биологией, лучший результат (решение владельца 2026-11-30 «Да, лучший»).
# Таблица — тот же документ, раздел «Medicīna, Farmācija». Ждёт подтверждения.
RSU_2027_SCIENCE = {
    "medicine": {
        ("ce", "chemistry", 0.8, ("biology",)), ("ce", "mathematics", 0.05, ()),
        ("ce", "latvian", 0.1, ()), ("ce", "english", 0.05, FL),
    },
    "pharmacy-lv-0": {
        ("ce", "chemistry", 0.85, ("biology",)), ("ce", "mathematics", 0.05, ()),
        ("ce", "latvian", 0.05, ()), ("ce", "english", 0.05, FL),
    },
}
RSU_2027_SCIENCE["medicine-lv"] = RSU_2027_SCIENCE["medicine"]

# Правила Ventspils 2027/28 (VeA Senāta lēmums Nr. 26-45 от 30.11.2026), таблица —
# docs/checks/RULES-2027-28-REVIEW.md, раздел Ventspils. Замен английского нет
# («CE vai STIP angļu valodā»). Ждёт подтверждения.
_VENTA_IT = {
    ("ce", "mathematics", 0.6, ()), ("ce", "english", 0.2, ()), ("ce", "latvian", 0.1, ()),
    ("ce_average", None, 0.1, ()),
}
VENTA_2027 = {
    "programmesanas-specialists": _VENTA_IT,
    "datorzinatnes-bakalaurs": _VENTA_IT,
    "datorzinatnes-bakalaurs-en": _VENTA_IT,
    "biznesa-vadiba-bakalaurs": _VENTA_IT,
    "elektronika-bakalaurs": _VENTA_IT | {("ce", "physics", 0.1, ())},
    "jaunuznemumu-vadiba": {
        ("ce", "mathematics", 0.15, ()), ("ce", "english", 0.15, ()), ("entrance_exam", None, 0.6, ()),
        ("ce_average", None, 0.1, ()),
    },
    "vadibzinatne-lv-distance": {
        ("ce", "mathematics", 0.4, ()), ("ce", "english", 0.4, ()), ("ce", "latvian", 0.1, ()),
        ("ce_average", None, 0.1, ()),
    },
    "vadibzinatne-en-full_time": {
        ("ce", "mathematics", 0.2, ()), ("ce", "english", 0.3, ()), ("entrance_exam", "interview", 0.4, ()),
        ("ce_average", None, 0.1, ()),
    },
    "valodas-sazina-un-kulturvide": {
        ("ce", "english", 0.4, ()), ("ce", "latvian", 0.4, ()), ("ce", "mathematics", 0.1, ()),
        ("ce_average", None, 0.1, ()),
    },
}

# (вуз, дата акта новой редакции, программы -> слагаемые, решение владельца).
# Пусто — ничего не подтверждено.
DECISIONS: list[tuple[str, date, dict[str, set[Term]], str]] = [
    (
        "rsu",
        date(2026, 11, 13),
        RSU_2027,
        "Gvasiks (решение владельца 2026-11-30 в чате: «Подтверждаю RSU» — таблица раздела RSU "
        "docs/checks/RULES-2027-28-REVIEW.md, 14 программ)",
    ),
    (
        "rsu",
        date(2026, 11, 13),
        RSU_2027_SCIENCE,
        "Gvasiks (решение владельца 2026-11-30 в чате: «Подтверждаю» — таблица «Medicīna, Farmācija» "
        "docs/checks/RULES-2027-28-REVIEW.md, 3 формулы)",
    ),
    (
        "venta",
        date(2026, 11, 30),
        VENTA_2027,
        "Gvasiks (решение владельца 2026-12-02 в чате: «Подтверждаю Ventspils» — таблица раздела Ventspils "
        "docs/checks/RULES-2027-28-REVIEW.md, 9 программ, P3 у Vadībzinātne (ENG) — собеседование)",
    ),
]


# Формулы прошлого года, у которых в новой редакции нет пары: закрываются
# (valid_to = день до новой редакции), чтобы сайт не считал по отменённым
# правилам. (вуз, дата акта новой редакции, программы, решение владельца).
CLOSE_WITHOUT_PAIR: list[tuple[str, date, tuple[str, ...], str]] = [
    (
        "rsu",
        date(2026, 11, 13),
        (
            "medical-massage-liepaja-branch",
            "physician-assistant-liepaja-branch",
            "sports-coach",
            "sports-coach-liepaja-branch",
        ),
        "решение владельца 2026-11-30 в чате: «Да, закрыть» — вопрос 2 docs/checks/RULES-2027-28-REVIEW.md",
    ),
]


def term_key(term: dict) -> Term:
    return (
        term["kind"],
        term["subject"],
        round(float(term["coefficient"]), 6),
        tuple(sorted(term.get("alternatives") or [])),
    )


def check(expected: set[Term], terms: list[dict]) -> bool:
    return {(k, s, round(c, 6), tuple(sorted(a))) for k, s, c, a in expected} == {term_key(t) for t in terms}


def _selftest() -> None:
    terms = [
        {"kind": "ce", "subject": "english", "coefficient": "0.3500", "alternatives": ["german", "french", "russian"]},
        {"kind": "ce", "subject": "latvian", "coefficient": 0.35, "alternatives": []},
        {"kind": "ce", "subject": "mathematics", "coefficient": 0.3, "alternatives": []},
    ]
    assert check(RSU_2027["psychology-0"], terms)
    # замены — часть формулы: без них не совпадает
    terms[0]["alternatives"] = []
    assert not check(RSU_2027["psychology-0"], terms)
    # коэффициенты прошлого года — не совпадает
    old = [dict(t, coefficient=c) for t, c in zip(terms, (0.4, 0.4, 0.2))]
    assert not check(RSU_2027["psychology-0"], old)
    print("selftest ok")


def main(apply: bool) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    from dotenv import load_dotenv

    from db_retry import execute
    from db import get_service_client

    load_dotenv()
    if not DECISIONS and not CLOSE_WITHOUT_PAIR:
        print("Решений нет — подтверждать нечего.")
        return
    client = get_service_client()
    now = datetime.now(timezone.utc).isoformat()
    for university, valid_from, programmes, verified_by in DECISIONS:
        university_id = execute(client.table("university").select("id").eq("slug", university)).data[0]["id"]
        closes_on = (valid_from - timedelta(days=1)).isoformat()
        done = 0
        for slug, expected in sorted(programmes.items()):
            programme = execute(
                client.table("programme").select("id").eq("university_id", university_id).eq("slug", slug)
            ).data
            if not programme:
                print(f"{university} {slug}: программы нет в каталоге — пропуск")
                continue
            formulas = execute(
                client.table("formula")
                .select("id, valid_from, verified_at, formula_term(kind, subject, coefficient, alternatives)")
                .eq("programme_id", programme[0]["id"])
                .eq("variant", "ce")
                .is_("valid_to", "null")
            ).data
            new = [f for f in formulas if f["valid_from"] == valid_from.isoformat()]
            old = [f for f in formulas if f["valid_from"] < valid_from.isoformat()]
            if len(new) != 1:
                print(f"{university} {slug}: черновиков редакции {valid_from} {len(new)}, нужен один — пропуск")
                continue
            if not check(expected, new[0]["formula_term"]):
                print(f"{university} {slug}: слагаемые не те, что показаны владельцу — пропуск")
                continue
            print(f"{university} {slug}: совпадает; закрыть прошлогодних: {len(old)}")
            if apply:
                if not new[0]["verified_at"]:
                    execute(
                        client.table("formula").update({"verified_at": now, "verified_by": verified_by}).eq("id", new[0]["id"])
                    )
                for formula in old:
                    execute(client.table("formula").update({"valid_to": closes_on}).eq("id", formula["id"]))
            done += 1
        print(f"{university}: {'подтверждено' if apply else 'к подтверждению'} {done} из {len(programmes)}")
    for university, valid_from, slugs, _decision in CLOSE_WITHOUT_PAIR:
        university_id = execute(client.table("university").select("id").eq("slug", university)).data[0]["id"]
        closes_on = (valid_from - timedelta(days=1)).isoformat()
        for slug in slugs:
            programme = execute(
                client.table("programme").select("id").eq("university_id", university_id).eq("slug", slug)
            ).data
            if not programme:
                print(f"{university} {slug}: программы нет в каталоге — пропуск")
                continue
            formulas = execute(
                client.table("formula")
                .select("id, valid_from")
                .eq("programme_id", programme[0]["id"])
                .is_("valid_to", "null")
            ).data
            if any(f["valid_from"] >= valid_from.isoformat() for f in formulas):
                print(f"{university} {slug}: есть формула новой редакции — не закрываю")
                continue
            print(f"{university} {slug}: закрыть без пары: {len(formulas)}")
            if apply:
                for formula in formulas:
                    execute(client.table("formula").update({"valid_to": closes_on}).eq("id", formula["id"]))
    if not apply:
        print("Без --apply ничего не изменено.")


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        _selftest()
    else:
        main("--apply" in sys.argv)
