"""Разовая правка каталога 2026-12-24: «Maksas studijas» там, где это неправда.

Сборщики LKA, LMA, JVLMA, DU и LBTU писали «платно», когда страница вуза о
местах молчит, а ЛУ переименовала поле — и бюджетные программы государственных
вузов показывались платными. Сборщики исправлены, но пустое значение они не
пишут поверх прежнего (catalog_diff.fill_missing_keys), поэтому старые записи
правятся здесь. Источник значений — страницы NIID и ЛУ, прочитанные 2026-12-24.

  python src/fix_funding_2026_12.py            # показать «было -> стало»
  python src/fix_funding_2026_12.py --apply    # записать
"""

from __future__ import annotations

import sys
from collections import Counter

# Собираются с сайта вуза, который о местах не пишет. Есть страница NIID —
# «бюджет или плата» (так у всех 60, поле «Mācību/studiju maksa»); нет — пусто.
SILENT = ("sources.lka", "sources.lma", "sources.jvlma", "sources.du", "sources.lbtu")
NIID = "niid.lv/niid_search/program/"

# RSU: 60 ECTS в год — очная учёба; «заочная» стояла из-за неузнанного расписания
RSU_FULL_TIME = {
    "art-therapy",
    "audio-speech-therapy",
    "biomedicine",
    "dental-hygiene",
    "digital-strategy-and-artificial-intelligence-management",
    "economic-security",
    "health-management-lv-0",
    "international-business-and-sustainable-economy",
    "international-marketing-and-advertising",
    "international-relations-european-studies",
    "journalism",
    "law",
    "management-international-marketing-and-business",
    "management-international-marketing-and-business-0",
    "medical-massage-liepaja-branch",
    "mfvvm",
    "midwifery",
    "nutrition",
    "nutrition-science",
    "orthotics-and-prosthetics",
    "pharmacy-lv-0",
    "physician-assistant-liepaja-branch",
    "physiotherapy-0-lv",
    "psychology-masters",
    "public-health-0",
    "public-relations",
    "rehabilitation-lv",
    "social-sciences",
    "sports-coach",
    "sports-coach-liepaja-branch",
    "sports-science-ba",
    "strategic-management-and-public-relations",
}

EXACT: dict[tuple[str, str], dict[str, object]] = {
    # «220 state-funded/ 80 for tuition fee»
    ("lu", "computer-science"): {"funding_type": "both"},
    # поля о местах на странице нет
    ("lu", "natural-sciences-materials-science-lv-doctoral"): {"funding_type": None},
    ("lu", "professional-bachelor-study-programme-teacher"): {"funding_type": None},
    ("lu", "smart-cybersecurity-lv-master"): {"funding_type": None},
    ("lu", "sustainable-management-and-business-analytics-en-2-years-master"): {"funding_type": None},
    ("lu", "translate-to-anglu-specialas-izglitibas-skolotajs-vai-skolotajs-logopeds-master"): {"funding_type": None},
    # «four (4) semesters» при 180 ECTS
    ("lu", "optometry-lv"): {"duration_years": None},
    # «two (2) semesters/ four (4) semesters»
    ("lu", "computer-science-master"): {"duration_years": None},
    # «full time – 2,5 semesters», 75 ECTS
    ("lu", "educational-sciences-en-master"): {"duration_years": 1.3},
    # в реестре РТУ цена только в колонках заочной формы
    ("rtu", "iku-22000"): {"study_mode": "part_time", "tuition_fee_amount": 1760, "duration_years": 2.5},
    ("rtu", "iga-22000"): {"study_mode": "part_time", "tuition_fee_amount": 2000, "duration_years": 2.5},
    ("rtu", "igt-22000"): {"study_mode": "part_time", "tuition_fee_amount": 2200, "duration_years": 3},
    ("rtu", "uiv-0j000-riga"): {"study_mode": "part_time", "tuition_fee_amount": 10040, "duration_years": 3},
    ("rtu", "jcr-0r000"): {"study_mode": "part_time", "tuition_fee_amount": 1980},
    # «2027/2028 will not be admitted»: скрыть сразу, как после двух пропусков
    ("lu", "epidemiology-and-medical-statistics-en-master"): {"missed_runs": 2},
    # «Valsts budžets un maksas: 10 085 EUR gadā (2026./27.)»
    ("via", "17239-lv"): {"tuition_fee_amount": 10085},
    ("via", "17239-en"): {"tuition_fee_amount": 10085},
    # NIID: цена английского потока; стояла цена латышского
    ("riseba", "niid-24939-en"): {"tuition_fee_amount": 4700},
    ("riseba", "niid-26808-en"): {"tuition_fee_amount": 4700},
    ("riseba", "niid-16400-en"): {"tuition_fee_amount": 4500},
    ("turiba", "niid-24840-en"): {"tuition_fee_amount": 2990},
    # «Pilna laika studijām – 2 gadi; Nepilna laika studijām – 2 gadi un 3 mēneši»
    ("turiba", "niid-24736"): {"duration_years": 2},
    # то же у колледжей
    ("hotel-school", "18667-en"): {"tuition_fee_amount": 3500},
    ("gfk", "110"): {"duration_years": 2},
    ("novikonta", "15744"): {"duration_years": 3},
}


def change_for(university: str, row: dict) -> dict[str, object]:
    """Что поменять у программы; пусто — ничего."""
    wanted = EXACT.get((university, row["slug"]), {})
    if university == "rsu" and row["slug"] in RSU_FULL_TIME:
        wanted = {"study_mode": "full_time"}
    if row["source_key"] in SILENT and row["funding_type"] == "paid":
        linked = NIID in (row["niid_url"] or "") or NIID in (row["details_source_url"] or "")
        wanted = {"funding_type": "both" if linked else None}
    return {key: value for key, value in wanted.items() if row[key] != value}


def main(apply: bool) -> None:
    from dotenv import load_dotenv

    from db import fetch_all, get_service_client
    from db_retry import execute

    load_dotenv()
    client = get_service_client()
    slugs = {row["id"]: row["slug"] for row in execute(client.table("university").select("id, slug")).data}
    rows = fetch_all(
        lambda: client.table("programme")
        .select("id, university_id, slug, source_key, funding_type, tuition_fee_amount, duration_years, "
                "study_mode, missed_runs, niid_url, details_source_url")
        .order("id")
    )
    totals: Counter = Counter()
    for row in rows:
        university = slugs[row["university_id"]]
        change = change_for(university, row)
        if not change:
            continue
        for key, value in change.items():
            totals[f"{university}: {key} {row[key]} -> {value}"] += 1
        if apply:
            execute(client.table("programme").update(change).eq("id", row["id"]))
    for line, count in sorted(totals.items()):
        print(f"{count:3}  {line}")
    print(f"{'записано' if apply else 'сухой прогон'}: {sum(totals.values())}")


def _selftest() -> None:
    row = {"slug": "x", "source_key": "sources.lma", "funding_type": "paid", "niid_url": None, "details_source_url": None}
    assert change_for("lma", row) == {"funding_type": None}
    assert change_for("lma", {**row, "niid_url": f"https://www.{NIID}1"}) == {"funding_type": "both"}
    assert change_for("lma", {**row, "funding_type": "both"}) == {}, "повторный запуск ничего не меняет"
    assert change_for("eka", {**row, "source_key": "sources.eka"}) == {}
    print("selftest: OK")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    if "--selftest" in sys.argv:
        _selftest()
    else:
        main("--apply" in sys.argv)
