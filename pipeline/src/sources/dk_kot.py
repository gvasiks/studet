"""Дания: каталог первой ступени из таблицы министерства Kot_Opslagsark_v2.

Источник — интерфейс Uddannelses- og Forskningsstyrelsen: один запрос отдаёт
весь набор (около 1650 записей). Прошлогодние итоги приёма — Excel
«KOT hovedtal» на ufsn.dk. Разведка — docs/checks/DK-PHASE0-SOURCES.md,
план — docs/PLAN-DENMARK.md.

ШАГ 1 ПЛАНА: сборщик только читает и печатает сводку. В базу он не пишет, в
main.py не подключён.

Адрес интерфейса с ключом напечатан в открытой документации министерства, но
в публичный репозиторий его не кладём: сборщик берёт его из переменной
окружения DK_KOT_URL (файл .env у владельца, секрет на GitHub) и нигде не
печатает.

Что попадает в каталог:
- открытый код KOTnr (год закрытия TilAar пустой);
- программа с пометкой «на английском» — только если у неё есть строка в
  итогах приёма прошлого года или набор подтверждён страницей учреждения
  (CONFIRMED_ENGLISH). Флаг каталога держит десятки программ, набора на
  которые давно нет (решение владельца 2026-12-05, DK-UNIVERSITY-PAGES.md,
  раздел 3в);
- датская программа без строки в итогах — попадает, но без блока
  «прошлый год».

Город берётся из названия программы («Medicin, København Ø, Studiestart: …»)
по списку городов CITIES. Нет города из списка — поле пустое: угадывать не
будем.

Запуск (из папки pipeline):
  python src/sources/dk_kot.py --selftest    # на встроенных примерах, без сети
  python src/sources/dk_kot.py               # два запроса, ответы на диске неделю
"""

from __future__ import annotations

import argparse
import io
import json
import os
import re
import sys
import time
import unicodedata
import urllib.error
import xml.etree.ElementTree as ET
import zipfile
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import polite

URL_VARIABLE = "DK_KOT_URL"
HOVEDTAL_URL = "https://ufsn.dk/media/omyojnzg/kot-hovedtal-2026.xlsx"
HOVEDTAL_YEAR = 2026
SOURCE_PAGE = "https://ufsn.dk/statistik/soegning-og-optag-paa-videregaaende-uddannelser/grundtal-om-soegning-og-optagelse/kot-hovedtal/"

CACHE_DIR = Path(__file__).resolve().parent.parent.parent / ".cache" / "dk_kot"
CACHE_DAYS = 7

# 22 поля ответа (в документации описано 21: UDD6 и Udd6Tx идут парой).
FIELDS = {
    "KOTnr", "KOTnrTx", "FraAar", "TilAar", "Studiestart", "Hovedinstitution", "HovedinstitutionTx",
    "Undervisningsinstitution", "UndervisningsinstitutionTx", "UndervisningsinstitutionTypeTx",
    "OptagelsesomraadeUddTx", "Engelsksproget", "It", "Sprog", "STEM", "Online", "Dimensioneringstype",
    "Uddannelsesfilial", "UddannelsesgruppeTx", "UddannelsestypeTx", "UDD6", "Udd6Tx",
}
LEVELS = {
    "Erhvervsakademiuddannelse": "academy",  # двухлетняя программа бизнес-академии
    "Professionsbacheloruddannelse": "professional_bachelor",
    "Bacheloruddannelse": "bachelor",
}
STARTS = {"Sommerstart": "summer", "Vinterstart": "winter", "Sommer- og vinterstart": "both"}

# Английские программы без строки в итогах приёма, набор на которые подтверждён
# страницей учреждения: KOTnr -> (адрес страницы, дата проверки). Заполняется
# руками в январе по DK-UNIVERSITY-PAGES.md (VIA, UCN, Dania и другие).
CONFIRMED_ENGLISH: dict[str, tuple[str, str]] = {}

# Города с местами обучения, как они пишутся в названиях программ. Сравнение —
# по началу части названия, без учёта регистра: «København Ø» -> København.
CITIES = (
    "København", "Frederiksberg", "Lyngby", "Ballerup", "Emdrup", "Hillerød", "Helsingør", "Roskilde", "Køge",
    "Næstved", "Slagelse", "Holbæk", "Kalundborg", "Vordingborg", "Nykøbing F", "Nakskov", "Rønne", "Odense",
    "Svendborg", "Marstal", "Kolding", "Vejle", "Fredericia", "Haderslev", "Aabenraa", "Sønderborg", "Esbjerg",
    "Tønder", "Aarhus", "Horsens", "Silkeborg", "Herning", "Holstebro", "Ikast", "Viborg", "Skive", "Randers",
    "Grenaa", "Aalborg", "Hjørring", "Frederikshavn", "Skagen", "Thisted", "Nørre Nissum", "Jelling", "Hobro",
    "Hadsten", "Tjele", "Sorø", "Lemvig", "Nexø", "Fredensborg", "Hedensted", "Søborg", "Skovlunde",
)
# Другие написания и районы города, как они встречаются в названиях (сбор
# 2026-12-20): Viby J, Risskov — районы Орхуса; Valby, Nørrebro — Копенгагена.
ALIASES = {
    "Kgs. Lyngby": "Lyngby", "Kongens Lyngby": "Lyngby", "Nykøb. F": "Nykøbing F", "Kbh. K": "København",
    "Viby J": "Aarhus", "Risskov": "Aarhus", "Valby": "København", "Nørrebro": "København",
}
START_MARK = re.compile(r",\s*(Studiestart|Study start):.*$", re.IGNORECASE)


class CatalogueChanged(RuntimeError):
    """Ответ не похож на ожидаемый — формат изменился, записывать нечего."""


class NoAddress(RuntimeError):
    """Не задана переменная окружения с адресом интерфейса."""


@dataclass
class LastYear:
    """Итоги приёма прошлого года по одной программе (Excel KOT hovedtal)."""

    admitted: int | None
    applicants: int | None
    first_priority: int | None
    quota1: float | None  # проходной средний балл квоты 1
    quota1_text: str | None  # вместо числа: «Alle optaget» и т. п. — показывать как есть, переведя


@dataclass
class Row:
    kot: str
    name: str
    programme: str
    university_no: str
    university: str
    place_no: str
    place: str
    institution_type: str
    level: str
    english: bool
    start: str | None
    online: bool
    branch: bool
    group: str | None
    city: str | None
    udd6: str | None
    last_year: LastYear | None
    source_url: str


def slugify(text: str) -> str:
    text = text.replace("ø", "o").replace("Ø", "O").replace("æ", "ae").replace("Æ", "Ae")
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii").lower()
    return re.sub(r"[^a-z0-9]+", "-", text).strip("-")


def city_of(name: str) -> str | None:
    """Город из названия программы. Первая часть названия — сама программа,
    в остальных ищем город из списка."""
    parts = [part.strip() for part in START_MARK.sub("", name).split(",")[1:]]
    for part in parts:
        for alias, city in ALIASES.items():
            if part.lower() == alias.lower() or part.lower().startswith(alias.lower() + " "):
                return slugify(city)
        for city in CITIES:
            if part.lower() == city.lower() or part.lower().startswith(city.lower() + " "):
                return slugify(city)
    return None


def yes(value: object) -> bool:
    return value == "Ja"


def number(text: str | None) -> float | None:
    """«10,5» и «10.199999999999999» -> 10.5 и 10.2; слова -> None."""
    if text is None:
        return None
    try:
        return round(float(text.strip().replace(",", ".")), 1)
    except ValueError:
        return None


def whole(text: str | None) -> int | None:
    value = number(text)
    return int(value) if value is not None else None


def check_catalogue(data: object) -> list[dict]:
    if not isinstance(data, list) or len(data) < 500:
        raise CatalogueChanged("ответ интерфейса не похож на таблицу программ")
    for record in data:
        if not isinstance(record, dict) or set(record) != FIELDS:
            missing = FIELDS - set(record) if isinstance(record, dict) else FIELDS
            raise CatalogueChanged(f"поля записи изменились, нет: {', '.join(sorted(missing)) or '—'}")
    return data


def read_sheet(xlsx: bytes, sheet: str = "xl/worksheets/sheet1.xml") -> list[dict[str, str]]:
    """Строки листа Excel без сторонних библиотек: файл — zip с XML внутри.
    Ключ ячейки — буква колонки."""
    ns = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
    with zipfile.ZipFile(io.BytesIO(xlsx)) as book:
        shared = []
        if "xl/sharedStrings.xml" in book.namelist():
            for item in ET.fromstring(book.read("xl/sharedStrings.xml")).iter(f"{ns}si"):
                shared.append("".join(text.text or "" for text in item.iter(f"{ns}t")))
        root = ET.fromstring(book.read(sheet))
    rows = []
    for row in root.iter(f"{ns}row"):
        cells: dict[str, str] = {}
        for cell in row.iter(f"{ns}c"):
            column = re.sub(r"\d", "", cell.get("r", ""))
            value = cell.find(f"{ns}v")
            inline = cell.find(f"{ns}is")
            if cell.get("t") == "s" and value is not None:
                cells[column] = shared[int(value.text or 0)]
            elif value is not None:
                cells[column] = value.text or ""
            elif inline is not None:
                cells[column] = "".join(text.text or "" for text in inline.iter(f"{ns}t"))
        rows.append(cells)
    return rows


def last_year_of(rows: list[dict[str, str]]) -> dict[str, LastYear]:
    """Лист «hovedtal»: B — код, C — название, D — принято, F — подано всего,
    G — первым приоритетом, H — проходной квоты 1 (число или слова)."""
    if not rows or rows[0].get("B") != "OptOmrNr" or rows[0].get("H") != "Adgangskvotient":
        raise CatalogueChanged("шапка Excel с итогами приёма изменилась")
    result = {}
    for row in rows[2:]:
        code = (row.get("B") or "").strip()
        if not code.isdigit():
            continue  # строка-заголовок вуза
        quota = (row.get("H") or "").strip() or None
        result[code] = LastYear(
            admitted=whole(row.get("D")),
            applicants=whole(row.get("F")),
            first_priority=whole(row.get("G")),
            quota1=number(quota),
            quota1_text=quota if number(quota) is None else None,
        )
    return result


def rows_of(catalogue: list[dict], last_year: dict[str, LastYear], skipped: Counter) -> list[Row]:
    rows = []
    for record in catalogue:
        if record["TilAar"]:
            skipped["код закрыт"] += 1
            continue
        level = LEVELS.get(record["UddannelsestypeTx"] or "")
        if level is None:
            raise CatalogueChanged(f"новый уровень программы: {record['UddannelsestypeTx']}")
        if not record["Undervisningsinstitution"] or not record["KOTnrTx"]:
            raise CatalogueChanged(f"у открытой программы {record['KOTnr']} нет места обучения или названия")
        kot = record["KOTnr"]
        english = yes(record["Engelsksproget"])
        if english and kot not in last_year and kot not in CONFIRMED_ENGLISH:
            skipped["английская без набора"] += 1
            continue
        rows.append(
            Row(
                kot=kot,
                name=record["KOTnrTx"],
                programme=record["OptagelsesomraadeUddTx"] or record["KOTnrTx"],
                university_no=record["Hovedinstitution"],
                university=record["HovedinstitutionTx"],
                place_no=record["Undervisningsinstitution"],
                place=record["UndervisningsinstitutionTx"],
                institution_type=record["UndervisningsinstitutionTypeTx"],
                level=level,
                english=english,
                start=STARTS.get(record["Studiestart"] or ""),
                online=yes(record["Online"]),
                branch=yes(record["Uddannelsesfilial"]),
                group=record["UddannelsesgruppeTx"],
                city=city_of(record["KOTnrTx"]),
                udd6=record["UDD6"],
                last_year=last_year.get(kot),
                source_url=CONFIRMED_ENGLISH[kot][0] if kot in CONFIRMED_ENGLISH else SOURCE_PAGE,
            )
        )
    return rows


def fetch(name: str, url: str, fresh: bool = False) -> bytes:
    """Ответ с диска, если ему меньше недели. Адрес в сообщениях не печатается:
    в нём бывает ключ."""
    cached = CACHE_DIR / name
    if not fresh and cached.exists() and time.time() - cached.stat().st_mtime < CACHE_DAYS * 24 * 3600:
        return cached.read_bytes()
    try:
        with polite.open_url(url, timeout=120) as response:
            body = response.read()
    except urllib.error.HTTPError as error:
        raise CatalogueChanged(f"{name}: сервер ответил {error.code}") from None
    except (urllib.error.URLError, TimeoutError) as error:
        raise CatalogueChanged(f"{name}: нет связи ({type(error).__name__})") from None
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cached.write_bytes(body)
    return body


def collect(fresh: bool = False) -> list[Row]:
    address = os.environ.get(URL_VARIABLE)
    if not address:
        raise NoAddress(
            f"не задана переменная {URL_VARIABLE}: адрес интерфейса с ключом — из документации министерства "
            "(DK-PHASE0-SOURCES.md, раздел 2)"
        )
    catalogue = check_catalogue(json.loads(fetch("catalogue.json", address, fresh).decode("utf-8")))
    last_year = last_year_of(read_sheet(fetch(f"kot-hovedtal-{HOVEDTAL_YEAR}.xlsx", HOVEDTAL_URL, fresh)))
    skipped: Counter = Counter()
    rows = rows_of(catalogue, last_year, skipped)
    unmatched = [code for code in last_year if code not in {record["KOTnr"] for record in catalogue}]
    print(f"dk_kot: записей {len(catalogue)}, строк в итогах приёма {HOVEDTAL_YEAR}: {len(last_year)}")
    print("dk_kot: не взято — " + ", ".join(f"{reason}: {count}" for reason, count in skipped.items()))
    if unmatched:
        print(f"dk_kot: кодов итогов нет в каталоге: {len(unmatched)} ({', '.join(unmatched[:10])})")
    return rows


def report(rows: list[Row]) -> None:
    print(f"\nстрок каталога: {len(rows)} | учреждений: {len({row.university_no for row in rows})}"
          f" | мест обучения: {len({row.place_no for row in rows})}")
    for label, values in (
        ("уровень", [row.level for row in rows]),
        ("английская", [row.english for row in rows]),
        ("старт", [row.start for row in rows]),
        ("онлайн", [row.online for row in rows]),
        ("есть итоги прошлого года", [row.last_year is not None for row in rows]),
        ("проходной квоты 1", [
            "число" if row.last_year and row.last_year.quota1 is not None
            else (row.last_year.quota1_text if row.last_year else "нет строки") for row in rows
        ]),
        ("город", [row.city for row in rows]),
    ):
        print(f"{label}: {Counter(values).most_common(25)}")
    english = Counter(row.university for row in rows if row.english)
    print(f"английские по учреждениям: {english.most_common()}")
    without_city = Counter(row.place for row in rows if row.city is None)
    print(f"без города, по местам обучения ({sum(without_city.values())}): {without_city.most_common(15)}")
    slugs = Counter(f"{slugify(row.name)[:60]}-{row.kot}" for row in rows)
    print(f"повторы адресов: {[slug for slug, count in slugs.items() if count > 1]}")
    for row in rows[:2]:
        print("пример:", row)


def _selftest() -> None:
    assert city_of("Medicin, København Ø, Studiestart: sommer- og vinterstart") == "kobenhavn"
    assert city_of("Professionsbachelor, pædagog, Roskilde, E-læring, Studiestart: vinterstart") == "roskilde"
    assert city_of("Data Science, København S, Study start: Summer start") == "kobenhavn"
    assert city_of("Nykøbing F-programmet, Nykøbing F, Studiestart: sommerstart") == "nykobing-f"
    assert city_of("Byggeri, Kgs. Lyngby, Studiestart: sommerstart") == "lyngby"
    assert city_of("Markedsføring, Viby J, Studiestart: sommerstart") == "aarhus"
    assert city_of("Arkitektur, Studiestart: sommerstart") is None
    assert number("10,5") == 10.5 and number("10.199999999999999") == 10.2 and number("Alle optaget") is None

    def record(kot: str, **extra: object) -> dict:
        base = {name: None for name in FIELDS}
        base.update(
            KOTnr=kot, KOTnrTx="Biologi, Aarhus C, Studiestart: sommerstart", FraAar="2010", TilAar=None,
            Studiestart="Sommerstart", Hovedinstitution="751431", HovedinstitutionTx="Aarhus Universitet",
            Undervisningsinstitution="751431", UndervisningsinstitutionTx="Aarhus Universitet",
            UndervisningsinstitutionTypeTx="Universiteter", OptagelsesomraadeUddTx="Biologi, bach.",
            Engelsksproget="Nej", Online="Nej", Uddannelsesfilial="Nej", UddannelsestypeTx="Bacheloruddannelse",
        )
        base.update(extra)
        return base

    catalogue = [
        record("1"),  # датская со строкой в итогах
        record("2"),  # датская без строки — берётся, без итогов
        record("3", Engelsksproget="Ja"),  # английская со строкой
        record("4", Engelsksproget="Ja"),  # английская без строки — не берётся
        record("5", TilAar="2019"),  # закрыта
        record("6", Engelsksproget="Ja", UddannelsestypeTx="Erhvervsakademiuddannelse"),  # подтверждена страницей
    ]
    sheet = [
        {"B": "OptOmrNr", "C": "Optagelsesområder", "D": "Antal Optagne", "F": "Antal ansøgere", "H": "Adgangskvotient"},
        {"D": "optagne", "F": "total", "G": "1. prioritet", "H": "kvote 1 kvotient"},
        {"A": "10", "C": "Aarhus Universitet"},
        {"B": "1", "D": "60", "F": "300", "G": "120", "H": "10.199999999999999"},
        {"B": "3", "D": "20", "F": "40", "G": "15", "H": "Alle optaget, ledige pladser"},
    ]
    last_year = last_year_of(sheet)
    assert last_year["1"].quota1 == 10.2 and last_year["3"].quota1_text == "Alle optaget, ledige pladser"
    CONFIRMED_ENGLISH["6"] = ("https://example.dk/programme", "2026-12-20")
    try:
        skipped: Counter = Counter()
        rows = rows_of(catalogue, last_year, skipped)
    finally:
        del CONFIRMED_ENGLISH["6"]
    assert [row.kot for row in rows] == ["1", "2", "3", "6"], rows
    assert dict(skipped) == {"код закрыт": 1, "английская без набора": 1}, skipped
    assert rows[0].last_year and rows[0].last_year.admitted == 60 and rows[1].last_year is None
    assert (rows[0].level, rows[0].city, rows[0].start) == ("bachelor", "aarhus", "summer")
    assert rows[3].level == "academy" and rows[3].source_url == "https://example.dk/programme"

    # непонятный ответ — остановка, а не пустой каталог
    for broken in ([], {"table": []}, [{"KOTnr": "1"}] * 600):
        try:
            check_catalogue(broken)
        except CatalogueChanged:
            pass
        else:
            raise AssertionError("ожидалась ошибка CatalogueChanged")
    try:
        last_year_of([{"B": "Kode"}])
    except CatalogueChanged:
        pass
    else:
        raise AssertionError("ожидалась ошибка CatalogueChanged для шапки Excel")
    try:
        rows_of([record("7", UddannelsestypeTx="Kandidatuddannelse")], {}, Counter())
    except CatalogueChanged:
        pass
    else:
        raise AssertionError("ожидалась ошибка CatalogueChanged для нового уровня")
    print("dk_kot selftest: ok")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    parser = argparse.ArgumentParser()
    parser.add_argument("--selftest", action="store_true")
    parser.add_argument("--fresh", action="store_true", help="не брать ответы с диска")
    arguments = parser.parse_args()
    if arguments.selftest:
        _selftest()
        sys.exit(0)
    from dotenv import load_dotenv

    load_dotenv()
    try:
        report(collect(arguments.fresh))
    except NoAddress as error:
        print(f"dk_kot: {error}")
        sys.exit(2)
    print(polite.report_and_reset())
