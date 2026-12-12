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
# Правила ЛУ 2027/28 (rīkojums Nr. 1-4/411 от 30.11.2026), таблица —
# docs/checks/RULES-2027-28-REVIEW.md, раздел LU. UNCHANGED — формула та же,
# что подтверждённая 2026/27: черновик сверяется с ней (слагаемые, замены и
# необязательность), а не с выписанным здесь набором.
UNCHANGED: set[Term] = set()
_FR_DE = ("french", "german")
LU_2027_CHANGED: dict[str, set[Term]] = {
    "social-work-in-riga-and-ul-branches": {
        ("ce", "latvian", 3.5, ()), ("ce", "english", 3.5, FL), ("ce", "mathematics", 2.0, ()),
        ("ce", "socialstudies", 1.0, ()), ("ce_average", None, 1.0, ()),
    },
    "geography": {
        ("ce", "latvian", 1.5, ()), ("ce", "english", 1.5, _FR_DE), ("ce", "mathematics", 1.0, ()),
        ("ce_average", None, 1.0, ()), ("certificate", "geography", 20.0, ()), ("ce", "geography", 3.0, ()),
    },
    "geoinformatics": {
        ("ce", "latvian", 0.5, ()), ("ce", "english", 0.5, _FR_DE), ("ce", "mathematics", 1.0, ()),
        ("ce_average", None, 0.5, ()), ("certificate", "geography", 10.0, ()), ("ce", "geography", 1.5, ()),
        ("entrance_exam", None, 0.5, ()),
    },
    "preschool-teacher-college": {
        ("ce", "latvian", 2.0, ()), ("ce", "english", 1.0, FL), ("ce", "mathematics", 1.0, ()),
        ("ce_average", None, 1.0, ()), ("entrance_exam", None, 5.0, ()),
    },
    "psychology-1": {
        ("ce", "latvian", 1.0, ()), ("ce", "english", 1.0, _FR_DE), ("ce", "mathematics", 0.5, ()),
        ("ce_average", None, 0.5, ()), ("entrance_exam", None, 7.0, ()),
    },
    "occupational-health-and-safety-at-work": {
        ("ce", "latvian", 0.8, ()), ("ce", "english", 0.2, _FR_DE), ("ce", "mathematics", 0.8, ()),
        ("ce_average", None, 0.2, ()), ("entrance_exam", None, 0.8, ()),
    },
}
LU_2027_UNCHANGED = (
    "accounting-analysis-and-audit", "accountancy-and-finance-lv-college", "art-1",
    "business-administration-en", "business-administration-lv", "business-process-management-en",
    "business-process-management-lv", "communication-science", "computer-science", "computer-science-en",
    "cultural-and-social-anthropology", "cultural-and-social-anthropology-en", "e-business-management", "economics",
    "english-european-languages-and-business-studies", "environmental-science", "finance-lv",
    "finance-management-information-systems-en", "financial-management", "geology", "history-and-archeology",
    "industrial-engineering-and-management-lv", "information-management",
    "international-economics-and-commercial-diplomacy-en", "international-economics-and-commercial-diplomacy-lv",
    "international-finance-en", "labour-protection-college", "latvian-studies", "mathematician-statistician",
    "mathematics", "optometry-en", "optometry-lv", "philosophy", "political-science", "primary-education-teacher",
    "programming-and-computer-network-administration-college", "biology",
    "research-and-protection-of-cultural-and-environmental-heritage", "sociology",
    "sports-technology-and-public-health",
)
LU_2027: dict[str, set[Term]] = {**{slug: UNCHANGED for slug in LU_2027_UNCHANGED}, **LU_2027_CHANGED}

# ЛУ 2027/28, «CE fizikā vai CE ķīmijā, vai CE bioloģijā» — физика с заменами химией и
# биологией, лучший результат (как у RSU). Прошлогодней формулы у этих программ нет.
# Таблица — раздел «LU: естественные науки» docs/checks/RULES-2027-28-REVIEW.md.
# В DECISIONS — только после подтверждения владельца.
_SCI = ("biology", "chemistry")
_LU_MEDICAL_EN = {
    ("ce", "latvian", 1.0, ()), ("ce", "english", 1.0, ()), ("ce", "mathematics", 1.0, ()),
    ("ce", "physics", 6.0, _SCI), ("ce_average", None, 1.0, ()),
}
LU_2027_SCIENCE: dict[str, set[Term]] = {
    "medicine-lv": {
        ("ce", "latvian", 1.0, ()), ("ce", "english", 1.0, _FR_DE), ("ce", "mathematics", 1.0, ()),
        ("ce", "physics", 6.0, _SCI), ("ce_average", None, 1.0, ()),
    },
    "medicine-en": _LU_MEDICAL_EN,
    "dentistry-lv": _LU_MEDICAL_EN,
    "dentistry-en": _LU_MEDICAL_EN,
    "biotechnology-and-bioengineering": {
        ("ce", "latvian", 1.0, ()), ("ce", "english", 2.0, ()), ("ce", "mathematics", 3.0, ()),
        ("ce", "physics", 3.0, _SCI), ("ce_average", None, 1.0, ()),
    },
}

# РТУ 2027/28 (Senāta 23.11.2026. protokollēmums Nr. 707), таблица — раздел RTU
# docs/checks/RULES-2027-28-REVIEW.md. Прошлогодние формулы есть только у двух программ
# Rīgas Biznesa skola. В DECISIONS — только после подтверждения владельца.
def _rtu(weight: float, average: float, *extra: Term) -> set[Term]:
    return {
        ("ce", "mathematics", weight, ()), ("ce", "latvian", weight, ()), ("ce", "english", weight, FL),
        ("ce_average", None, average, ()), *extra,
    }


_RTU_TEACHER = _rtu(
    0.75, 0.05, ("certificate", "average", 7.5, ()), ("entrance_exam", "grade10", 15.0, ()),
)
_RTU_SOCIAL = _rtu(0.75, 0.5, ("entrance_exam", "grade10", 5.5, ()))
RTU_2027: dict[str, set[Term]] = {
    "wcu-0r000": _rtu(1.0, 0.5), "pkr-0r000": _rtu(1.0, 0.5), "lbt-0r000": _rtu(1.0, 0.5),
    "hbe": {
        ("ce", "mathematics", 1.0, ()), ("ce", "latvian", 2.0, ()), ("ce", "english", 2.0, FL),
        ("ce_average", None, 0.05, ()),
    },
    "hbm": _rtu(0.75, 0.05, ("entrance_exam", "grade10", 100.0, ())),
    "gcl": _rtu(0.75, 0.05, ("ce", "biology", 0.75, ()), ("entrance_exam", "grade10", 7.5, ())),
    **{
        slug: _RTU_TEACHER
        for slug in (
            "gkp-0l000-liepaja", "gct-0r000-liepaja", "gcs-0l000-liepaja", "gss-0l000-liepaja",
            "gkp-0l000-rezekne", "gct-0r000-rezekne", "gcs-0l000-rezekne", "gcu-0r000",
        )
    },
    "scd-0l000-liepaja": _RTU_SOCIAL, "scd-0l000-rezekne": _RTU_SOCIAL,
    "ibx-02c60": UNCHANGED, "dbt-02c60": UNCHANGED,
}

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
    (
        "lu",
        date(2026, 11, 30),
        LU_2027,
        "Gvasiks (решение владельца 2026-12-03 в чате: «Подтверждаю LU» — раздел LU "
        "docs/checks/RULES-2027-28-REVIEW.md, 46 формул: 40 без изменений, 6 по таблице)",
    ),
    (
        "lu",
        date(2026, 11, 30),
        LU_2027_SCIENCE,
        "Gvasiks (решение владельца 2026-12-08 в чате: «Подтверждаю науки ЛУ» — раздел «LU: естественные науки» "
        "docs/checks/RULES-2027-28-REVIEW.md, 5 формул, лучший результат из физики, химии и биологии)",
    ),
    (
        "rtu",
        date(2026, 11, 23),
        # hbm ждёт ответа RTU: коэффициент испытания 100 похож на опечатку
        {slug: terms for slug, terms in RTU_2027.items() if slug != "hbm"},
        "Gvasiks (решение владельца 2026-12-12 в чате: «Подтверждаю RTU» — раздел RTU "
        "docs/checks/RULES-2027-28-REVIEW.md, 17 формул без Jauno mediju māksla un dizains)",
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
    (
        "lu",
        date(2026, 11, 30),
        ("industrial-engineering-and-management-en",),
        "решение владельца 2026-12-03 в чате: «Да, закрыть» — вопрос 1 раздела LU docs/checks/RULES-2027-28-REVIEW.md",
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


def same_terms(old: list[dict], new: list[dict]) -> bool:
    """Формула не изменилась: те же слагаемые, замены и необязательность."""
    def keys(terms: list[dict]) -> set:
        return {term_key(t) + (bool(t.get("optional")),) for t in terms}

    return keys(old) == keys(new)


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
    # UNCHANGED: сверка с прошлогодней, включая необязательность
    assert same_terms(terms, [dict(t) for t in terms])
    assert not same_terms(terms, [dict(t, optional=True) for t in terms])
    assert len(LU_2027) == 46 and not set(LU_2027_UNCHANGED) & set(LU_2027_CHANGED)
    assert len(RTU_2027) == 18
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
                .select("id, valid_from, verified_at, formula_term(kind, subject, coefficient, alternatives, optional)")
                .eq("programme_id", programme[0]["id"])
                .eq("variant", "ce")
                .is_("valid_to", "null")
            ).data
            new = [f for f in formulas if f["valid_from"] == valid_from.isoformat()]
            old = [f for f in formulas if f["valid_from"] < valid_from.isoformat()]
            if len(new) != 1:
                print(f"{university} {slug}: черновиков редакции {valid_from} {len(new)}, нужен один — пропуск")
                continue
            if expected is UNCHANGED and new[0]["verified_at"] and not old:
                # уже подтверждена, прошлогодняя закрыта — сверять не с чем и незачем
                pass
            elif expected is UNCHANGED:
                verified_old = [f for f in old if f["verified_at"]]
                if len(verified_old) != 1 or not same_terms(verified_old[0]["formula_term"], new[0]["formula_term"]):
                    print(f"{university} {slug}: не совпадает с подтверждённой формулой прошлого года — пропуск")
                    continue
            elif not check(expected, new[0]["formula_term"]):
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
