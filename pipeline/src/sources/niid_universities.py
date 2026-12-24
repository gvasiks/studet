"""Добор программ из NIID.lv для вузов, чьи сборщики видели не всё.

Причина. LBTU, DU и Turība собираются с английских разделов сайтов, а в
них нет программ, которые ведутся только по-латышски; у RISEBA и RSU не
собраны магистратура и докторантура. Аудит 2026-09-20 (docs/
AUDIT-COMPLETENESS.md, инструмент audit_completeness.py) насчитал по этим
пяти вузам порядка 100–130 недостающих программ; вариант A из аудита —
добрать их из государственной базы NIID.lv, той же, что уже кормит
колледжи и ViA.

Как это устроено.
- Существующие сборщики (lbtu.py, du.py, turiba.py, riseba.py, rsu.py) не
  меняются и остаются источником для всего, что они собирают: у них есть
  число бюджетных мест и ссылка на сайт вуза. Этот сборщик только ДОБАВЛЯЕТ.
- Программа NIID добавляется, если её нет в COVERED — явном списке
  "название NIID, наш уровень", составленном вручную сверкой NIID с нашим
  каталогом. Автосопоставление по названию ненадёжно: у NIID названия
  латышские, у наших строк по большей части английские.
- Что теряется по сравнению с собственным сборщиком: числа бюджетных мест
  нет (в NIID оно есть только как "Valsts budžets vai par maksu" — это тип
  финансирования 'both'), название только латышское, ссылка ведёт на
  страницу программы в NIID, а не на сайт вуза. Число мест человек
  подтверждает по документам вуза (правило 6 CLAUDE.md).
- Строки идут со слагом "niid-<id>" (у двуязычной записи NIID —
  "-lv" и "-en"), чтобы не пересекаться со слагами собственных сборщиков.
- Город — город вуза из его собственного сборщика. У программ, которые на
  самом деле идут в филиале, он может быть неточным.

Что НЕ берётся: записи без степени высшего образования (в докторантуре
NIID лежит и "Rezidentūra" — резидентура, у нас такого уровня нет).

LMA и SSE Riga добавлены 2026-10-10 — сверка языка с NIID
(docs/checks/NIID-LANGUAGE-REVIEW.md) показала, что в каталоге нет
докторантуры LMA (две программы «Mākslas»), её английской магистратуры
«Pakalpojumu dizaina stratēģijas un inovācijas» и магистратуры SSE Riga.

JVLMA сюда НЕ добавлена, хотя в NIID у неё 25 записей против наших 7: NIID
считает отдельными программами специализации («Akadēmiskā mūzika
(instrumentālā mūzika)», «Diriģēšana», «Džeza mūzika»…), а сайт академии
объединяет их в «Music and Performing Arts». Это разная дробность, а не
пропуск — то же решение, что принято выше для докторантуры RSU.

Когда NIID добавит программу, которая уже есть у нас под другим именем,
она появится второй раз — тогда её название надо внести в COVERED
(audit_completeness.py покажет расхождение по числам).
"""

from __future__ import annotations

from dataclasses import dataclass
from urllib.parse import urljoin

from playwright.sync_api import sync_playwright

from models import ProgrammeDraft, UniversityDraft
from sources import du, lbtu, lma, lu, niid_colleges as base, riseba, rsu, sse_riga, turiba
from sources.via import _extract_languages, _programme_id

BASE_URL = base.BASE_URL


@dataclass(frozen=True)
class Target:
    university: UniversityDraft
    provider: str  # название учреждения в NIID
    levels: tuple[str, ...]  # level_1 в NIID: 7 бакалавриат и короткие, 8 магистратура, 9 докторантура
    covered: frozenset[tuple[str, str]]  # (наш уровень, название NIID) — уже есть в каталоге
    # (наш уровень, название NIID, язык) — у нас есть только эта языковая версия,
    # остальные языки записи NIID добираются
    covered_languages: frozenset[tuple[str, str, str]] = frozenset()


TARGETS = [
    Target(
        university=lbtu.UNIVERSITY,
        provider="Latvijas Biozinātņu un tehnoloģiju universitāte",
        levels=("7", "8", "9"),
        covered=frozenset(
            {
                # английские программы собственного сборщика lbtu.py
                ("bachelor", "Biosistēmu mašinērija un tehnoloģijas"),
                ("bachelor", "Informācijas tehnoloģijas ilgtspējīgai attīstībai"),
                ("bachelor", "Organizāciju un sabiedrības pārvaldes socioloģija"),
                ("master", "Cilvēkresursu vadība un karjeras konsultēšana"),
                ("master", "Informācijas tehnoloģijas"),
                ("master", "Organizāciju un sabiedrības pārvaldes socioloģija"),
                ("master", "Pārtikas zinātne"),
                ("master", "Uzņēmējdarbības vadība"),
                ("master", "Ģeoinformātika un tālizpēte"),
            }
        ),
    ),
    Target(
        university=du.UNIVERSITY,
        provider="Daugavpils Universitāte",
        levels=("7", "8", "9"),
        covered=frozenset(
            {
                # девять программ du.py (англоязычный раздел, но часть — на латышском)
                ("bachelor", "Austrumeiropas kultūras sakari un integrācijas procesi"),
                ("bachelor", "Bioloģija"),
                ("bachelor", "Psiholoģija"),
                ("bachelor", "Stratēģiskie riski un krīžu pārvaldība"),
                ("bachelor", "Tiesību zinātne"),
                ("bachelor", "Valodu un kultūras studijas"),
                ("bachelor", "Vides zinātne"),
                ("bachelor", "Vēsture"),
                ("bachelor", "Ķīmija"),
            }
        ),
    ),
    Target(
        university=turiba.UNIVERSITY,
        provider="Biznesa augstskola Turība",
        levels=("7", "8"),  # докторантура совпала с NIID (4 против 4)
        covered=frozenset(
            {
                ("bachelor", "Biznesa loģistikas vadība"),
                ("bachelor", "Datorsistēmas"),
                ("bachelor", "Starptautiskās komunikācijas vadība"),
                ("bachelor", "Tūrisma un viesmīlības nozares uzņēmumu vadība"),
                ("bachelor", "Uzņēmējdarbības vadība"),
                ("college", "Estētiskā kosmetoloģija"),
                ("college", "Programmētājs"),
                ("master", "Biznesa psiholoģija un cilvēkresursu vadība uzņēmējdarbībā"),
                ("master", "Informācijas tehnoloģijas"),
                ("master", "Organizācijas drošības vadība"),
                ("master", "Stratēģiskā komunikācijas vadība"),
                ("master", "Tūrisma stratēģiskā vadība"),
                ("master", "Uzņēmējdarbības vadība"),
            }
        ),
    ),
    Target(
        university=riseba.UNIVERSITY,
        provider='Biznesa, mākslas un tehnoloģiju augstskola "RISEBA"',
        levels=("8", "9"),  # бакалавриат собран riseba.py полностью (6 против 6)
        covered=frozenset(),
    ),
    Target(
        university=rsu.UNIVERSITY,
        provider="Rīgas Stradiņa universitāte",
        levels=("8",),
        # Докторантуру не берём: NIID делит "Sociālās zinātnes" и "Veselības
        # aprūpe" на десять специализаций, у нас это две программы rsu.py
        # ("Social Sciences", "Health Care") — дробление осознанно не повторяем
        covered=frozenset(
            {
                ("master", "Biomedicīna"),
                ("master", "Biostatistika"),
                ("master", "Digitālās stratēģijas un mākslīgā intelekta vadība"),
                ("master", "Ekonomiskā drošība"),
                ("master", "Klīniskā farmācija"),
                ("master", "Komunikācija un mediju studijas"),
                ("master", "Mākslas terapija"),
                ("master", "Rehabilitācija"),
                ("master", "Sabiedrības veselība"),
                ("master", "Sociālā antropoloģija"),
                ("master", "Sociālais darbs ar bērniem un jauniešiem"),
                ("master", "Starptautiskā mārketinga un biznesa vadība"),
                ("master", "Starptautiskās attiecības un diplomātija"),
                ("master", "Stratēģiskā un sabiedrisko attiecību vadība"),
                ("master", "Tiesību zinātne"),  # две записи NIID: профессиональная и академическая
                ("master", "Uzturzinātne"),
                ("master", "Veselības psiholoģija"),
                ("master", "Veselības vadība"),
                ("master", "Rūpnieciskā farmācija"),
            }
        ),
    ),
    Target(
        university=lma.UNIVERSITY,
        provider="Latvijas Mākslas akadēmija",
        # Бакалавриат совпал с NIID (17 против 17), его не трогаем
        levels=("8", "9"),
        covered=frozenset(
            {
                # четырнадцать магистратур собственного сборщика lma.py; ещё
                # четыре его магистратуры (Curatorial studies, Motion. Image.
                # Sound, POST, Restoration) в NIID не значатся
                ("master", "Funkcionālais dizains"),
                ("master", "Glezniecība"),
                ("master", "Grafika"),
                ("master", "Keramika"),
                ("master", "Mākslas vēsture un teorija"),
                ("master", "Metāla dizains"),
                ("master", "Modes dizains"),
                ("master", "Scenogrāfija"),
                ("master", "Stikla māksla"),
                ("master", "Tekstils"),
                ("master", "Tēlniecība"),
                ("master", "Vides māksla"),
                ("master", "Vizuālā komunikācija"),
                ("master", "Zīmēšana"),
            }
        ),
    ),
    Target(
        university=sse_riga.UNIVERSITY,
        provider="Rīgas Ekonomikas augstskola",
        levels=("8",),  # бакалавриат собирает sse_riga.py
        covered=frozenset(),
    ),
    Target(
        university=lu.UNIVERSITY,
        provider="Latvijas Universitāte",
        # Докторантура (добавлено 2026-12-15). Английский раздел сайта ЛУ, который
        # читает lu.py, называет 25 докторских записей; NIID — 21 программу (без
        # резидентуры). Двух с приёмом нет совсем (Daļiņu fizika…, «Globālā
        # ekonomika un līderība»), у шести на сайте ЛУ только английская версия. Бакалавриат и магистратура
        # сверены с NIID 2026-12-14 (match_niid_by_name.py) — пропусков там нет.
        levels=("9",),
        covered=frozenset(
            ("doctoral", name)
            for name in (
                "Cilvēkfaktors, drošība darbā un arodveselība",
                "Dabaszinātnes (Bioloģija)",
                "Dabaszinātnes (Fizika un astronomija)",
                "Dabaszinātnes (Ķīmija)",
                "Dabaszinātnes (Sociālā un ekonomiskā ģeogrāfija)",
                "Dabaszinātnes (Zemes zinātnes, fiziskā ģeogrāfija un vides zinātnes)",
                "Datorzinātnes un matemātika (Datorzinātne un elektronika)",
                "Datorzinātnes un matemātika (Matemātika)",
                "Vēsture un arheoloģija",
                # Не берём: описание в NIID начинается с «2026./2027. gadā uzņemšana
                # nav plānota», сайт ЛУ их не называет (проверено 2026-12-15). Когда ЛУ
                # объявит приём (правила докторантуры 2027/28), вычеркнуть отсюда.
                "Filozofija",
                "Tiesību zinātne",
                "Medicīna un veselības zinātnes",
                "Ekonomika un uzņēmējdarbība (Izglītības vadība)",
            )
        ),
        covered_languages=frozenset(
            ("doctoral", name, "en")
            for name in (
                "Ekonomika un uzņēmējdarbība (Ekonomika un vadība)",
                "Izglītības zinātnes",  # у нас «Education Sciences (joint)» — та же совместная программа
                "Psiholoģija",
                "Sociālās zinātnes",
                "Teoloģija un reliģijpētniecība",
            )
        ),
        # «Valodu un kultūru studijas» NIID называет только латышской, а сайт ЛУ —
        # английской: латышская версия добирается, английская остаётся от lu.py
    ),
]


def _is_residency(entry: dict) -> bool:
    """Резидентура лежит в NIID на уровне докторантуры («Trešā cikla profesionālās
    augstākās izglītības rezidentūra…»), _college_level считает её doctoral."""
    return "rezident" in (entry["fields"].get("Programmas veids", "") + entry["name"]).lower()


def _draft(target: Target, entry: dict, level: str) -> list[ProgrammeDraft]:
    fields = entry["fields"]
    paid_text = fields.get("Mācību/studiju maksa", "")
    languages = _extract_languages(fields.get("Valoda", ""))
    programme_id = _programme_id(entry["href"])
    source_url = urljoin(BASE_URL, entry["href"])

    # цена у латышского и английского потока бывает разной — считаем на каждый
    return [
        ProgrammeDraft(
            slug=f"niid-{programme_id}-{language}" if len(languages) > 1 else f"niid-{programme_id}",
            name_lv=entry["name"],
            degree_level=level,
            language_of_instruction=language,
            study_mode=base._study_mode(fields.get("Studiju veids", "")),
            city=target.university.city,
            funding_type=funding,
            tuition_fee_amount=fee,
            duration_years=base._duration_years(fields.get("Ilgums", "")),
            source_url=source_url,
        )
        for language in languages
        for fee, funding in [base._fee_and_funding(paid_text, language)]
        if (level, entry["name"], language) not in target.covered_languages
    ]


def scrape_all() -> list[tuple[UniversityDraft, list[ProgrammeDraft]]]:
    results: list[tuple[UniversityDraft, list[ProgrammeDraft]]] = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()

        for target in TARGETS:
            programmes: list[ProgrammeDraft] = []
            seen_ids: set[str] = set()
            for nid_level in target.levels:
                entries, _ = base._scrape_provider(page, target.provider, nid_level)
                for entry in entries:
                    programme_id = _programme_id(entry["href"])
                    if programme_id in seen_ids:
                        continue  # одна запись может лежать в двух уровнях фильтра
                    seen_ids.add(programme_id)

                    level = base._college_level(entry["fields"].get("Programmas veids", ""))
                    if level is None or _is_residency(entry):
                        continue  # не степень высшего образования (например, резидентура)
                    if (level, entry["name"]) in target.covered:
                        continue  # уже есть у собственного сборщика
                    programmes.extend(_draft(target, entry, level))

            results.append((target.university, programmes))

        browser.close()
    return results



def selftest() -> None:
    entry = {"name": "Psiholoģija", "href": "/niid_search/program/386", "fields": {"Valoda": "latviešu/angļu (LV/EN)", "Ilgums": "3 gadi"}}
    target = next(t for t in TARGETS if t.university.slug == "lu")
    drafts = _draft(target, entry, "doctoral")
    # английская версия уже есть у lu.py — добирается только латышская
    assert [d.language_of_instruction for d in drafts] == ["lv"], drafts
    assert drafts[0].slug == "niid-386-lv"
    other = _draft(target, {**entry, "name": "Daļiņu fizika un paātrinātāju tehnoloģijas"}, "doctoral")
    assert sorted(d.language_of_instruction for d in other) == ["en", "lv"]
    assert _is_residency({"name": "Medicīna (rezidentūra)", "fields": {"Programmas veids": "Trešā cikla profesionālās augstākās izglītības rezidentūras programma"}})
    assert not _is_residency({"name": "Filozofija", "fields": {"Programmas veids": "Trešā cikla zinātnes doktora studiju programma"}})
    print("самотест пройден")


if __name__ == "__main__":
    import sys

    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    if "--selftest" in sys.argv:
        selftest()
